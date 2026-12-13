# SiteProof: construction evidence and change records

SiteProof keeps site photos, change orders and approval decisions in one shared record, so nobody has to dig through chat threads to work out *what was documented, who agreed, and when*. One project, three roles (contractor, consultant, owner). Photos are linked to work items or change orders; changes go through a two-step approval; every action is stored under a named user in a tamper-evident history; a PDF report collects it for review.

**Stack:** Python 3.10+, Flask, SQLite, ReportLab (PDF), Pillow (image check), pytest. Plain HTML/CSS pages, no JavaScript framework.

## 1. Installation
Requirements: Python 3.10 or newer and `pip`. No database server needed.

```bash
git clone https://github.com/uakcuber/SITEPROOF.git && cd SITEPROOF
python -m venv .venv
source .venv/bin/activate          # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py init              # creates instance/siteproof.db, three demo users, two demo work items
python manage.py run               # open http://127.0.0.1:5000
```
`init` refuses to run if the database exists; delete the `instance/` folder to start over.
