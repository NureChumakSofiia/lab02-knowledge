import json
import re
import sys
from pathlib import Path

CITATION = re.compile(r"\[\[([^\]]+)\]\]")
SOURCE = re.compile(r'source="\[\[([^\]]+)\]\]"')


def check_citations(answer: str, observations: list[str]) -> dict:
    cited = CITATION.findall(answer or "")
    sources = {s for obs in observations for s in SOURCE.findall(obs or "")}
    titles = {s.split("#")[0] for s in sources}
    valid = [c for c in cited if c in sources or ("#" not in c and c in titles)]
    return {
        "cited": len(cited),
        "valid": len(valid),
        "invalid": sorted(set(cited) - set(valid)),
        "grounded": bool(cited) and len(valid) == len(cited),
    }


def check_trace(data: dict) -> dict:
    observations = [r["observation"] for r in data["trace"] if r.get("observation")]
    return check_citations(data["final_answer"], observations)


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python -m eval.citations traces/file.json")
    for filename in sys.argv[1:]:
        data = json.loads(Path(filename).read_text(encoding="utf-8"))
        print(filename)
        print(json.dumps(check_trace(data), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
