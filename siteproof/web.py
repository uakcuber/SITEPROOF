"""Thin HTTP layer: parse the request, call a service, show the result."""
import hmac, secrets
from functools import wraps
from flask import (Blueprint, g, session, request, redirect, url_for, render_template, flash, abort,
                   current_app, send_from_directory, Response)
from werkzeug.security import check_password_hash
from . import ledger
from .db import get_db
from .describe import describe
from .report import build_report
from .repositories import *
from .security import can, PermissionDenied, ValidationError
from .services import WorkItemService, EvidenceService, ChangeService
from .states import InvalidTransition, LABELS, state_for

bp = Blueprint("web", __name__)
Known = (ValidationError, InvalidTransition)

@bp.before_app_request
def load_user_and_check_csrf():
    g.user = UserRepo(get_db()).by_id(session["uid"]) if "uid" in session else None
    if request.method == "POST":
        good = session.get("csrf", "")
        if not good or not hmac.compare_digest(request.form.get("csrf", ""), good):
            abort(400, "Your form expired. Please go back, refresh the page and try again.")

@bp.app_context_processor
def inject():
    return dict(csrf_token=lambda: session.setdefault("csrf", secrets.token_hex(16)), can=can, LABELS=LABELS,
                project=current_app.config["PROJECT_NAME"], describe=describe,
                unread=NotificationRepo(get_db()).unread(g.user["id"]) if g.user else 0)

@bp.app_errorhandler(400)
@bp.app_errorhandler(403)
@bp.app_errorhandler(404)
@bp.app_errorhandler(413)
def friendly_error(e):
    msg = {400: getattr(e, "description", ""), 403: "Your role doesn't have access to that. If you think it should, ask the project administrator.",
           404: "We couldn't find that page.", 413: "That upload is too large (limit 8 MB per photo)."}[e.code]
    return render_template("error.html", code=e.code, message=msg), e.code

def need(perm="view"):
    def deco(f):
        @wraps(f)
        def wrapper(*a, **k):
            if not g.user: return redirect(url_for("web.login"))
            if not can(g.user["role"], perm): abort(403)
            return f(*a, **k)
        return wrapper
    return deco

def run(action, success, fail_template, **ctx):
    """Runs a service call; on a known problem, shows it kindly and keeps what the person typed."""
    try:
        result = action()
    except PermissionDenied: abort(403)
    except Known as e:
        flash(str(e), "error"); return None, render_template(fail_template, form=request.form, **ctx)
    flash(success, "ok"); return result, None

@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        u = UserRepo(get_db()).by_email(request.form.get("email", ""))
        if u and check_password_hash(u["password_hash"], request.form.get("password", "")):
            session.clear(); session["uid"] = u["id"]
            return redirect(url_for("web.dashboard"))
        flash("That email and password don't match. Please try again.", "error")
    return render_template("login.html")

@bp.post("/logout")
def logout():
    session.clear(); return redirect(url_for("web.login"))

@bp.route("/")
@need()
def dashboard():
    db = get_db(); mine = {"contractor": None, "consultant": "SUBMITTED", "owner": "CONSULTANT_APPROVED"}[g.user["role"]]
    changes = ChangeRepo(db).all()
    todo = [c for c in changes if c["status"] == mine] if mine else [c for c in changes if c["submitted_by"] == g.user["id"] and c["status"] in ("SUBMITTED", "CONSULTANT_APPROVED")]
    ok, bad = ledger.verify(db)
    return render_template("dashboard.html", todo=todo, events=EventRepo(db).all()[-8:][::-1], intact=ok, bad=bad)

@bp.route("/items", methods=["GET", "POST"])
@need()
def items():
    db = get_db()
    if request.method == "POST":
        r = run(lambda: WorkItemService(db).create(g.user, request.form.get("code"), request.form.get("title"), request.form.get("description")),
                "Work item created.", "items.html", items=WorkItemRepo(db).all())
        if r[1]: return r[1], 400
        return redirect(url_for("web.item", item_id=r[0]))
    return render_template("items.html", items=WorkItemRepo(db).all(), form={})

