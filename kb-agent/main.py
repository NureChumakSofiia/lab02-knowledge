import argparse
import json
import time
from datetime import datetime
from pathlib import Path

from google.genai.errors import APIError

from agent.loop import run_agent
from agent.reasoning import MODEL
from baseline import one_shot_answer, rag_answer
from kb.tools import build_tools


def save_trace(payload: dict) -> Path:
    directory = Path("traces")
    directory.mkdir(exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    path = directory / f"{payload['mode']}_{timestamp}.json"
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def run_mode(goal: str, mode: str, allow_write: bool = False) -> dict:
    started = time.perf_counter()
    payload = {
        "mode": mode, "model": MODEL, "goal": goal, "steps": 0,
        "llm_calls": 0, "tool_calls": 0, "embedding_calls": 0,
        "stop_reason": "completed", "final_answer": "", "trace": [],
    }
    tools = None

    try:
        if mode == "oneshot":
            payload["llm_calls"] = 1
            payload["final_answer"] = one_shot_answer(goal)
        else:
            tools = build_tools()
            if mode == "rag":
                payload["tool_calls"] = 1
                observation = tools.search_knowledge(goal)
                payload["trace"].append({
                    "step": 1, "action": "search_knowledge",
                    "arguments": {"query": goal}, "observation": observation
                })
                payload["llm_calls"] = 1
                payload["final_answer"] = rag_answer(goal, tools, observation)
            else:
                state = run_agent(goal, tools, allow_write=allow_write)
                payload.update(
                    steps=state.step, llm_calls=state.llm_calls,
                    tool_calls=state.tool_calls, stop_reason=state.stop_reason,
                    final_answer=state.final_answer, trace=state.trace
                )
    except APIError as exc:
        payload["stop_reason"] = "api_error"
        payload["final_answer"] = f"Помилка Gemini API ({exc.code})."

    if tools is not None:
        payload["embedding_calls"] = tools.store.embedder.calls
    payload["seconds"] = round(time.perf_counter() - started, 2)
    return payload


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("goal")
    parser.add_argument("--mode", choices=["agent", "oneshot", "rag"], default="agent")
    parser.add_argument("--allow-write", action="store_true")
    args = parser.parse_args()
    if args.allow_write and args.mode != "agent":
        parser.error("--allow-write is only available in agent mode")

    payload = run_mode(args.goal, args.mode, args.allow_write)
    print("\nFINAL ANSWER:")
    print(payload["final_answer"])
    print(f"\nMode: {payload['mode']}")
    print(f"Steps: {payload['steps']}")
    print(f"LLM calls: {payload['llm_calls']}")
    print(f"Tool calls: {payload['tool_calls']}")
    print(f"Embedding calls: {payload['embedding_calls']}")
    print(f"Stop reason: {payload['stop_reason']}")
    print(f"Time: {payload['seconds']} s")
    print(f"Trace saved: {save_trace(payload)}")


if __name__ == "__main__":
    main()
