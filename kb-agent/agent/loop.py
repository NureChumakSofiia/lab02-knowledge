from google.genai.errors import APIError

import time
from collections.abc import Callable

from kb.tools import KnowledgeTools
from kb.writer import write_note, confirm_in_terminal

from .errors import DecisionError
from .reasoning import get_decision
from .state import AgentState
from .validator import validate_decision

MAX_STEPS = 8
MAX_LLM_CALLS = 10
MAX_OBSERVATION_CHARS = 6000

DecideFn = Callable[[str, list[str], int, int], dict]


def execute_action(decision: dict, state: AgentState, tools: KnowledgeTools,
                   allow_write=False, confirm=confirm_in_terminal) -> str | None:
    action = decision["action"]
    arguments = decision["arguments"]

    if action == "search_knowledge":
        state.tool_calls += 1
        return tools.search_knowledge(arguments["query"], arguments.get("tag"))

    if action == "read_note":
        state.tool_calls += 1
        return tools.read_note(arguments["path"])

    if action == "write_note":
        state.tool_calls += 1
        return write_note(tools, arguments["title"], arguments["content"],
                          arguments.get("source"), allow_write=allow_write,
                          confirm=confirm)

    if action == "finish":
        if state.tool_calls == 0:
            raise DecisionError("Use a knowledge-base action before finishing.")
        state.final_answer = arguments["answer"]
        state.finished = True
        state.stop_reason = "finish"
        return None

    raise DecisionError(f"No handler for action {action!r}")


def print_step(record: dict) -> None:
    print(f"\nSTEP {record['step']}")
    print(f"ACTION: {record['action']} {record['arguments'] or ''}")
    if record.get("decision_summary"):
        print(f"DECISION: {record['decision_summary']}")
    if record["observation"] is not None:
        text = record["observation"]
        if len(text) > 600:
            text = text[:600] + f" ... ({len(text)} chars)"
        print(f"OBSERVATION: {text}")
    print(f"TIME: {record['seconds']} s")


def run_agent(
    goal: str,
    tools: KnowledgeTools,
    decide: DecideFn = get_decision,
    max_steps: int = MAX_STEPS,
    max_llm_calls: int = MAX_LLM_CALLS,
    *,
    allow_write: bool = False,
    confirm=confirm_in_terminal
) -> AgentState:
    state = AgentState(goal=goal)

    while not state.finished:
        if state.step >= max_steps:
            state.finished = True
            state.stop_reason = "max_steps"
            state.final_answer = f"Агент зупинився: вичерпано ліміт кроків ({max_steps})."
            break

        if state.llm_calls >= max_llm_calls:
            state.finished = True
            state.stop_reason = "max_llm_calls"
            state.final_answer = f"Агент зупинився: вичерпано ліміт викликів LLM ({max_llm_calls})."
            break

        state.step += 1
        record = {"step": state.step}
        decision = None
        started = time.perf_counter()

        try:
            state.llm_calls += 1
            decision = decide(state.goal, state.observations, state.step, max_steps)
            validate_decision(decision)
            observation = execute_action(decision, state, tools, allow_write, confirm)
            record.update(action=decision["action"], arguments=decision["arguments"],
                          decision_summary=decision["decision_summary"])

        except DecisionError as exc:
            observation = f"ERROR: {exc}"
            record.update(action="rejected", arguments=None,
                          decision_summary="", rejected=decision)

        except APIError as exc:
            observation = f"API_ERROR: {exc.code}"
            record.update(action="api_error", arguments=None, decision_summary="")
            state.finished = True
            state.stop_reason = "api_error"
            state.final_answer = f"Агент зупинився через помилку Gemini API ({exc.code})."

        if observation is not None and len(observation) > MAX_OBSERVATION_CHARS:
            observation = observation[:MAX_OBSERVATION_CHARS] + "\n[...truncated]"
        record["observation"] = observation
        record["seconds"] = round(time.perf_counter() - started, 2)
        state.trace.append(record)

        if observation is not None:
            state.observations.append(observation)

        print_step(record)

    return state
