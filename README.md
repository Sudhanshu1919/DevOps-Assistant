# DevOps Assistant

Turns a noisy log file into a short, ranked list of problems, each linked to the matching runbook.

```bash
pip install -e ".[dev]"
devops-assistant triage eval/logs/cascade.log
kubectl logs deploy/api | devops-assistant triage -
```

## How it works

1. **Redact** common password, token, key and connection-string formats.
2. **Group** lines that differ only in timestamps, ids, addresses or numbers.
3. **Rank** groups by severity, then frequency.
4. **Retrieve** runbooks with BM25. A weak match returns "no match" instead of a guess.
5. **Summarise (optional, `--llm`)** through any OpenAI-compatible server. A summary is withheld if a sentence has no citation or cites an id that was not in the evidence.

The tool never runs a command. The core has no third-party dependencies.

| Variable | Default |
|---|---|
| `LLM_BASE_URL` | `http://localhost:11434/v1` (Ollama) |
| `LLM_MODEL` | `llama3.2:3b` |
| `LLM_API_KEY` | not needed for Ollama |

With a hosted `LLM_BASE_URL`, redacted log lines leave your machine.

## Evaluation

`devops-assistant eval` runs 15 small synthetic logs: 13 with a known runbook, 2 that should match nothing.

| Correct first runbook | Correct in top 3 |
|---|---|
| 14/15 | 14/15 |

The miss is `enospc.log`: one rare term scores below the match threshold. The logs and runbooks were written together, so this is a regression check, not evidence of accuracy on production logs. LLM summary quality has not been measured; tests use a stub model.

## Limits

- Redaction is pattern-based and will miss unusual secret formats.
- Citation checks prove that a cited id exists, not that the sentence is correct.
- Multi-line stack traces are handled line by line.

Add a runbook by placing a Markdown file with a `# Title` in `runbooks/`. Run tests with `pytest`.

Built with AI assistance (Claude).
