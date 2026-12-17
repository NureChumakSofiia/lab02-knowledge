from agent.loop import run_agent
from eval.citations import check_citations


def decision(action, **arguments):
    return {"action": action, "arguments": arguments, "decision_summary": action}


def scripted(decisions):
    queue = iter(decisions)
    return lambda goal, observations, step, max_steps: next(queue)


def test_search_read_finish(tools):
    decide = scripted([
        decision("search_knowledge", query="useMemo обчислення"),
        decision("read_note", path="Продуктивність/useMemo.md"),
        decision("finish", answer="Збереження результатів обчислень. [[useMemo]]"),
    ])
    state = run_agent("Що таке useMemo?", tools, decide=decide)

    assert state.stop_reason == "finish"
    assert state.llm_calls == 3 and state.tool_calls == 2
    assert state.observations[0].startswith("<fragment")
    assert state.observations[1].startswith("<note")
    assert check_citations(state.final_answer, state.observations)["grounded"]


def test_rejected_action(tools):
    decide = scripted([
        decision("delete_note", path="Продуктивність/useMemo.md"),
        decision("search_knowledge", query="useMemo"),
        decision("finish", answer="Готово"),
    ])
    state = run_agent("Тест", tools, decide=decide)
    assert state.observations[0].startswith("ERROR: Unknown action")
    assert state.stop_reason == "finish"
    assert (tools.vault / "Продуктивність/useMemo.md").exists()


def test_max_steps(tools):
    def endless(*args):
        return decision("search_knowledge", query="useMemo")
    state = run_agent("Тест", tools, decide=endless, max_steps=3)
    assert state.stop_reason == "max_steps" and state.step == 3


def test_max_llm_calls(tools):
    def endless(*args):
        return decision("search_knowledge", query="useMemo")
    state = run_agent("Тест", tools, decide=endless, max_llm_calls=2)
    assert state.stop_reason == "max_llm_calls" and state.llm_calls == 2


def test_finish_without_tools_rejected(tools):
    state = run_agent("Тест", tools, decide=lambda *a: decision("finish", answer="OK"), max_steps=1)
    assert state.trace[0]["action"] == "rejected"
    assert state.stop_reason == "max_steps"


def test_invalid_citation():
    obs = ['<fragment source="[[useMemo#Ключові положення]]">Text</fragment>']
    result = check_citations("Факт [[useMemo#Вигаданий розділ]]", obs)
    assert result["invalid"] == ["useMemo#Вигаданий розділ"]
    assert not result["grounded"]
