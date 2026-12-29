from __future__ import annotations

from typing import Callable

from . import llm
from .logs import group_logs
from .runbooks import Index


def triage(text: str, index: Index, top: int = 5, complete: Callable[[str], str] | None = None) -> dict:
    findings, books = [], {}
    for n, group in enumerate(group_logs(text)[:top], 1):
        hits = index.search(group.template)
        books.update({f"R:{b.id}": b for _, b in hits[:1]})
        findings.append({
            "id": f"G{n}", "severity": group.severity, "count": group.count,
            "lines": group.lines[:10], "example": group.example,
            "runbooks": [{"id": b.id, "title": b.title, "score": round(s, 2)} for s, b in hits],
        })
    result: dict = {"findings": findings, "summary": None, "summary_rejected": None}
    if complete and findings:
        evidence = "\n".join(f"[{f['id']}] x{f['count']} {f['example']}" for f in findings)
        evidence += "".join(f"\n\n[{key}]\n{book.body}" for key, book in books.items())
        try:
            answer = complete(llm.PROMPT + evidence)
            problems = llm.check_citations(answer, {f["id"] for f in findings} | set(books))
        except (OSError, KeyError, ValueError) as error:
            answer, problems = "", [f"LLM call failed: {error}"]
        if problems:
            result["summary_rejected"] = problems
        else:
            result["summary"] = answer
    return result
