from .errors import DecisionError


ALLOWED_ACTIONS = {
    "search_knowledge": {"required": {"query"}, "optional": {"tag"}},
    "read_note": {"required": {"path"}, "optional": set()},
    "write_note": {"required": {"title", "content"}, "optional": {"source"}},
    "finish": {"required": {"answer"}, "optional": set()},
}


def validate_decision(decision: dict) -> None:
    if not isinstance(decision, dict):
        raise DecisionError("Decision must be a JSON object")

    action = decision.get("action")
    if not isinstance(action, str) or action not in ALLOWED_ACTIONS:
        raise DecisionError(f"Unknown action: {action!r}")

    arguments = decision.get("arguments")
    if not isinstance(arguments, dict):
        raise DecisionError("Arguments must be a JSON object")

    spec = ALLOWED_ACTIONS[action]
    missing = spec["required"] - arguments.keys()
    if missing:
        raise DecisionError(f"Missing arguments: {sorted(missing)}")

    extra = arguments.keys() - spec["required"] - spec["optional"]
    if extra:
        raise DecisionError(f"Unexpected arguments: {sorted(extra)}")

    for key, value in arguments.items():
        if value is None and key in spec["optional"]:
            continue
        if not isinstance(value, str) or not value.strip():
            raise DecisionError(f"Argument {key!r} must be a non-empty string")

    summary = decision.get("decision_summary")
    if not isinstance(summary, str) or not summary.strip():
        raise DecisionError("Invalid decision_summary")
