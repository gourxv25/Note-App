"""
Grammar service: checks grammar via the LanguageTool public REST API.

Uses https://api.languagetool.org/v2/check — no local JVM required.
Set LANGUAGE_TOOL_URL env var to point at a self-hosted instance.
"""

import os
import re

import requests

from app.config import GRAMMAR_LANG
from app.schemas import GrammarIssue, GrammarCheckResponse

LANGUAGE_TOOL_URL = os.getenv(
    "LANGUAGE_TOOL_URL", "https://api.languagetool.org/v2/check"
)

_MD_PATTERNS = [
    (re.compile(r"```[\s\S]*?```"), ""),
    (re.compile(r"`[^`]+`"), ""),
    (re.compile(r"!\[.*?\]\(.*?\)"), ""),
    (re.compile(r"\[([^\]]+)\]\([^\)]+\)"), r"\1"),
    (re.compile(r"^#{1,6}\s+", re.MULTILINE), ""),
    (re.compile(r"(\*{1,3}|_{1,3})(.*?)\1"), r"\2"),
    (re.compile(r"^\s*[-*+]\s+", re.MULTILINE), ""),
    (re.compile(r"^\s*\d+\.\s+", re.MULTILINE), ""),
    (re.compile(r"^\s*>+\s?", re.MULTILINE), ""),
    (re.compile(r"^[-*_]{3,}\s*$", re.MULTILINE), ""),
    (re.compile(r"\|.*?\|", re.MULTILINE), ""),
]


def _strip_markdown(text: str) -> str:
    for pattern, replacement in _MD_PATTERNS:
        text = pattern.sub(replacement, text)
    return text.strip()


def check_grammar(content: str) -> GrammarCheckResponse:
    """Check grammar via LanguageTool REST API. Strips markdown first."""
    plain = _strip_markdown(content)

    try:
        resp = requests.post(
            LANGUAGE_TOOL_URL,
            data={"text": plain, "language": GRAMMAR_LANG},
            timeout=10,
        )
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise RuntimeError(f"LanguageTool API error: {exc}") from exc

    payload = resp.json()
    issues = [
        GrammarIssue(
            message=m["message"],
            context=m["context"]["text"],
            offset=m["offset"],
            length=m["length"],
            replacements=[r["value"] for r in m.get("replacements", [])[:5]],
            rule_id=m["rule"]["id"],
        )
        for m in payload.get("matches", [])
    ]

    return GrammarCheckResponse(total_issues=len(issues), issues=issues)