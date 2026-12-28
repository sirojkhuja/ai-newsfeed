#!/bin/zsh
# Start the hourly workflow from this Mac. GitHub runs scheduled workflows only 3-5 times a day
# (measured 2026-12-28: median gap 6.5 h), so launchd calls this every hour; the schedule stays as the
# fallback for when the Mac is asleep. Skips when a run is already queued or running.
# The token is read from gh's keyring for the personal account at run time and never stored.
setopt pipefail
REPO=sirojkhuja/ai-newsfeed
GH=/opt/homebrew/bin/gh
export GH_TOKEN=$($GH auth token --user sirojkhuja 2>/dev/null)
stamp() { print -r -- "$(date -u +%FT%TZ) $*"; }
[[ -z $GH_TOKEN ]] && { stamp "no token for the personal account; run: gh auth login"; exit 1; }
busy=$($GH run list -R $REPO --workflow hourly --limit 5 --json status \
  --jq '[.[] | select(.status == "queued" or .status == "in_progress")] | length' 2>&1) || { stamp "run list failed: $busy"; exit 1; }
if (( busy > 0 )); then stamp "skipped: a run is already queued or running"; exit 0; fi
out=$($GH workflow run hourly -R $REPO 2>&1) && stamp "started" || { stamp "start failed: $out"; exit 1; }
