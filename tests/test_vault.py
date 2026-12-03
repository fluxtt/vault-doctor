import pytest

from vault_doctor.note import load_note
from vault_doctor.vault import Vault


def test_loads_all_notes(vault: Vault) -> None:
    assert set(vault.notes) == {"alpha", "beta", "gamma", "orphan"}
    assert vault.errors == []


def test_note_fields(vault: Vault) -> None:
    alpha = vault.get("Alpha")
    assert alpha is not None
    assert alpha.title == "Alpha"
    assert alpha.metadata["type"] == "zettel"
    assert alpha.tags == ["testing"]
    assert alpha.outgoing_links == {"beta", "gamma"}


def test_empty_tags_is_empty_list(vault: Vault) -> None:
    assert vault.get("Orphan").tags == []


def test_inbound_index(vault: Vault) -> None:
    assert vault.inbound["alpha"] == {"beta", "gamma"}
    assert vault.inbound["beta"] == {"alpha"}
    assert vault.inbound["gamma"] == {"alpha"}
    assert vault.inbound["orphan"] == set()


def test_without_inbound(vault: Vault) -> None:
    assert [n.title for n in vault.without_inbound()] == ["Orphan"]


def test_unresolved_links(vault: Vault) -> None:
    assert vault.unresolved_links() == {"gamma": {"missing note"}}


def test_bad_frontmatter_is_collected(tmp_path) -> None:
    (tmp_path / "Good.md").write_text("---\ntype: zettel\n---\nText", encoding="utf-8")
    (tmp_path / "Bad.md").write_text("---\ntype: [unclosed\n---\nText", encoding="utf-8")
    vault = Vault.load(tmp_path)
    assert list(vault.notes) == ["good"]
    assert len(vault.errors) == 1
    assert "Bad.md" in str(vault.errors[0])


def test_missing_folder_raises(tmp_path) -> None:
    with pytest.raises(FileNotFoundError):
        Vault.load(tmp_path / "nope")


def test_note_without_frontmatter(tmp_path) -> None:
    path = tmp_path / "Plain.md"
    path.write_text("Just text with [[Link]].", encoding="utf-8")
    note = load_note(path)
    assert note.metadata == {}
    assert note.outgoing_links == {"link"}
