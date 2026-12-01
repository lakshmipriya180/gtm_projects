#!/usr/bin/env python3
"""
linkedin-devlog helper script
Usage:
  python devlog.py add <json_entry>       # Add a new entry
  python devlog.py list [--type TYPE]     # List all entries
  python devlog.py get <id>               # Get a specific entry
  python devlog.py update <id> <field> <value>  # Update a field (e.g., status -> posted)
  python devlog.py stats                  # Summary stats
"""

import json
import sys
import os
from datetime import datetime
from pathlib import Path

DEVLOG_PATH = Path.home() / ".claude" / "linkedin-devlog.json"

def load_log():
    if DEVLOG_PATH.exists():
        with open(DEVLOG_PATH) as f:
            return json.load(f)
    return {"entries": [], "meta": {"created": datetime.now().isoformat(), "project": "family-app"}}

def save_log(data):
    DEVLOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(DEVLOG_PATH, "w") as f:
        json.dump(data, f, indent=2)
    print(f"Saved to {DEVLOG_PATH}")

def add_entry(entry_json):
    data = load_log()
    entry = json.loads(entry_json)
    entry["id"] = len(data["entries"]) + 1
    if "timestamp" not in entry:
        entry["timestamp"] = datetime.now().isoformat()
    if "status" not in entry:
        entry["status"] = "draft"
    data["entries"].append(entry)
    save_log(data)
    print(f"Entry #{entry['id']} saved.")
    return entry["id"]

def list_entries(type_filter=None):
    data = load_log()
    entries = data["entries"]
    if type_filter:
        entries = [e for e in entries if e.get("type") == type_filter]
    for e in entries:
        ts = e.get("timestamp", "")[:10]
        print(f"[{e['id']}] {ts} | {e.get('type','?').upper()} | {e.get('status','draft')} | {str(e.get('raw_capture',{}).get('what_happened',''))[:60]}...")

def get_entry(entry_id):
    data = load_log()
    for e in data["entries"]:
        if e["id"] == int(entry_id):
            print(json.dumps(e, indent=2))
            return
    print(f"Entry {entry_id} not found.")

def update_entry(entry_id, field, value):
    data = load_log()
    for e in data["entries"]:
        if e["id"] == int(entry_id):
            e[field] = value
            save_log(data)
            print(f"Entry #{entry_id} updated: {field} = {value}")
            return
    print(f"Entry {entry_id} not found.")

def stats():
    data = load_log()
    entries = data["entries"]
    total = len(entries)
    by_type = {}
    by_status = {}
    for e in entries:
        t = e.get("type", "unknown")
        s = e.get("status", "draft")
        by_type[t] = by_type.get(t, 0) + 1
        by_status[s] = by_status.get(s, 0) + 1
    print(f"\n📊 LinkedIn Dev Log Stats")
    print(f"Total entries: {total}")
    print(f"\nBy type:")
    for k, v in sorted(by_type.items(), key=lambda x: -x[1]):
        print(f"  {k}: {v}")
    print(f"\nBy status:")
    for k, v in sorted(by_status.items(), key=lambda x: -x[1]):
        print(f"  {k}: {v}")

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "add":
        add_entry(sys.argv[2])
    elif cmd == "list":
        type_filter = sys.argv[3] if len(sys.argv) > 3 and sys.argv[2] == "--type" else None
        list_entries(type_filter)
    elif cmd == "get":
        get_entry(sys.argv[2])
    elif cmd == "update":
        update_entry(sys.argv[2], sys.argv[3], sys.argv[4])
    elif cmd == "stats":
        stats()
    else:
        print(__doc__)
