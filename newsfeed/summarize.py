"""Claude calls. Claude gets no tools, no MCP servers and no hooks: fetched text can steer at most the wording
of a summary, never an action. Answers are checked against what was sent (schema.py)."""
import json
import subprocess

from . import clean, config, schema

FLAGS = ["--output-format", "json", "--tools", "", "--strict-mcp-config", "--no-session-persistence",
         "--max-turns", "3", "--settings", '{"disableAllHooks": true}']


def ask(prompt_file, payload, json_schema):
    prompt = (config.PROMPTS / prompt_file).read_text() + "\n\nInput:\n" + json.dumps(payload, ensure_ascii=False)
    cmd = [config.CLAUDE, "-p", "--model", config.MODEL, "--json-schema", json.dumps(json_schema)] + FLAGS
    r = subprocess.run(cmd, input=prompt, capture_output=True, text=True, timeout=config.CLAUDE_TIMEOUT,
                       cwd=str(config.ROOT))
    if r.returncode != 0:
        raise RuntimeError("claude exited %d: %s" % (r.returncode, (r.stderr or r.stdout)[-300:]))
    out = json.loads(r.stdout)
    if out.get("is_error") or not isinstance(out.get("structured_output"), dict):
        raise RuntimeError("claude gave no structured answer: %s" % str(out.get("result"))[:300])
    return out["structured_output"], out.get("total_cost_usd", 0)


def articles(items, recent):
    """{index: verdict} for the items, in batches of config.BATCH."""
    verdicts, cost = {}, 0.0
    recent_ids = {r["id"] for r in recent}
    for start in range(0, len(items), config.BATCH):
        batch = items[start:start + config.BATCH]
        for it in batch:
            it["lang"] = clean.lang(it["title"])
        payload = {"items": [{"i": n, "source": it["source_name"], "lang": it["lang"], "title": it["title"],
                              "text": it["text"]} for n, it in enumerate(batch)],
                   "recent": [{"id": r["id"], "title": r["title"]} for r in recent]}
        answer, c = ask("articles.md", payload, schema.ARTICLES)
        cost += c
        for n, v in schema.check_articles(answer, len(batch), recent_ids).items():
            if v["same_as"] and v["same_as"].startswith("i:"):
                ref = v["same_as"][2:]
                v["same_as"] = "i:%d" % (start + int(ref)) if ref.isdigit() and int(ref) < len(batch) else None
            verdicts[start + n] = v
    return verdicts, cost


def release(items):
    """One summary for every new release of one source. Newest first, so a cut at RELEASE_CHARS drops the oldest."""
    notes = "\n\n".join("## %s\n%s" % (it["title"], it["text"]) for it in items)
    answer, cost = ask("release.md", {"notes": notes[:config.RELEASE_CHARS]}, schema.RELEASE)
    return schema.check_release(answer), cost
