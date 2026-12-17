import hashlib
import json
from pathlib import Path

from main import run_mode, save_trace
from agent.reasoning import MODEL
from eval.citations import check_trace
from kb.config import load_config
from kb.vault import iter_notes

CASES = [
    ("A", "Як зберігати кількість натискань на кнопку в React?"),
    ("B", "Коли useMemo справді прискорює рендер, а коли шкодить?"),
    ("C", "Прочитай повністю нотатку про useEffect та поясни приклад таймера з очищенням."),
    ("D", "Як створити вкладені маршрути за допомогою React Router?"),
    ("E", "Який поріг часу повторного обчислення встановлено нашим локальним правилом оптимізації useMemo?"),
]

MODES = ("oneshot", "rag", "agent")
OUT = Path("eval/experiment_results.json")


def configuration():
    cfg = load_config()
    notes = [{"path": n.path, "hash": n.content_hash} for n in iter_notes(cfg.vault_path)]
    digest = hashlib.sha256(json.dumps(notes, ensure_ascii=False).encode()).hexdigest()
    return {
        "model": MODEL,
        "embedding_model": cfg.embed_model,
        "max_distance": cfg.max_distance,
        "top_k": cfg.top_k,
        "vault_hash": digest,
        "note_count": len(notes),
        "cases": [{"type": kind, "query": query} for kind, query in CASES],
    }


def save(report):
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")


def summarize(results):
    print("\nType  Mode     LLM   Embed   Seconds  Citations   Stop")
    for r in results:
        print(
            f"{r['type']:<5} {r['mode']:<8} {r['llm_calls']:>3} "
            f"{r['embedding_calls']:>7} {r['seconds']:>9.2f}  "
            f"{r['valid_citations']}/{r['cited']: <10}  {r['stop_reason']}"
        )


def main():
    config = configuration()
    if OUT.exists():
        report = json.loads(OUT.read_text(encoding="utf-8"))
        if report["configuration"] != config:
            raise SystemExit("Базу знань або параметри змінено. Збережіть попередній звіт окремо.")
    else:
        report = {"configuration": config, "results": []}

    results = report["results"]
    for kind, question in CASES:
        for mode in MODES:
            existing = next(
                (r for r in results if r["type"] == kind and r["mode"] == mode),
                None,
            )
            if existing and existing["stop_reason"] in {"completed", "finish"}:
                continue

            print(f"\n=== {kind} / {mode} ===", flush=True)
            data = run_mode(question, mode)
            trace = save_trace(data)
            citations = check_trace(data)
            record = {
                "type": kind,
                "mode": mode,
                "query": question,
                "answer": data["final_answer"],
                "stop_reason": data["stop_reason"],
                "steps": data["steps"],
                "llm_calls": data["llm_calls"],
                "tool_calls": data["tool_calls"],
                "embedding_calls": data["embedding_calls"],
                "seconds": data["seconds"],
                "cited": citations["cited"],
                "valid_citations": citations["valid"],
                "invalid_citations": citations["invalid"],
                "groundedness": (
                    citations["valid"] / citations["cited"] if citations["cited"] else 0
                ),
                "trace_file": trace.as_posix(),
                "accuracy": None,
                "hallucination": None,
            }
            if existing is not None:
                results.remove(existing)
            results.append(record)
            save(report)
            print(record["answer"], flush=True)
            print(f"Saved: {trace}", flush=True)

            if data["stop_reason"] == "api_error":
                summarize(results)
                print("\nПомилка API. Запустіть команду повторно після її усунення.")
                return

    summarize(results)
    print(f"\nSaved {len(results)} results to {OUT}")


if __name__ == "__main__":
    main()
