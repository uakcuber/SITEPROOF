import sqlite3, pytest
from conftest import png_bytes, ago
from siteproof import ledger
from siteproof.services import WorkItemService, EvidenceService, ChangeService
from siteproof.security import PermissionDenied, ValidationError
from siteproof.states import state_for, InvalidTransition

# ---------- State pattern ----------
def test_state_happy_path():
    assert state_for("SUBMITTED").decide("consultant", True) == "CONSULTANT_APPROVED"
    assert state_for("CONSULTANT_APPROVED").decide("owner", True) == "APPROVED"
def test_state_rejection_at_any_stage():
    assert state_for("SUBMITTED").decide("consultant", False) == "REJECTED"
    assert state_for("CONSULTANT_APPROVED").decide("owner", False) == "REJECTED"
def test_state_wrong_role_and_final_states():
    with pytest.raises(InvalidTransition): state_for("SUBMITTED").decide("owner", True)
    with pytest.raises(InvalidTransition): state_for("APPROVED").decide("owner", True)
    with pytest.raises(InvalidTransition): state_for("REJECTED").decide("consultant", True)

# ---------- helpers ----------
@pytest.fixture
def item(db, users): return WorkItemService(db).create(users["contractor"], "T-01", "Test item")
@pytest.fixture
def ev(db, tmp_path): return EvidenceService(db, tmp_path / "u")
def good(ev, users, item, **o):
    a = dict(filename="a.png", data=png_bytes(), taken_at=ago(), lat="41.0", lng="29.0", note="Rebar at B3", work_item_id=item)
    a.update(o); return ev.submit(users["contractor"], a.pop("filename"), a.pop("data"), a.pop("taken_at"), a.pop("lat"), a.pop("lng"), a.pop("note"), **a)

# ---------- Evidence: normal + error ----------
def test_evidence_saved_with_fingerprint_and_history(db, users, item, ev):
    i = good(ev, users, item)
    row = db.execute("SELECT * FROM evidence WHERE id=?", (i,)).fetchone()
    assert len(row["sha256"]) == 64 and row["submitted_by"] == users["contractor"]["id"]
    assert db.execute("SELECT type FROM events ORDER BY seq DESC").fetchone()["type"] == "evidence.submitted"

def photo_recipients(db, link):
    rows = db.execute("SELECT user_id FROM notifications WHERE link=? AND message LIKE '%photo%' ORDER BY id", (link,))
    return [row["user_id"] for row in rows]

def test_work_item_photo_notifies_consultant(db, users, item, ev):
    good(ev, users, item)
    assert photo_recipients(db, f"/items/{item}") == [users["consultant"]["id"]]

def test_inspection_photo_notifies_contractor(db, users, item, ev):
    ev.submit(users["consultant"], "wall.png", png_bytes(), ago(), "", "", "Wall inspected", work_item_id=item)
    assert photo_recipients(db, f"/items/{item}") == [users["contractor"]["id"]]

def test_change_photo_follows_current_reviewer(db, users, change, ev):
    link = f"/changes/{change}"
    good(ev, users, None, change_id=change)
    assert photo_recipients(db, link) == [users["consultant"]["id"]]
    ChangeService(db).decide(users["consultant"], change, True)
    good(ev, users, None, change_id=change)
    assert photo_recipients(db, link) == [users["consultant"]["id"], users["owner"]["id"]]

@pytest.mark.parametrize("kw,msg", [
    (dict(filename="a.gif"), "JPG or PNG"), (dict(data=b""), "empty"), (dict(data=b"not an image"), "isn't really"),
    (dict(note="hi"), "note"), (dict(taken_at="soon"), "when"), (dict(lat="95"), "Latitude"), (dict(lat="abc"), "number"),
    (dict(lat="", lng="29"), "both"), (dict(work_item_id=None), "Link"), (dict(work_item_id=9999), "exist"),
    (dict(data=b"\x89PNG\r\n\x1a\n" + b"0" * (8 * 1024 * 1024)), "8 MB")])
