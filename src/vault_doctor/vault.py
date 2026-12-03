"""Load all notes in a folder and index the links between them."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

from vault_doctor.links import normalise_target
from vault_doctor.note import Note, NoteError, load_note


@dataclass
class Vault:
    root: Path
    notes: dict[str, Note] = field(default_factory=dict)
    errors: list[NoteError] = field(default_factory=list)
    inbound: dict[str, set[str]] = field(default_factory=dict)

    @classmethod
    def load(cls, notes_path: Path) -> Vault:
        notes_path = Path(notes_path)
        if not notes_path.is_dir():
            raise FileNotFoundError(f"Notes folder not found: {notes_path}")

        vault = cls(root=notes_path)
        for path in sorted(notes_path.rglob("*.md")):
            try:
                note = load_note(path)
            except NoteError as e:
                vault.errors.append(e)
                continue
            if note.key in vault.notes:
                other = vault.notes[note.key].path.relative_to(notes_path)
                vault.errors.append(NoteError(path, f"same name as {other}"))
                continue
            vault.notes[note.key] = note

        vault._build_inbound()
        return vault

    def _build_inbound(self) -> None:
        inbound: dict[str, set[str]] = defaultdict(set)
        for note in self.notes.values():
            for target in note.outgoing_links:
                if target in self.notes and target != note.key:
                    inbound[target].add(note.key)
        self.inbound = {key: inbound.get(key, set()) for key in self.notes}

    def get(self, title: str) -> Note | None:
        return self.notes.get(normalise_target(title))

    def without_inbound(self) -> list[Note]:
        """Notes that no other note links to."""
        return [self.notes[k] for k, sources in self.inbound.items() if not sources]

    def unresolved_links(self) -> dict[str, set[str]]:
        """For each note, the link targets that are not notes in this folder."""
        result: dict[str, set[str]] = {}
        for note in self.notes.values():
            missing = {t for t in note.outgoing_links if t not in self.notes}
            if missing:
                result[note.key] = missing
        return result
