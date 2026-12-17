import argparse
import json
from pathlib import Path

from kb.store import KnowledgeStore

SET_PATH = Path(__file__).with_name("retrieval_set.json")


def evaluate(store: KnowledgeStore, cases: list[dict], k: int,
             max_distance: float) -> dict:
    rows, hits_at_k, reciprocal = [], 0, 0.0
    in_scope = [c for c in cases if c["expected"]]
    false_accepts = 0

    for case in cases:
        hits = store.search(case["query"], k)
        paths = [h.path for h in hits]
        best = hits[0].distance if hits else None
        correct = [
            (i, h.distance)
            for i, h in enumerate(hits, 1)
            if h.path in case["expected"]
        ]

        if case["expected"]:
            rank = correct[0][0] if correct else None
            hits_at_k += rank is not None
            reciprocal += 1 / rank if rank else 0.0
        else:
            rank = None
            false_accepts += best is not None and best <= max_distance

        correct_distance = min((d for _, d in correct), default=None)
        rows.append({
            "query": case["query"],
            "expected": case["expected"],
            "top": paths,
            "rank": rank,
            "best_distance": best,
            "best_expected_distance": correct_distance,
            "accepted": best is not None and best <= max_distance,
            "expected_accepted": correct_distance is not None and correct_distance <= max_distance,
        })

    n = len(in_scope) or 1
    positives = [r["best_expected_distance"] for r in rows if r["expected"] and r["best_expected_distance"] is not None]
    negatives = [r["best_distance"] for r in rows if not r["expected"] and r["best_distance"] is not None]

    lower = max(positives) if len(positives) == len(in_scope) and positives else None
    upper = min(negatives) if negatives else None
    suggested = (lower + upper) / 2 if lower is not None and upper is not None and lower < upper else None

    return {
        "k": k,
        "hit_at_k": round(hits_at_k / n, 3),
        "mrr": round(reciprocal / n, 3),
        "out_of_scope_accepted": false_accepts,
        "max_distance": max_distance,
        "calibration": {
            "max_correct_distance": lower,
            "min_out_of_scope_distance": upper,
            "suggested_threshold": suggested,
        },
        "rows": rows,
    }


def fmt(value):
    return f"{value:.3f}" if value is not None else "—"


def main() -> None:
    from kb.config import load_config
    from kb.embedder import GeminiEmbedder

    parser = argparse.ArgumentParser()
    parser.add_argument("-k", type=int, default=4)
    args = parser.parse_args()
    cfg = load_config()
    embedder = GeminiEmbedder(cfg.embed_model, cfg.embed_dim)
    store = KnowledgeStore(embedder, cfg.collection, cfg.chroma_path)
    report = evaluate(
        store,
        json.loads(SET_PATH.read_text(encoding="utf-8")),
        args.k,
        cfg.max_distance,
    )

    print("rank  best   correct  query")
    for r in report["rows"]:
        print(f"{str(r['rank']):>4}  {fmt(r['best_distance']):>5}  {fmt(r['best_expected_distance']):>7}  {r['query']}")
    print(f"\nhit@{report['k']} = {report['hit_at_k']}, MRR = {report['mrr']}")
    print(f"out-of-scope accepted at {report['max_distance']}: {report['out_of_scope_accepted']}")
    cal = report["calibration"]
    print(f"max correct distance: {fmt(cal['max_correct_distance'])}")
    print(f"min out-of-scope distance: {fmt(cal['min_out_of_scope_distance'])}")
    if cal["suggested_threshold"] is not None:
        print(f"Suggested KB_MAX_DISTANCE: {cal['suggested_threshold']:.6f}")
    else:
        print("No perfect separating threshold found.")

    SET_PATH.with_name("results.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