def test_evidence_validation(db, users, item, ev, kw, msg):
    with pytest.raises(ValidationError, match=msg): good(ev, users, item, **kw)
    assert db.execute("SELECT COUNT(*) c FROM evidence").fetchone()["c"] == 0      # nothing half-saved
def test_future_photo_rejected(db, users, item, ev):
    from datetime import datetime, timedelta
    with pytest.raises(ValidationError, match="future"): good(ev, users, item, taken_at=(datetime.now() + timedelta(days=2)).isoformat(timespec="minutes"))
def test_owner_cannot_submit_evidence(users, item, ev):
    with pytest.raises(PermissionDenied):
        ev.submit(users["owner"], "a.png", png_bytes(), ago(), "", "", "Looks fine", work_item_id=item)

# ---------- Roles ----------
def test_only_contractor_creates_items_and_changes(db, users):
    with pytest.raises(PermissionDenied): WorkItemService(db).create(users["consultant"], "X-1", "Nope")
    with pytest.raises(PermissionDenied): ChangeService(db).submit(users["owner"], "Title", "A long enough description", 0)
def test_duplicate_item_code(db, users, item):
    with pytest.raises(ValidationError, match="already"): WorkItemService(db).create(users["contractor"], "t-01", "Again")

# ---------- Change workflow ----------
@pytest.fixture
def change(db, users, item): return ChangeService(db).submit(users["contractor"], "Move wall", "Owner asked to shift wall 30cm", "1500", item)
def test_full_approval_flow_notifies_people(db, users, change):
    s = ChangeService(db)
    assert s.decide(users["consultant"], change, True, "ok") == "CONSULTANT_APPROVED"
    assert s.decide(users["owner"], change, True) == "APPROVED"
    q = lambda uid: db.execute("SELECT COUNT(*) c FROM notifications WHERE user_id=?", (uid,)).fetchone()["c"]
    assert q(users["consultant"]["id"]) >= 2 and q(users["owner"]["id"]) == 1 and q(users["contractor"]["id"]) == 2
def test_owner_cannot_skip_consultant(db, users, change):
    with pytest.raises(PermissionDenied): ChangeService(db).decide(users["contractor"], change, True)
    with pytest.raises(PermissionDenied): ChangeService(db).decide(users["owner"], change, True)
def test_rejection_needs_reason(db, users, change):
    with pytest.raises(ValidationError, match="explain"): ChangeService(db).decide(users["consultant"], change, False, "")
    assert ChangeService(db).decide(users["consultant"], change, False, "Not in scope") == "REJECTED"
def test_decided_change_is_locked(db, users, change, item, ev):
    s = ChangeService(db); s.decide(users["consultant"], change, False, "Not in scope")
    with pytest.raises(InvalidTransition): s.decide(users["consultant"], change, True)
    with pytest.raises(ValidationError, match="locked"): good(ev, users, None, change_id=change)
    with pytest.raises(sqlite3.IntegrityError, match="locked"): db.execute("UPDATE change_orders SET title='x' WHERE id=?", (change,))
def test_change_validation(db, users):
    with pytest.raises(ValidationError): ChangeService(db).submit(users["contractor"], "T", "long enough description", 0)
    with pytest.raises(ValidationError, match="number"): ChangeService(db).submit(users["contractor"], "Title", "long enough description", "lots")

# ---------- Tamper protection ----------
def test_evidence_and_decisions_cannot_be_edited_or_deleted(db, users, item, ev):
    i = good(ev, users, item)
    with pytest.raises(sqlite3.IntegrityError): db.execute("UPDATE evidence SET note='changed' WHERE id=?", (i,))
    with pytest.raises(sqlite3.IntegrityError): db.execute("DELETE FROM evidence WHERE id=?", (i,))
    with pytest.raises(sqlite3.IntegrityError): db.execute("DELETE FROM events")
def test_chain_detects_tampering(db, users, item, ev):
    good(ev, users, item)
    assert ledger.verify(db) == (True, None)
    db.execute("DROP TRIGGER events_no_update")          # an attacker with raw DB access
    db.execute("UPDATE events SET payload='{}' WHERE seq=2"); db.commit()
    assert ledger.verify(db) == (False, 2)
