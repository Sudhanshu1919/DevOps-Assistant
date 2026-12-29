from pathlib import Path

import pytest

from devops_assistant import cli
from devops_assistant.llm import check_citations
from devops_assistant.logs import fingerprint, group_logs, redact
from devops_assistant.runbooks import Index, load
from devops_assistant.triage import triage

ROOT = Path(__file__).parents[1]
DISK = "2026-12-01T10:00:00Z ERROR write failed: no space left on device"


@pytest.fixture(scope="module")
def index():
    return Index(load(ROOT / "runbooks"))


@pytest.mark.parametrize("raw", [
    "password=hunter2", "DB_PASSWORD: hunter2", "Authorization: Bearer hunter2",
    "postgres://app:hunter2@db/prod", "api_key=hunter2",
])
def test_secrets_are_redacted(raw):
    assert "hunter2" not in redact(raw)


def test_lines_differing_only_in_variables_share_a_fingerprint():
    a = "2026-12-01T10:00:00Z ERROR req 123 from 10.0.0.1:80 took 5ms"
    b = "2026-12-02T11:30:09Z ERROR req 987 from 10.0.0.9:443 took 88ms"
    assert fingerprint(a) == fingerprint(b)


def test_severity_ranks_before_frequency():
    groups = group_logs("WARN slow\n" * 5 + "FATAL down\nINFO fine")
    assert [(g.severity, g.count) for g in groups] == [(4, 1), (2, 5)]


def test_unmatched_error_gets_no_runbook(index):
    assert triage("ERROR invoice currency missing", index)["findings"][0]["runbooks"] == []


def test_valid_summary_is_kept_and_secrets_never_reach_the_model(index):
    seen = []
    def fake(prompt):
        seen.append(prompt)
        return "The disk is full [G1]. Check usage with df [R:disk-full]."
    result = triage(DISK + " token=hunter2", index, complete=fake)
    assert result["summary"] and "hunter2" not in seen[0]


@pytest.mark.parametrize("answer", ["The disk is full.", "Restart it [R:made-up].", ""])
def test_ungrounded_summary_is_withheld(index, answer):
    result = triage(DISK, index, complete=lambda _: answer)
    assert result["summary"] is None and result["summary_rejected"]


def test_llm_outage_keeps_the_findings(index):
    def down(_):
        raise ConnectionError("refused")
    result = triage(DISK, index, complete=down)
    assert result["findings"] and "refused" in result["summary_rejected"][0]


def test_multiple_ids_in_one_citation():
    assert check_citations("Disk is full [G1, R:disk-full].", {"G1", "R:disk-full"}) == []


def test_cli_reports_a_missing_file(capsys):
    assert cli.main(["--runbooks", str(ROOT / "runbooks"), "triage", "missing.log"]) == 2
    assert "error:" in capsys.readouterr().err
