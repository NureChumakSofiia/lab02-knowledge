import pytest

from kb.chunker import chunk_note
from kb.vault import iter_notes, parse_note, resolve_note_path


def test_read_properties_and_links(vault):
    note = parse_note(vault, vault / "Компоненти/Props.md")
    assert note.title == "Props"
    assert "react" in note.tags
    assert "components" in note.tags
    assert "source" in note.properties
    assert "updated" in note.properties
    assert "Функціональні компоненти" in note.links


def test_resolve_note(vault):
    assert resolve_note_path(vault, "useMemo").name == "useMemo.md"
    with pytest.raises(ValueError):
        resolve_note_path(vault, "../../outside.md")
    with pytest.raises(FileNotFoundError):
        resolve_note_path(vault, "MissingNote")


def test_chunk_by_headings(vault):
    note = parse_note(vault, vault / "Продуктивність/useMemo.md")
    chunks = chunk_note(note)
    assert len(chunks) >= 3
    assert chunks[0].heading.endswith("Ключові положення")
    assert any(c.heading.endswith("Приклад") for c in chunks)
    assert all(c.id == f"{note.path}::{i}" for i, c in enumerate(chunks))


def test_fixture_count(vault):
    assert len(list(iter_notes(vault))) == 6
