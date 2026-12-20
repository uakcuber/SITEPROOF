import io
from pathlib import Path
from conftest import login, post, png_bytes, ago

def photo(): return (io.BytesIO(png_bytes()), "site.png")

def test_login_required_and_bad_password(app):
    c = app.test_client()
    assert c.get("/items").status_code == 302
    c.get("/login")
    with c.session_transaction() as s: tok = s["csrf"]
    r = c.post("/login", data={"email": "owner@siteproof.test", "password": "wrong", "csrf": tok})
    assert b"don&#39;t match" in r.data

def test_csrf_enforced(app):
    c = login(app, "contractor")
    assert c.post("/items", data={"code": "A-1", "title": "No token"}).status_code == 400

def test_full_story_end_to_end(app):
    sam, dana, omar = login(app, "contractor"), login(app, "consultant"), login(app, "owner")
    r = post(sam, "/items", code="PLB-02", title="Plumbing riser", description="")
    assert r.status_code == 302
    r = post(sam, "/changes/new", title="Reroute riser", description="Beam clash found on level 2", cost_impact="800", work_item_id="3")
    assert r.status_code == 302 and "/changes/1" in r.location
    r = post(sam, "/evidence/new", photo=photo(), change_id="1", taken_at=ago(), latitude="41.01", longitude="28.97", note="Clash between riser and beam")
    assert r.status_code == 302
    assert b"Reroute riser" in dana.get("/notifications").data                 # consultant was notified
    assert b"Your decision" in dana.get("/changes/1").data and b"Your decision" not in omar.get("/changes/1").data
    post(dana, "/changes/1/decide", decision="approve", comment="Agreed")
    assert b"Your decision" in omar.get("/changes/1").data
    post(omar, "/changes/1/decide", decision="approve", comment="")
    assert b"Approved" in sam.get("/changes/1").data
    assert b"approved" in sam.get("/history").data and b"passed" in sam.get("/history").data
    pdf = omar.get("/report.pdf"); assert pdf.status_code == 200 and pdf.data.startswith(b"%PDF")
    assert sam.get("/photos/1").status_code == 200

def test_role_boundaries_over_http(app):
    omar, dana = login(app, "owner"), login(app, "consultant")
    assert omar.get("/evidence/new").status_code == 403
    assert dana.get("/changes/new").status_code == 403
    assert post(omar, "/items", code="X-1", title="Nope").status_code == 403

def test_bad_input_shows_friendly_message_and_keeps_form(app):
    sam = login(app, "contractor")
    r = post(sam, "/evidence/new", photo=(io.BytesIO(b"hello"), "x.png"), work_item_id="1", taken_at=ago(), note="A decent note")
    assert r.status_code == 400 and b"isn&#39;t really" in r.data and b"A decent note" in r.data
    r = post(sam, "/changes/new", title="ab", description="short", cost_impact="1")
    assert r.status_code == 400

def test_unknown_pages(app):
    sam = login(app, "contractor")
    assert sam.get("/changes/99").status_code == 404 and sam.get("/photos/99").status_code == 404

def test_truncated_photo_is_not_saved(app):
    sam = login(app, "contractor")
    broken = (io.BytesIO(png_bytes()[:24]), "wall.png")
    response = post(sam, "/evidence/new", photo=broken, work_item_id="1", taken_at=ago(), note="North wall")
    assert response.status_code == 400
    assert b"damaged" in response.data
    assert sam.get("/photos/1").status_code == 404
    assert not list(Path(app.config["UPLOAD_DIR"]).glob("*"))

def test_report_still_opens_if_a_stored_photo_is_damaged(app):
    sam = login(app, "contractor")
    response = post(sam, "/evidence/new", photo=photo(), work_item_id="1", taken_at=ago(), note="North wall")
    assert response.status_code == 302
    saved, = Path(app.config["UPLOAD_DIR"]).glob("*.png")
    saved.write_bytes(saved.read_bytes()[:24])
    pdf = sam.get("/report.pdf")
    assert pdf.status_code == 200 and pdf.data.startswith(b"%PDF")

def test_xss_is_escaped(app):
    sam = login(app, "contractor")
    post(sam, "/items", code="XSS-1", title="<script>alert(1)</script>")
    assert b"<script>alert(1)</script>" not in sam.get("/items").data
