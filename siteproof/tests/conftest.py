import io, pytest
from datetime import datetime, timedelta
from PIL import Image
from siteproof import create_app
from siteproof.db import get_db, init_db
from siteproof.repositories import UserRepo
from siteproof.seed import seed, DEMO_PASSWORD

def png_bytes():
    b = io.BytesIO(); Image.new("RGB", (40, 30), "orange").save(b, "PNG"); return b.getvalue()

def ago(hours=1): return (datetime.now() - timedelta(hours=hours)).isoformat(timespec="minutes")

@pytest.fixture
def app(tmp_path):
    app = create_app({"TESTING": True, "DATABASE": str(tmp_path / "t.db"), "UPLOAD_DIR": str(tmp_path / "up")})
    with app.app_context():
        init_db(get_db()); seed(get_db())
    return app

@pytest.fixture
def db(app):
    with app.app_context():
        yield get_db()

@pytest.fixture
def users(db):
    r = UserRepo(db)
    return {k: r.by_email(f"{k}@siteproof.test") for k in ("contractor", "consultant", "owner")}

def login(app, role):
    c = app.test_client(); c.get("/login")
    with c.session_transaction() as s: tok = s["csrf"]
    c.post("/login", data={"email": f"{role}@siteproof.test", "password": DEMO_PASSWORD, "csrf": tok})
    return c

def post(c, url, **data):
    c.get("/login")
    with c.session_transaction() as s: data["csrf"] = s["csrf"]
    return c.post(url, data=data, content_type="multipart/form-data")
