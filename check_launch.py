"""Look for a successful launch of the pinned notebook in Jupyter's public CC0 file."""
import json
import sys
from pathlib import Path
from urllib.request import urlopen

DAY = "2027-01-01"
URL = f"https://archive.analytics.mybinder.org/events-{DAY}.jsonl"
SPEC = "hussain2324252-ui/grid-evidence-lab-hourly-audit/16458e3e5eb129876f20451218988fc5567675e7"


def check(lines):
    last = ""
    hits = []
    count = 0
    for line in lines:
        if not line.strip():
            continue
        event = json.loads(line)
        count += 1
        last = max(last, str(event.get("timestamp", "")))
        if (event.get("provider", "").lower() == "github"
                and event.get("spec", "").strip("/").lower() == SPEC
                and event.get("status") == "success"):
            record = {k: event.get(k) for k in ("timestamp", "provider", "spec", "status", "origin")}
            hits.append(record)
    if not count:
        raise ValueError("No events to inspect")
    print("Source", URL)
    print("Requested public revision", SPEC)
    print("Rows inspected", count)
    print("Last timestamp in file", last)
    print("Exact success matches", len(hits))
    for row in hits:
        print(json.dumps(row, sort_keys=True))
    print("A launch record does not identify a user, validate numerical output or establish adoption.")
    if not hits:
        print("No matching entry in this snapshot. The day file may still be incomplete.")
    return hits


if __name__ == "__main__":
    with (Path(sys.argv[1]).open("rb") if len(sys.argv) > 1 else urlopen(URL, timeout=30)) as src:
        check(src)
