"""Check that every relative link in the documentation leads to a file, and every anchor to a heading.

    python3 tools/check_links.py

Links to other sites are not looked at.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FENCE = re.compile(r"^[ \t]*```.*?^[ \t]*```[ \t]*$", re.M | re.S)
CODE = re.compile(r"`[^`\n]+`")
LINK = re.compile(r'\]\(([^)\s]+)(?:\s+"[^"]*")?\)|(?:src|href)="([^"]+)"')
HEADING = re.compile(r"^#{1,6}[ \t]+(.+?)[ \t]*$", re.M)


def anchors(text: str) -> set[str]:
    """The names that GitHub gives the headings of a document."""
    found: set[str] = set()
    for title in HEADING.findall(FENCE.sub("", text)):
        title = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", title)
        name = re.sub(r"[^\w\- ]", "", title).lower().replace(" ", "-")
        at, n = name, 0
        while at in found:
            n += 1
            at = f"{name}-{n}"
        found.add(at)
    return found


def problems() -> list[str]:
    pages = sorted(p for p in ROOT.rglob("*.md") if ".git" not in p.relative_to(ROOT).parts)
    headings = {p: anchors(p.read_text(encoding="utf-8")) for p in pages}
    out = []
    for page in pages:
        text = CODE.sub("", FENCE.sub("", page.read_text(encoding="utf-8")))
        for groups in LINK.findall(text):
            link = groups[0] or groups[1]
            if re.match(r"[a-z][a-z0-9+.-]*:", link):
                continue
            path, _, anchor = link.partition("#")
            target = (page.parent / path).resolve() if path else page
            if not target.is_relative_to(ROOT) or not target.exists():
                out.append(f"{page.relative_to(ROOT)}: {link}: nothing is there")
            elif anchor and anchor not in headings.get(target, set()):
                out.append(f"{page.relative_to(ROOT)}: {link}: there is no such heading")
    return out


if __name__ == "__main__":
    found = problems()
    print("\n".join(found) or "All links lead somewhere.")
    sys.exit(1 if found else 0)
