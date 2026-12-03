import pytest

from vault_doctor.links import extract_links, normalise_target


@pytest.mark.parametrize(
    ("body", "expected"),
    [
        ("See [[Target]].", {"target"}),
        ("See [[Target|an alias]].", {"target"}),
        ("See [[Target#Heading]].", {"target"}),
        ("See [[Target#Heading|alias]].", {"target"}),
        ("See [[Target^block-id]].", {"target"}),
        ("See [[folder/Target]].", {"target"}),
        ("See [[Target.md]].", {"target"}),
        ("[[One]] and [[Two]] and [[one]]", {"one", "two"}),
        ("Same note: [[#Heading]]", set()),
        ("Image: ![[diagram.png]]", set()),
        ("Embedded note: ![[Target]]", {"target"}),
        ("Inline code: `[[Target]]`", set()),
        ("```\n[[Target]]\n```", set()),
        ("No links here.", set()),
    ],
)
def test_extract_links(body: str, expected: set[str]) -> None:
    assert extract_links(body) == expected


def test_normalise_target() -> None:
    assert normalise_target("  Folder/Some Note.md ") == "some note"
    assert normalise_target(r"Folder\Some Note") == "some note"
