"""JSON schemas for Claude's answers, and the checks that make sure an answer only refers to what we sent."""

TOPICS = ["claude-code", "anthropic", "agents", "tools", "models", "practices", "research", "other"]
_points = {"type": "array", "items": {"type": "string", "maxLength": 400}, "maxItems": 4}

ARTICLES = {
    "type": "object", "required": ["items"],
    "properties": {"items": {"type": "array", "items": {
        "type": "object", "required": ["i", "keep", "reason", "topic", "score", "points", "same_as"],
        "properties": {
            "i": {"type": "integer"}, "keep": {"type": "boolean"}, "reason": {"type": "string", "maxLength": 200},
            "topic": {"type": "string", "enum": TOPICS}, "score": {"type": "integer", "minimum": 1, "maximum": 5},
            "points": _points, "same_as": {"type": ["string", "null"]}}}}},
}

RELEASE = {
    "type": "object", "required": ["versions", "new", "changed", "fixes", "enterprise_count", "other_count"],
    "properties": {
        "versions": {"type": "array", "items": {"type": "string", "maxLength": 40}},
        "new": _points, "changed": _points, "fixes": _points,
        "enterprise_count": {"type": "integer", "minimum": 0}, "other_count": {"type": "integer", "minimum": 0}},
}


def clip(points, n, length=400):
    return [str(p).strip()[:length] for p in (points or []) if str(p).strip()][:n]


def check_articles(answer, n_items, recent_ids):
    """Keep only entries for indexes we sent, one each, with values we can trust."""
    out = {}
    for e in answer.get("items", []):
        i = e.get("i")
        if not isinstance(i, int) or not 0 <= i < n_items or i in out:
            continue
        same = e.get("same_as")
        if same not in recent_ids and not (isinstance(same, str) and same.startswith("i:")):
            same = None
        out[i] = {"keep": bool(e.get("keep")), "reason": str(e.get("reason", ""))[:200],
                  "topic": e.get("topic") if e.get("topic") in TOPICS else "other",
                  "score": min(5, max(1, int(e.get("score") or 1))), "points": clip(e.get("points"), 3),
                  "same_as": same}
    return out


def check_release(answer):
    return {"versions": clip(answer.get("versions"), 20, 40), "new": clip(answer.get("new"), 4),
            "changed": clip(answer.get("changed"), 3), "fixes": clip(answer.get("fixes"), 3),
            "enterprise_count": max(0, int(answer.get("enterprise_count") or 0)),
            "other_count": max(0, int(answer.get("other_count") or 0))}
