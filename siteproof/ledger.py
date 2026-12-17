"""Hash-chained event history. Each entry's hash covers the previous entry's hash,
so quietly editing or removing an old entry breaks every entry after it."""
import hashlib, json
from datetime import datetime, timezone

GENESIS = "0" * 64

def utcnow():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def _digest(prev, seq, actor, etype, entity, eid, payload, ts):
    body = json.dumps([prev, seq, actor, etype, entity, eid, payload, ts], separators=(",", ":"))
    return hashlib.sha256(body.encode()).hexdigest()

def append(db, actor_id, etype, entity, entity_id, payload):
    """Adds an entry inside the caller's transaction (the caller commits)."""
    last = db.execute("SELECT seq, hash FROM events ORDER BY seq DESC LIMIT 1").fetchone()
    seq, prev = (last["seq"] + 1, last["hash"]) if last else (1, GENESIS)
    payload_s, ts = json.dumps(payload, sort_keys=True), utcnow()
    h = _digest(prev, seq, actor_id, etype, entity, entity_id, payload_s, ts)
    db.execute("INSERT INTO events(seq,actor_id,type,entity,entity_id,payload,created_at,prev_hash,hash)"
               " VALUES(?,?,?,?,?,?,?,?,?)", (seq, actor_id, etype, entity, entity_id, payload_s, ts, prev, h))
    return h

def verify(db):
    """Returns (True, None) if the chain is intact, else (False, first_bad_seq)."""
    prev = GENESIS
    for e in db.execute("SELECT * FROM events ORDER BY seq"):
        expected = _digest(prev, e["seq"], e["actor_id"], e["type"], e["entity"], e["entity_id"], e["payload"], e["created_at"])
        if e["prev_hash"] != prev or e["hash"] != expected:
            return False, e["seq"]
        prev = e["hash"]
    return True, None
