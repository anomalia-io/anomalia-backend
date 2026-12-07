"""Hooks de MkDocs para publicar la documentación en GitHub Pages."""

from __future__ import annotations

import re
from typing import Any

_ALERT_RE = re.compile(r"^>\s*\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*$", re.IGNORECASE)
_ALERT_KIND = {"important": "info", "caution": "danger"}


def _convert_github_alerts(markdown: str) -> str:
    lines = markdown.splitlines()
    result: list[str] = []
    index = 0

    while index < len(lines):
        match = _ALERT_RE.match(lines[index])
        if not match:
            result.append(lines[index])
            index += 1
            continue

        kind = _ALERT_KIND.get(match.group(1).lower(), match.group(1).lower())
        result.append(f"!!! {kind}")
        index += 1

        while index < len(lines) and lines[index].startswith(">"):
            body = lines[index][1:]
            if body.startswith(" "):
                body = body[1:]
            result.append(f"    {body}" if body else "")
            index += 1

        result.append("")

    return "\n".join(result)


def on_page_markdown(markdown: str, **_: Any) -> str:
    markdown = markdown.replace("../frontend/guides/", "../guides/")
    markdown = markdown.replace("../frontend/assets/", "../assets/")
    return _convert_github_alerts(markdown)
