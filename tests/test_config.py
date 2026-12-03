from pathlib import Path

import pytest

from vault_doctor.config import ConfigError, load_config


def write(tmp_path: Path, text: str) -> Path:
    path = tmp_path / "vault-doctor.toml"
    path.write_text(text, encoding="utf-8")
    return path


def test_full_config(tmp_path: Path) -> None:
    path = write(
        tmp_path,
        """
[vault]
path = 'vault'
notes_folder = "Notes"

[rules]
max_words = 400
allowed_tags = ["#Networking", "python"]
""",
    )
    cfg = load_config(path)
    assert cfg.vault_path == (tmp_path / "vault").resolve()
    assert cfg.notes_path == (tmp_path / "vault" / "Notes").resolve()
    assert cfg.max_words == 400
    assert cfg.allowed_tags == {"networking", "python"}


def test_defaults(tmp_path: Path) -> None:
    cfg = load_config(write(tmp_path, "[vault]\npath = 'vault'\n"))
    assert cfg.notes_folder == "000 Zettelkasten"
    assert cfg.max_words == 600
    assert cfg.allowed_tags == frozenset()


def test_missing_file(tmp_path: Path) -> None:
    with pytest.raises(ConfigError, match="not found"):
        load_config(tmp_path / "nope.toml")


def test_missing_vault_path(tmp_path: Path) -> None:
    with pytest.raises(ConfigError, match="path is required"):
        load_config(write(tmp_path, "[rules]\nmax_words = 100\n"))


def test_bad_max_words(tmp_path: Path) -> None:
    with pytest.raises(ConfigError, match="max_words"):
        load_config(write(tmp_path, "[vault]\npath = 'v'\n[rules]\nmax_words = 'lots'\n"))


def test_bad_toml(tmp_path: Path) -> None:
    with pytest.raises(ConfigError):
        load_config(write(tmp_path, "[vault\n"))
