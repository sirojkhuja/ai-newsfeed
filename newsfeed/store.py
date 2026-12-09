"""Files on the data branch. One small file per hour; nothing grows without bound.

  state/seen.json             {item id: first-seen unix time}, pruned after SEEN_DAYS
  digests/YYYY/MM/DD/HH.json  what one run kept and dropped (and why), pruned after KEEP_DAYS
  latest.json                 kept items of the last LATEST_HOURS, newest first: what the phone and Helm read
"""
import json
import shutil
import time
from datetime import datetime, timedelta, timezone

from . import config


def _read(path, default):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return default


def _write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=1, sort_keys=True) + "\n")
    tmp.replace(path)


def load_seen():
    return _read(config.DATA / "state" / "seen.json", None)


def save_seen(seen):
    cutoff = time.time() - config.SEEN_DAYS * 86400
    _write(config.DATA / "state" / "seen.json", {k: v for k, v in seen.items() if v >= cutoff})


def load_latest():
    return _read(config.DATA / "latest.json", {"items": []})


def save_latest(latest_items, now):
    cutoff = (now - timedelta(hours=config.LATEST_HOURS)).strftime("%Y-%m-%dT%H:%M:%SZ")
    items = sorted((i for i in latest_items if i["added"] >= cutoff), key=lambda i: i["added"], reverse=True)
    _write(config.DATA / "latest.json", {"updated": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "version": 1,
                                         "items": items[:config.LATEST_MAX]})


def digest_path(now):
    return config.DATA / "digests" / now.strftime("%Y/%m/%d/%H.json")


def save_digest(now, digest):
    _write(digest_path(now), digest)


def prune_digests(now):
    """Delete day folders older than KEEP_DAYS (and month/year folders left empty)."""
    root = config.DATA / "digests"
    limit = (now - timedelta(days=config.KEEP_DAYS)).strftime("%Y/%m/%d")
    for day in sorted(root.glob("*/*/*")):
        if day.is_dir() and "/".join(day.parts[-3:]) < limit:
            shutil.rmtree(day)
    for d in sorted(root.glob("*/*"), reverse=True) + sorted(root.glob("*"), reverse=True):
        if d.is_dir() and not any(d.iterdir()):
            d.rmdir()


def utcnow():
    return datetime.now(timezone.utc).replace(microsecond=0)
