"""python -m newsfeed run [--dry-run] | show [digest.json] | sources"""
import json
import sys
from pathlib import Path

from . import config, run, show


def main(argv):
    cmd = argv[0] if argv else "run"
    if cmd == "run":
        d = run.run(write="--dry-run" not in argv)
        print(show.digest(d))
        return 1 if d["errors"] and not d["kept"] else 0
    if cmd == "show":
        path = Path(argv[1]) if len(argv) > 1 else config.DATA / "latest.json"
        print(show.latest(path) if path.name == "latest.json" else show.digest(json.loads(path.read_text())))
        return 0
    if cmd == "sources":
        items, failed = run.collect(json.loads(config.SOURCES.read_text())["sources"])
        counts = {}
        for it in items:
            counts[it["source"]] = counts.get(it["source"], 0) + 1
        for src, n in sorted(counts.items()):
            print("%-16s %3d items" % (src, n))
        for f in failed:
            print("%-16s FAILED %s" % (f["source"], f["error"]))
        return 1 if failed else 0
    print(__doc__)
    return 2


sys.exit(main(sys.argv[1:]))
