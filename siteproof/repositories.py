"""REPOSITORY pattern: all SQL lives here, so the rest of the app talks in domain terms."""
from .ledger import utcnow

class Repo:
    def __init__(self, db): self.db = db
    def one(self, sql, *a): return self.db.execute(sql, a).fetchone()
    def many(self, sql, *a): return self.db.execute(sql, a).fetchall()

class UserRepo(Repo):
    def by_email(self, e): return self.one("SELECT * FROM users WHERE email=?", e.strip().lower())
    def by_id(self, i): return self.one("SELECT * FROM users WHERE id=?", i)
    def create(self, name, email, pw_hash, role):
        return self.db.execute("INSERT INTO users(name,email,password_hash,role) VALUES(?,?,?,?)", (name, email.lower(), pw_hash, role)).lastrowid

class WorkItemRepo(Repo):
    def create(self, code, title, desc, uid):
        return self.db.execute("INSERT INTO work_items(code,title,description,created_by,created_at) VALUES(?,?,?,?,?)", (code, title, desc, uid, utcnow())).lastrowid
    def get(self, i): return self.one("SELECT * FROM work_items WHERE id=?", i)
    def all(self): return self.many("SELECT w.*, (SELECT COUNT(*) FROM evidence e WHERE e.work_item_id=w.id) AS n_evidence FROM work_items w ORDER BY code")

class EvidenceRepo(Repo):
    def create(self, **f):
        return self.db.execute("INSERT INTO evidence(work_item_id,change_id,filename,sha256,taken_at,latitude,longitude,note,submitted_by,created_at)"
            " VALUES(:work_item_id,:change_id,:filename,:sha256,:taken_at,:latitude,:longitude,:note,:submitted_by,:created_at)", {**f, "created_at": utcnow()}).lastrowid
    def get(self, i): return self.one("SELECT * FROM evidence WHERE id=?", i)
    _J = "SELECT e.*, u.name AS who FROM evidence e JOIN users u ON u.id=e.submitted_by "
    def for_item(self, i): return self.many(self._J + "WHERE e.work_item_id=? ORDER BY e.taken_at", i)
    def for_change(self, i): return self.many(self._J + "WHERE e.change_id=? ORDER BY e.taken_at", i)

class ChangeRepo(Repo):
    _J = "SELECT c.*, u.name AS who, w.code AS item_code FROM change_orders c JOIN users u ON u.id=c.submitted_by LEFT JOIN work_items w ON w.id=c.work_item_id "
    def create(self, work_item_id, title, desc, cost, uid):
        return self.db.execute("INSERT INTO change_orders(work_item_id,title,description,cost_impact,status,submitted_by,created_at) VALUES(?,?,?,?,'SUBMITTED',?,?)", (work_item_id, title, desc, cost, uid, utcnow())).lastrowid
    def get(self, i): return self.one(self._J + "WHERE c.id=?", i)
    def all(self): return self.many(self._J + "ORDER BY c.id DESC")
    def for_item(self, i): return self.many(self._J + "WHERE c.work_item_id=? ORDER BY c.id", i)
    def set_status(self, i, s): self.db.execute("UPDATE change_orders SET status=? WHERE id=?", (s, i))

class DecisionRepo(Repo):
    def add(self, change_id, uid, role, decision, comment):
        return self.db.execute("INSERT INTO decisions(change_id,decided_by,role,decision,comment,created_at) VALUES(?,?,?,?,?,?)", (change_id, uid, role, decision, comment, utcnow())).lastrowid
    def for_change(self, i): return self.many("SELECT d.*, u.name AS who FROM decisions d JOIN users u ON u.id=d.decided_by WHERE change_id=? ORDER BY d.id", i)

class NotificationRepo(Repo):
    def for_user(self, uid): return self.many("SELECT * FROM notifications WHERE user_id=? ORDER BY id DESC LIMIT 50", uid)
    def unread(self, uid): return self.one("SELECT COUNT(*) AS n FROM notifications WHERE user_id=? AND is_read=0", uid)["n"]
    def mark_all_read(self, uid): self.db.execute("UPDATE notifications SET is_read=1 WHERE user_id=?", (uid,))

class EventRepo(Repo):
    def all(self): return self.many("SELECT e.*, u.name AS who, u.role AS role FROM events e JOIN users u ON u.id=e.actor_id ORDER BY e.seq")
