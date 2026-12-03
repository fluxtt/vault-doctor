"""Find [[wikilinks]] in note text."""

from __future__ import annotations

import re

# [[Target]], [[Target|alias]], [[Target#Heading]], [[Target^block]], ![[embed]]
WIKILINK_RE = re.compile(
    r"(?P<embed>!?)\[\[(?P<target>[^\[\]|#^]*)(?:[#^][^\[\]|]*)?(?:\|[^\[\]]*)?\]\]"
)
FENCED_CODE_RE = re.compile(r"^(```|~~~).*?^\1", re.MULTILINE | re.DOTALL)
INLINE_CODE_RE = re.compile(r"`[^`\n]*`")


def normalise_target(name: str) -> str:
    """Make a link target or note title comparable.

    Obsidian ignores case, a folder prefix and a ".md" suffix when it resolves a link.
    """
    name = name.strip().replace("\\", "/").rsplit("/", 1)[-1]
    if name.lower().endswith(".md"):
        name = name[:-3]
    return name.casefold()


def _strip_code(text: str) -> str:
    text = FENCED_CODE_RE.sub("", text)
    return INLINE_CODE_RE.sub("", text)


def extract_links(body: str) -> set[str]:
    """Return the normalised note targets that a note body links to.

    Links inside code, links to the same note ([[#Heading]]) and embeds of
    non-note files (for example ![[diagram.png]]) are ignored.
    """
    targets: set[str] = set()
    for match in WIKILINK_RE.finditer(_strip_code(body)):
        raw = match.group("target").strip()
        if not raw:
            continue
        if (
            match.group("embed")
            and "." in raw.rsplit("/", 1)[-1]
            and not raw.lower().endswith(".md")
        ):
            continue
        targets.add(normalise_target(raw))
    return targets
