"""Builds the review PDF: work items, evidence, decisions and the full chronology."""
import hashlib
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape as esc
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, KeepTogether
from . import ledger
from .describe import describe
from .photos import readable_photo
from .repositories import *
from .states import LABELS

SS = getSampleStyleSheet()
SMALL = ParagraphStyle("small", parent=SS["Normal"], fontSize=8, leading=10)
P = lambda t, s="Normal": Paragraph(t, SS[s] if isinstance(s, str) else s)

def _evidence_row(e, upload_dir):
    path = Path(upload_dir) / e["filename"]
    try:
        data = path.read_bytes()
    except FileNotFoundError:
        ok, pic = False, P("(photo file missing)", SMALL)
    else:
        ok = hashlib.sha256(data).hexdigest() == e["sha256"]
        if not ok:
            pic = P("(photo omitted: fingerprint mismatch)", SMALL)
        elif not readable_photo(data):
            pic = P("(photo unreadable)", SMALL)
        else:
            pic = Image(BytesIO(data), width=5.5 * cm, height=4.2 * cm, kind="proportional")
    gps = f"{e['latitude']:.5f}, {e['longitude']:.5f}" if e["latitude"] is not None else "not recorded"
    cap = (f"<b>Evidence #{e['id']}</b> by {esc(e['who'])}<br/>Taken: {e['taken_at'].replace('T', ' ')} | Uploaded: {e['created_at']}<br/>"
           f"Location: {gps}<br/>Fingerprint: {e['sha256'][:16]}... "
           f"{'(file matches)' if ok else '<font color=red>(FILE DOES NOT MATCH RECORD)</font>'}<br/><br/>{esc(e['note'])}")
    t = Table([[pic, Paragraph(cap, SMALL)]], colWidths=[6 * cm, 10.5 * cm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("BOX", (0, 0), (-1, -1), 0.4, colors.lightgrey)]))
    return t

def build_report(db, upload_dir, generated_by, project):
    ev, ch, dec, items = EvidenceRepo(db), ChangeRepo(db), DecisionRepo(db), WorkItemRepo(db)
    ok, bad = ledger.verify(db)
    s = [P(f"SiteProof Review Report", "Title"), P(esc(project), "Heading2"),
         P(f"Generated {ledger.utcnow()} UTC by {esc(generated_by['name'])} ({generated_by['role']})"),
         P("History integrity check: " + ("<font color=green><b>PASSED</b></font> - no entry has been altered or removed."
           if ok else f"<font color=red><b>FAILED at entry #{bad}</b></font> - the record may have been tampered with."))]

    def change_block(c):
        out = [P(f"<b>Change order #{c['id']}: {esc(c['title'])}</b> - {LABELS[c['status']]}", "Heading4"),
               P(f"Submitted by {esc(c['who'])} on {c['created_at']}. Cost impact: {c['cost_impact']:,.2f}. {esc(c['description'])}", SMALL)]
        out += [_evidence_row(e, upload_dir) for e in ev.for_change(c["id"])]
        for d in dec.for_change(c["id"]):
            out.append(P(f"Decision: <b>{d['decision'].upper()}</b> by {esc(d['who'])} ({d['role']}) on {d['created_at']}. {esc(d['comment'])}", SMALL))
        return out + [Spacer(1, 8)]

    s.append(P("1. Work items and their evidence", "Heading2"))
    for w in items.all():
        s.append(P(f"{w['code']} - {esc(w['title'])}", "Heading3"))
        rows = ev.for_item(w["id"])
        s += [_evidence_row(e, upload_dir) for e in rows] or [P("No evidence recorded yet.", SMALL)]
        for c in ch.for_item(w["id"]): s += change_block(c)
    loose = [c for c in ch.all() if c["work_item_id"] is None]
    if loose:
        s.append(P("2. Change orders not tied to a work item", "Heading2"))
        for c in loose: s += change_block(c)
    s.append(P("3. Chronology (oldest first)", "Heading2"))
    rows = [["#", "When (UTC)", "Who", "What happened", "Seal"]] + [
        [str(e["seq"]), e["created_at"].replace("T", " ")[:19], Paragraph(f"{esc(e['who'])}<br/>({e['role']})", SMALL),
         Paragraph(esc(describe(e)), SMALL), e["hash"][:8]] for e in EventRepo(db).all()]
    t = Table(rows, colWidths=[1 * cm, 3.2 * cm, 3 * cm, 7.8 * cm, 1.6 * cm], repeatRows=1)
    t.setStyle(TableStyle([("FONTSIZE", (0, 0), (-1, -1), 8), ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                           ("GRID", (0, 0), (-1, -1), 0.25, colors.grey), ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    s.append(t)

    def footer(c, d):
        c.setFont("Helvetica", 8); c.drawString(2 * cm, 1 * cm, f"SiteProof - {project}"); c.drawRightString(19 * cm, 1 * cm, f"Page {d.page}")
    buf = BytesIO()
    SimpleDocTemplate(buf, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=2 * cm, bottomMargin=2 * cm,
                      title="SiteProof Review Report").build(s, onFirstPage=footer, onLaterPages=footer)
    return buf.getvalue()
