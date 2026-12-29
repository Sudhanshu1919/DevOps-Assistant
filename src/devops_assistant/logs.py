"""Redact, fingerprint and rank log lines."""
from __future__ import annotations

import re
from dataclasses import dataclass, field

_SECRETS = [
    (re.compile(r"(?i)\b(authorization:\s*bearer|bearer)\s+\S+"), r"\1 [REDACTED]"),
    (re.compile(r"(?i)\b([\w-]*(?:password|passwd|secret|token|api[_-]?key))(\s*[=:]\s*)[^\s,;]+"),
     r"\1\2[REDACTED]"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "[REDACTED]"),
    (re.compile(r"(\w+://[^:/\s]+:)[^@\s]+@"), r"\1[REDACTED]@"),
]
_VARIABLES = [
    (re.compile(r"\d{4}-\d\d-\d\d[T ]\d\d:\d\d:\d\d(?:[.,]\d+)?(?:Z|[+-]\d\d:?\d\d)?"), "<TIME>"),
    (re.compile(r"\b[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}\b", re.I), "<ID>"),
    (re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}(?::\d+)?\b"), "<ADDR>"),
    (re.compile(r"\b(?=[0-9a-f]*\d)[0-9a-f]{8,}\b", re.I), "<ID>"),
    (re.compile(r"\d+"), "<N>"),
]
_LEVELS = [
    (4, re.compile(r"\b(FATAL|CRITICAL|PANIC|EMERG)\b", re.I)),
    (3, re.compile(r"\b(ERROR|ERR|SEVERE)\b|exception|oomkilled|crashloop", re.I)),
    (2, re.compile(r"\bWARN(ING)?\b", re.I)),
]


def redact(text: str) -> str:
    for pattern, replacement in _SECRETS:
        text = pattern.sub(replacement, text)
    return text


def fingerprint(line: str) -> str:
    for pattern, token in _VARIABLES:
        line = pattern.sub(token, line)
    return " ".join(line.split())


def severity(line: str) -> int:
    return next((score for score, pattern in _LEVELS if pattern.search(line)), 1)


@dataclass
class Group:
    template: str
    severity: int
    example: str
    lines: list[int] = field(default_factory=list)

    @property
    def count(self) -> int:
        return len(self.lines)


def group_logs(text: str, min_severity: int = 2) -> list[Group]:
    """Collapse lines that differ only in variables. Most severe, then most frequent, first."""
    groups: dict[str, Group] = {}
    for number, raw in enumerate(text.splitlines(), 1):
        line = redact(raw.strip())
        level = severity(line)
        if not line or level < min_severity:
            continue
        key = fingerprint(line)
        groups.setdefault(key, Group(key, level, line)).lines.append(number)
    return sorted(groups.values(), key=lambda g: (-g.severity, -g.count, g.lines[0]))
