"""Load settings from vault-doctor.toml."""

from __future__ import annotations

import tomllib
from dataclasses import dataclass, field
from pathlib import Path

DEFAULT_CONFIG_NAME = "vault-doctor.toml"


class ConfigError(Exception):
    """The config file is missing or has a bad value."""


@dataclass(frozen=True)
class Config:
    vault_path: Path
    notes_folder: str = "000 Zettelkasten"
    max_words: int = 600
    allowed_tags: frozenset[str] = field(default_factory=frozenset)

    @property
    def notes_path(self) -> Path:
        return self.vault_path / self.notes_folder


def load_config(path: Path | None = None) -> Config:
    """Read the config file. A relative vault path is relative to the config file."""
    path = Path(path) if path else Path.cwd() / DEFAULT_CONFIG_NAME
    if not path.is_file():
        raise ConfigError(
            f"Config file not found: {path}. "
            f"Copy vault-doctor.example.toml to {DEFAULT_CONFIG_NAME} and edit it."
        )

    with path.open("rb") as f:
        try:
            data = tomllib.load(f)
        except tomllib.TOMLDecodeError as e:
            raise ConfigError(f"{path}: {e}") from e

    vault = data.get("vault", {})
    rules = data.get("rules", {})

    raw_vault_path = vault.get("path")
    if not raw_vault_path:
        raise ConfigError(f"{path}: [vault] path is required.")
    vault_path = Path(raw_vault_path).expanduser()
    if not vault_path.is_absolute():
        vault_path = (path.parent / vault_path).resolve()

    max_words = rules.get("max_words", 600)
    if not isinstance(max_words, int) or max_words <= 0:
        raise ConfigError(f"{path}: [rules] max_words must be a positive whole number.")

    allowed_tags = rules.get("allowed_tags", [])
    if not isinstance(allowed_tags, list) or not all(isinstance(t, str) for t in allowed_tags):
        raise ConfigError(f"{path}: [rules] allowed_tags must be a list of strings.")

    return Config(
        vault_path=vault_path,
        notes_folder=vault.get("notes_folder", "000 Zettelkasten"),
        max_words=max_words,
        allowed_tags=frozenset(t.lstrip("#").lower() for t in allowed_tags),
    )
