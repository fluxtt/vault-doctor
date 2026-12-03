"""One markdown note: frontmatter, body and links."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import frontmatter
import yaml

from vault_doctor.links import extract_links, normalise_target


class NoteError(Exception):
    """A note could not be read or parsed."""

    def __init__(self, path: Path, message: str) -> None:
        super().__init__(f"{path.name}: {message}")
        self.path = path


@dataclass
class Note:
    path: Path
    title: str
    metadata: dict[str, Any]
    body: str
    outgoing_links: set[str] = field(default_factory=set)

    @property
    def key(self) -> str:
        """Normalised title, used to match links to this note."""
        return normalise_target(self.title)

    @property
    def tags(self) -> list[str]:
        raw = self.metadata.get("tags") or []
        if isinstance(raw, str):
            raw = [raw]
        return [str(t).lstrip("#").lower() for t in raw if t]

    @property
    def word_count(self) -> int:
        return len(self.body.split())


def load_note(path: Path) -> Note:
    path = Path(path)
    try:
        post = frontmatter.load(path, encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        raise NoteError(path, f"cannot read file ({e})") from e
    except yaml.YAMLError as e:
        raise NoteError(path, f"bad frontmatter ({e})") from e

    return Note(
        path=path,
        title=path.stem,
        metadata=dict(post.metadata),
        body=post.content,
        outgoing_links=extract_links(post.content),
    )