@bp.route("/items/<int:item_id>")
@need()
def item(item_id):
    db = get_db(); w = WorkItemRepo(db).get(item_id) or abort(404)
    return render_template("item.html", w=w, evidence=EvidenceRepo(db).for_item(item_id), changes=ChangeRepo(db).for_item(item_id))

@bp.route("/evidence/new", methods=["GET", "POST"])
@need("evidence.submit")
def evidence_new():
    db = get_db(); ctx = dict(items=WorkItemRepo(db).all(), changes=[c for c in ChangeRepo(db).all() if c["status"] in ("SUBMITTED", "CONSULTANT_APPROVED")])
    if request.method == "POST":
        f = request.files.get("photo"); f_ = request.form
        r = run(lambda: EvidenceService(db, current_app.config["UPLOAD_DIR"]).submit(
                    g.user, f.filename if f else "", f.read() if f else b"", f_.get("taken_at"), f_.get("latitude"), f_.get("longitude"),
                    f_.get("note"), f_.get("work_item_id"), f_.get("change_id")), "Evidence saved and added to the history.", "evidence_new.html", **ctx)
        if r[1]: return r[1], 400
        return redirect(url_for("web.item", item_id=f_["work_item_id"]) if f_.get("work_item_id") else url_for("web.change", change_id=f_["change_id"]))
    return render_template("evidence_new.html", form=request.args, **ctx)

@bp.route("/photos/<int:eid>")
@need()
def photo(eid):
    e = EvidenceRepo(get_db()).get(eid) or abort(404)
    return send_from_directory(current_app.config["UPLOAD_DIR"], e["filename"])

@bp.route("/changes")
@need()
def changes():
    return render_template("changes.html", changes=ChangeRepo(get_db()).all())

@bp.route("/changes/new", methods=["GET", "POST"])
@need("change.submit")
def change_new():
    db = get_db(); items_ = WorkItemRepo(db).all(); f = request.form
    if request.method == "POST":
        r = run(lambda: ChangeService(db).submit(g.user, f.get("title"), f.get("description"), f.get("cost_impact"), f.get("work_item_id")),
                "Change order submitted. The consultant has been notified.", "change_new.html", items=items_)
        if r[1]: return r[1], 400
        return redirect(url_for("web.change", change_id=r[0]))
    return render_template("change_new.html", items=items_, form=request.args)

@bp.route("/changes/<int:change_id>")
@need()
def change(change_id):
    db = get_db(); c = ChangeRepo(db).get(change_id) or abort(404)
    role = state_for(c["status"]).reviewer_role
    return render_template("change.html", c=c, evidence=EvidenceRepo(db).for_change(change_id), decisions=DecisionRepo(db).for_change(change_id),
                           can_decide=role == g.user["role"], waiting_on=role)

@bp.post("/changes/<int:change_id>/decide")
@need()
def decide(change_id):
    db = get_db(); approve = request.form.get("decision") == "approve"
    try: ChangeService(db).decide(g.user, change_id, approve, request.form.get("comment"))
    except PermissionDenied: abort(403)
    except Known as e: flash(str(e), "error")
    else: flash("Your decision has been recorded.", "ok")
    return redirect(url_for("web.change", change_id=change_id))

@bp.route("/history")
@need()
def history():
    ok, bad = ledger.verify(get_db())
    return render_template("history.html", events=EventRepo(get_db()).all()[::-1], intact=ok, bad=bad)

@bp.route("/notifications")
@need()
def notifications():
    repo = NotificationRepo(get_db()); rows = repo.for_user(g.user["id"])
    repo.mark_all_read(g.user["id"]); get_db().commit()
    return render_template("notifications.html", rows=rows)

@bp.route("/report.pdf")
@need()
def report():
    pdf = build_report(get_db(), current_app.config["UPLOAD_DIR"], g.user, current_app.config["PROJECT_NAME"])
    return Response(pdf, mimetype="application/pdf", headers={"Content-Disposition": "inline; filename=siteproof-report.pdf"})
