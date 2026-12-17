import pytest

from agent.errors import DecisionError
from agent.validator import validate_decision


@pytest.mark.parametrize("action, arguments", [
    ("search_knowledge", {"query": "useMemo"}),
    ("search_knowledge", {"query": "React", "tag": "performance"}),
    ("read_note", {"path": "Продуктивність/useMemo.md"}),
    ("write_note", {"title": "Правило", "content": "Текст"}),
    ("finish", {"answer": "Готово"}),
])
def test_valid_decision(action, arguments):
    validate_decision({"action": action, "arguments": arguments,
                       "decision_summary": "Valid decision"})


@pytest.mark.parametrize("decision", [
    {"action": "delete_note", "arguments": {"path": "a.md"}},
    {"action": "search_knowledge", "arguments": {}},
    {"action": "search_knowledge", "arguments": {"query": 123}},
    {"action": "search_knowledge", "arguments": {"query": ""}},
    {"action": "finish"},
    {"action": "finish", "arguments": {"answer": "OK", "extra": "value"}},
    {"action": "finish", "arguments": {"answer": "OK"}, "decision_summary": ""},
])
def test_invalid_decision(decision):
    with pytest.raises(DecisionError):
        validate_decision(decision)
