'''
PROBLEM STATEMENT: 
GPU fleet fault triage

Your on-call shift starts with a dump of GPU health events from the fleet agent as JSON Lines:

{"ts": "2026-11-22T01:02:11Z", "node": "gpu-h100-017", "gpu": 3, "event": "xid", "code": 79}
{"ts": "2026-11-22T01:05:40Z", "node": "gpu-h100-004", "gpu": 1, "event": "ecc_dbe"}
{"ts": "2026-11-22T01:06:02Z", "node": "gpu-h100-004", "gpu": 1, "event": "xid", "code": 48}
{"ts": "2026-11-21T22:10:00Z", "node": "gpu-h100-009", "gpu": 0, "event": "thermal"}
{"ts": "2026-11-22T02:15:33Z", "node": "gpu-h100-004", "gpu": 1, "event": "xid", "code": 63}
{"ts": "2026-11-22T02:20:00Z", "node": "gpu-h100-022", "gpu": 5, "event": "ok"}
{this is not json
{"ts": "2026-11-22T03:00:00Z", "node": "gpu-h100-009", "gpu": 2, "event": "thermal"}

Build gpu_triage.py:

python gpu_triage.py events.jsonl --since 2026-11-22T00:00:00Z --top 5 --drain-threshold 3

Requirements:

1. Ignore events before --since. "ok" events are not faults.
2. Top offenders: the top N nodes by total fault count, with ties broken by node name ascending.
3. Drain candidates: a node qualifies if either:
- any single GPU on it has >= --drain-threshold faults, or
- it has any xid with code 79 (GPU fell off the bus). This drains immediately, whatever the count.

4. For each candidate, include the reason(s).

5. Print a JSON report to stdout. Print the count of malformed lines to stderr. Don't crash on them.
6. Exit codes: 0 if there are no drain candidates, 2 if there are some (so a pipeline can gate on it), and 1 for usage or file errors.

On the sample with --threshold 3, gpu-h100-004 should drain (GPU 1 has 3 faults) and gpu-h100-017 should drain (Xid 79).
'''


#!/usr/bin/env python3
"""gpu_triage.py - GPU fleet fault triage."""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from pprint import pprint
from datetime import datetime, timezone

def parse_args(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--since", type=str)
    parser.add_argument("--top",type=int)
    parser.add_argument("--drain",type=int)
    return parser.parse_args(argv)
    

def main(argv=None) -> int:
    args = parse_args(argv)
    # Since its an invalid json, load the valid json events in list of dict
    events_path = "Inputs/fault_count.json"
    events = []
    malformed_json = 0
    drain_nodes = set()
    with open(events_path,"r") as file:
        for line in file:
            if line.strip():  # if no empty lines
                try:
                    events.append(json.loads(line))
                except json.JSONDecodeError:
                    malformed_json +=1
                    continue
                    # print("skipping malformed json line")

    fault_list=[]
    #1 Counting top fault nodes:
    for e in events:
        ts = e.get("ts","")
        ts_time = datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        since = datetime.strptime(args.since, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        if ts_time >= since and e["event"]!="ok":
            gpu_count = e["gpu"]
            node_name = e["node"]
            if gpu_count >= args.drain or (e["event"]=="xid" and e["code"]==79):
                drain_nodes.add(node_name)
            for i in range(gpu_count):
                fault_list.append(e["node"])
    fault_counts = Counter(fault_list)
    
    #Get top n offenders:
    top_offenders = fault_counts.most_common(args.top)
    print(f"top offenders: {top_offenders}")

    # Drain nodes:
    print(f"drain_nodes: {drain_nodes}")
    for e in events:
        if e["node"] in drain_nodes:
            events.remove(e)
    print("Printing events after draining:::")
    for e in events:
        print(e)

    return 0

if __name__ == "__main__":
    sys.exit(main())
