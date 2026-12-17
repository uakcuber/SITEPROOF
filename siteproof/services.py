"""Business rules. Routes call these; these call repositories. Each public method is one
all-or-nothing unit of work: the record, its history entry and its notifications commit together."""
import hashlib, re, uuid
from datetime import datetime, timedelta
from pathlib import Path
from . import ledger
from .db import begin
from .events import bus
from .photos import readable_photo
from .repositories import *
from .security import can, PermissionDenied, ValidationError
from .states import state_for, InvalidTransition

def _require(user, perm):
    if not can(user["role"], perm):
        raise PermissionDenied("Your role isn't allowed to do that.")

def _text(v, label, lo, hi):
    v = (v or "").strip()
    if not lo <= len(v) <= hi:
        raise ValidationError(f"{label} needs between {lo} and {hi} characters.")
    return v

def _unit(db, fn):
    try:
        begin(db); out = fn(); db.commit(); return out
    except Exception:
        db.rollback(); raise

class WorkItemService:
    def __init__(self, db): self.db, self.items = db, WorkItemRepo(db)
    def create(self, user, code, title, desc=""):
        _require(user, "workitem.create")
        code = _text(code, "Code", 2, 20).upper(); title = _text(title, "Title", 3, 120); desc = (desc or "").strip()[:1000]
        def go():
            try: i = self.items.create(code, title, desc, user["id"])
            except Exception as e:
                if "UNIQUE" in str(e): raise ValidationError(f"There's already a work item with code {code}.")
                raise
            ledger.append(self.db, user["id"], "work_item.created", "work_item", i, {"code": code, "title": title})
            return i
        return _unit(self.db, go)

class EvidenceService:
    EXT = {"jpg": b"\xff\xd8\xff", "jpeg": b"\xff\xd8\xff", "png": b"\x89PNG\r\n\x1a\n"}
    MAX_BYTES = 8 * 1024 * 1024
    def __init__(self, db, upload_dir):
        self.db, self.dir = db, Path(upload_dir)
        self.repo, self.items, self.changes = EvidenceRepo(db), WorkItemRepo(db), ChangeRepo(db)

    def submit(self, user, filename, data, taken_at, lat, lng, note, work_item_id=None, change_id=None):
        _require(user, "evidence.submit")
        ext = (filename or "").rsplit(".", 1)[-1].lower()
        if ext not in self.EXT: raise ValidationError("Please upload a JPG or PNG photo.")
        if not data: raise ValidationError("The photo file looks empty.")
        if len(data) > self.MAX_BYTES: raise ValidationError("That photo is larger than 8 MB.")
        if not data.startswith(self.EXT[ext]): raise ValidationError("That file isn't really a " + ext.upper() + " image.")
        if not readable_photo(data):
            raise ValidationError("The photo is damaged or unreadable. Please choose another image.")
        note = _text(note, "The note", 5, 1000)
        try: when = datetime.fromisoformat(taken_at)
        except (TypeError, ValueError): raise ValidationError("Please say when the photo was taken.")
        if when > datetime.now() + timedelta(minutes=5): raise ValidationError("The photo can't have been taken in the future.")
        lat, lng = self._coord(lat, -90, 90, "Latitude"), self._coord(lng, -180, 180, "Longitude")
        if (lat is None) != (lng is None): raise ValidationError("Give both latitude and longitude, or leave both empty.")
        wid, cid = (int(work_item_id) if work_item_id else None), (int(change_id) if change_id else None)
        if not wid and not cid: raise ValidationError("Link the photo to a work item or a change order.")
        digest = hashlib.sha256(data).hexdigest()
        stored = f"{uuid.uuid4().hex}.{'jpg' if ext == 'jpeg' else ext}"
        def go():
            item = self.items.get(wid) if wid else None
            change = self.changes.get(cid) if cid else None
            if wid and not item: raise ValidationError("That work item doesn't exist.")
            if cid and not change: raise ValidationError("That change order doesn't exist.")
            if change and not state_for(change["status"]).reviewer_role:
                raise ValidationError("That change order is already decided and locked.")
            self.dir.mkdir(parents=True, exist_ok=True); (self.dir / stored).write_bytes(data)
            i = self.repo.create(work_item_id=wid, change_id=cid, filename=stored, sha256=digest, taken_at=when.isoformat(timespec="minutes"),
                                 latitude=lat, longitude=lng, note=note, submitted_by=user["id"])
            ledger.append(self.db, user["id"], "evidence.submitted", "evidence", i,
                          {"sha256": digest, "work_item_id": wid, "change_id": cid, "taken_at": when.isoformat(timespec="minutes")})
            bus.publish("evidence.submitted", self.db, actor=user, item=item, change=change)
            return i
        return _unit(self.db, go)

    @staticmethod
    def _coord(v, lo, hi, label):
        if v in (None, ""): return None
        try: f = float(v)
        except ValueError: raise ValidationError(f"{label} must be a number.")
        if not lo <= f <= hi: raise ValidationError(f"{label} must be between {lo} and {hi}.")
        return f

class ChangeService:
    def __init__(self, db):
        self.db, self.repo, self.decisions, self.items = db, ChangeRepo(db), DecisionRepo(db), WorkItemRepo(db)

    def submit(self, user, title, description, cost, work_item_id=None):
        _require(user, "change.submit")
        title = _text(title, "Title", 3, 120); description = _text(description, "Description", 10, 2000)
        try: cost = float(cost or 0)
        except ValueError: raise ValidationError("Cost impact must be a number.")
        if not 0 <= cost <= 1e9: raise ValidationError("Cost impact must be between 0 and 1,000,000,000.")
        wid = int(work_item_id) if work_item_id else None
        if wid and not self.items.get(wid): raise ValidationError("That work item doesn't exist.")
        def go():
            i = self.repo.create(wid, title, description, cost, user["id"])
            ledger.append(self.db, user["id"], "change.submitted", "change", i, {"title": title, "cost_impact": cost, "work_item_id": wid})
            bus.publish("change.submitted", self.db, change=self.repo.get(i), actor=user)
            return i
        return _unit(self.db, go)

    def decide(self, user, change_id, approve, comment=""):
        ch = self.repo.get(change_id)
        if not ch: raise ValidationError("That change order doesn't exist.")
        state = state_for(ch["status"])
        if state.reviewer_role: _require(user, f"change.review_{state.reviewer_role}")
        else: raise InvalidTransition("This change order has already been decided.")
        comment = (comment or "").strip()
        if not approve and len(comment) < 5: raise ValidationError("Please explain the rejection (at least 5 characters).")
        new = state.decide(user["role"], approve)
        def go():
            self.repo.set_status(change_id, new)
            self.decisions.add(change_id, user["id"], user["role"], "approved" if approve else "rejected", comment[:1000])
            ledger.append(self.db, user["id"], "change.decision", "change", change_id,
                          {"role": user["role"], "decision": "approved" if approve else "rejected", "new_status": new, "comment": comment[:1000]})
            fresh = self.repo.get(change_id)
            if new == "CONSULTANT_APPROVED": bus.publish("change.stage_one", self.db, change=fresh, actor=user)
            else: bus.publish("change.final", self.db, change=fresh, actor=user, approved=approve)
        _unit(self.db, go)
        return new
