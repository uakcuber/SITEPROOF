"""Database connection helpers (SQLite)."""
import sqlite3
from pathlib import Path
from flask import g, current_app

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys=ON")
    return g.db

def close_db(_=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()

def begin(db):
    """Take the write lock up front so two people can't extend the history from the same point."""
    if not db.in_transaction:
        db.execute("BEGIN IMMEDIATE")

def init_db(db):
    db.executescript((Path(__file__).parent / "schema.sql").read_text())
