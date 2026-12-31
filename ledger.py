"""Record webhook fixtures and approve them locally without external side effects."""
import argparse
import hashlib
import json
import sqlite3
from contextlib import closing
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--db", type=Path, default=Path("events.db"))
commands = parser.add_subparsers(dest="command", required=True)
receive = commands.add_parser("receive")
receive.add_argument("event_id")
receive.add_argument("payload", type=Path)
approve = commands.add_parser("approve")
approve.add_argument("event_id")
commands.add_parser("list")
args = parser.parse_args()

try:
    with closing(sqlite3.connect(args.db)) as db, db:
        db.execute("""CREATE TABLE IF NOT EXISTS events (
            event_id TEXT PRIMARY KEY, digest TEXT NOT NULL,
            payload TEXT NOT NULL, approved INTEGER NOT NULL DEFAULT 0
        )""")
        if args.command == "receive":
            data = json.loads(args.payload.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                raise ValueError("Expected a JSON object")
            canonical = json.dumps(data, sort_keys=True, allow_nan=False)
            digest = hashlib.sha256(canonical.encode()).hexdigest()
            result = db.execute(
                "INSERT INTO events(event_id,digest,payload) VALUES (?,?,?) "
                "ON CONFLICT(event_id) DO NOTHING", (args.event_id, digest, canonical)
            )
            recorded = db.execute(
                "SELECT digest FROM events WHERE event_id = ?", (args.event_id,)
            ).fetchone()[0]
            if recorded != digest:
                raise ValueError("Event ID already has different content")
            status = "received" if result.rowcount else "duplicate"
            print(json.dumps({"id": args.event_id, "status": status}))
        elif args.command == "approve":
            result = db.execute("UPDATE events SET approved=1 WHERE event_id=?", (args.event_id,))
            if not result.rowcount:
                raise ValueError("Unknown event ID")
            print(json.dumps({"id": args.event_id, "status": "approved"}))
        else:
            rows = db.execute("SELECT event_id, approved FROM events ORDER BY event_id")
            print(json.dumps([{"id": event, "approved": bool(flag)} for event, flag in rows]))
except (OSError, ValueError, sqlite3.Error) as error:
    parser.error(str(error))
