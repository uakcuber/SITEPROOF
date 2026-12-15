"""Usage:  python manage.py init   (create database + demo users)
          python manage.py run    (start on http://127.0.0.1:5000)"""
import sys
from siteproof import create_app
from siteproof.db import get_db, init_db
from siteproof.seed import seed, DEMO_USERS, DEMO_PASSWORD

app = create_app()
if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "run"
    if cmd == "init":
        import os
        if os.path.exists(app.config["DATABASE"]): sys.exit("Database already exists. Delete instance/ to start fresh.")
        with app.app_context():
            init_db(get_db()); seed(get_db())
        print("Ready. Demo logins (password %s):" % DEMO_PASSWORD)
        for n, e, r in DEMO_USERS: print(f"  {r:<11} {e}")
    else:
        app.run(debug=False)
