from werkzeug.security import generate_password_hash
from .repositories import UserRepo
from .services import WorkItemService

DEMO_PASSWORD = "SiteProof#2026"   # demo only. Change before any real use.
DEMO_USERS = [("Sam Okafor", "contractor@siteproof.test", "contractor"),
              ("Dana Reyes", "consultant@siteproof.test", "consultant"),
              ("Omar Haddad", "owner@siteproof.test", "owner")]

def seed(db):
    if db.execute("SELECT COUNT(*) AS n FROM users").fetchone()["n"]: return
    repo = UserRepo(db)
    for name, email, role in DEMO_USERS:
        repo.create(name, email, generate_password_hash(DEMO_PASSWORD), role)
    db.commit()
    sam = repo.by_email("contractor@siteproof.test")
    svc = WorkItemService(db)
    svc.create(sam, "FND-01", "Foundation slab pour", "Ground floor slab, grid A-D.")
    svc.create(sam, "EL-03", "Level 2 electrical rough-in", "Conduit and back boxes before drywall.")
