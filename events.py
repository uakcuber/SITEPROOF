"""OBSERVER pattern: services announce what happened; notifications listen.
The services never need to know who is interested."""
from collections import defaultdict
from .ledger import utcnow
from .states import state_for

class EventBus:
    def __init__(self): self._subs = defaultdict(list)
    def subscribe(self, topic, fn): self._subs[topic].append(fn)
    def publish(self, topic, db, **data):
        for fn in self._subs[topic]: fn(db, **data)

bus = EventBus()

def _notify(db, user_ids, message, link):
    for uid in set(user_ids):
        db.execute("INSERT INTO notifications(user_id,message,link,created_at) VALUES(?,?,?,?)", (uid, message, link, utcnow()))

def _ids(db, role): return [r["id"] for r in db.execute("SELECT id FROM users WHERE role=?", (role,))]

def on_evidence(db, actor, item, change):
    if change:
        reviewer = state_for(change["status"]).reviewer_role
        recipients = _ids(db, reviewer) + [change["submitted_by"]]
        link = f"/changes/{change['id']}"
        title = change["title"]
    else:
        recipients = [item["created_by"]] if actor["role"] == "consultant" else _ids(db, "consultant")
        link = f"/items/{item['id']}"
        title = item["title"]
    _notify(db, set(recipients) - {actor["id"]}, f"{actor['name']} added a photo to {title}", link)

def on_submitted(db, change, actor):
    _notify(db, _ids(db, "consultant"), f"{actor['name']} submitted a change for your review: {change['title']}", f"/changes/{change['id']}")
def on_stage_one(db, change, actor):
    _notify(db, _ids(db, "owner") + [change["submitted_by"]], f"{actor['name']} (consultant) approved '{change['title']}'. It now needs the owner's decision.", f"/changes/{change['id']}")
def on_final(db, change, actor, approved):
    word = "approved" if approved else "rejected"
    _notify(db, [change["submitted_by"]] + _ids(db, "consultant"), f"'{change['title']}' was {word} by {actor['name']} ({actor['role']}).", f"/changes/{change['id']}")

bus.subscribe("evidence.submitted", on_evidence)
bus.subscribe("change.submitted", on_submitted)
bus.subscribe("change.stage_one", on_stage_one)
bus.subscribe("change.final", on_final)
