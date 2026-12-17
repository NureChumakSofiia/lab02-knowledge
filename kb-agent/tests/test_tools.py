from kb.tools import KnowledgeTools
from kb.writer import write_note


def test_search_returns_sources(tools):
    result = tools.search_knowledge("useMemo зберігає результат обчислення між рендерами")
    assert result.startswith("<fragment")
    assert 'source="[[useMemo#' in result


def test_threshold(tools):
    strict = KnowledgeTools(tools.store, tools.vault, max_distance=0.01)
    assert strict.search_knowledge("рецепт грибного супу").startswith("NOT_FOUND")


def test_read_note(tools):
    assert 'path="Продуктивність/useMemo.md"' in tools.read_note("useMemo")
    assert tools.read_note("NonexistentNote").startswith("NOT_FOUND")
    assert tools.read_note("../../outside.md").startswith("ERROR")


def test_write_requires_confirmation(tools):
    result = write_note(tools, "Тестова нотатка", "Нова інформація.",
                        allow_write=True, confirm=lambda _: False)
    assert result.startswith("NOT_WRITTEN")
    assert not (tools.vault / "Inbox/Тестова нотатка.md").exists()


def test_write_permission_and_path(tools):
    denied = write_note(tools, "Тестова нотатка", "Нова інформація.",
                        confirm=lambda _: True)
    assert denied.startswith("ERROR")
    traversal = write_note(tools, "../outside", "Текст",
                           allow_write=True, confirm=lambda _: True)
    assert traversal.startswith("ERROR")


def test_write_and_index(tools):
    result = write_note(tools, "Правило", "Тестове правило [[useMemo]].",
                        allow_write=True, confirm=lambda _: True)
    assert result.startswith("WRITTEN:")
    path = tools.vault / "Inbox/Правило.md"
    assert path.is_file()
    assert "Inbox/Правило.md" in tools.store.indexed_hashes()
    again = write_note(tools, "Правило", "Заміна.",
                       allow_write=True, confirm=lambda _: True)
    assert again.startswith("ERROR")
    assert "Тестове правило" in path.read_text(encoding="utf-8")
