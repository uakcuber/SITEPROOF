CREATE TABLE users(id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE,
  password_hash TEXT NOT NULL, role TEXT NOT NULL CHECK(role IN ('contractor','consultant','owner')));
CREATE TABLE work_items(id INTEGER PRIMARY KEY, code TEXT NOT NULL UNIQUE, title TEXT NOT NULL,
  description TEXT NOT NULL DEFAULT '', created_by INTEGER NOT NULL REFERENCES users(id), created_at TEXT NOT NULL);
CREATE TABLE change_orders(id INTEGER PRIMARY KEY, work_item_id INTEGER REFERENCES work_items(id),
  title TEXT NOT NULL, description TEXT NOT NULL, cost_impact REAL NOT NULL DEFAULT 0,
  status TEXT NOT NULL, submitted_by INTEGER NOT NULL REFERENCES users(id), created_at TEXT NOT NULL);
CREATE TABLE evidence(id INTEGER PRIMARY KEY, work_item_id INTEGER REFERENCES work_items(id),
  change_id INTEGER REFERENCES change_orders(id), filename TEXT NOT NULL, sha256 TEXT NOT NULL,
  taken_at TEXT NOT NULL, latitude REAL, longitude REAL, note TEXT NOT NULL,
  submitted_by INTEGER NOT NULL REFERENCES users(id), created_at TEXT NOT NULL,
  CHECK(work_item_id IS NOT NULL OR change_id IS NOT NULL));
CREATE TABLE decisions(id INTEGER PRIMARY KEY, change_id INTEGER NOT NULL REFERENCES change_orders(id),
  decided_by INTEGER NOT NULL REFERENCES users(id), role TEXT NOT NULL,
  decision TEXT NOT NULL CHECK(decision IN ('approved','rejected')), comment TEXT NOT NULL DEFAULT '', created_at TEXT NOT NULL);
CREATE TABLE events(seq INTEGER PRIMARY KEY, actor_id INTEGER NOT NULL REFERENCES users(id), type TEXT NOT NULL,
  entity TEXT NOT NULL, entity_id INTEGER NOT NULL, payload TEXT NOT NULL, created_at TEXT NOT NULL,
  prev_hash TEXT NOT NULL UNIQUE, hash TEXT NOT NULL UNIQUE);
CREATE TABLE notifications(id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
  message TEXT NOT NULL, link TEXT, is_read INTEGER NOT NULL DEFAULT 0, created_at TEXT NOT NULL);

-- Tamper protection: history can be added to, never rewritten.
CREATE TRIGGER events_no_update BEFORE UPDATE ON events BEGIN SELECT RAISE(ABORT,'The event history is append-only'); END;
CREATE TRIGGER events_no_delete BEFORE DELETE ON events BEGIN SELECT RAISE(ABORT,'The event history is append-only'); END;
CREATE TRIGGER evidence_no_update BEFORE UPDATE ON evidence BEGIN SELECT RAISE(ABORT,'Evidence cannot be edited; add a new record instead'); END;
CREATE TRIGGER evidence_no_delete BEFORE DELETE ON evidence BEGIN SELECT RAISE(ABORT,'Evidence cannot be deleted'); END;
CREATE TRIGGER decisions_no_update BEFORE UPDATE ON decisions BEGIN SELECT RAISE(ABORT,'Decisions cannot be edited'); END;
CREATE TRIGGER decisions_no_delete BEFORE DELETE ON decisions BEGIN SELECT RAISE(ABORT,'Decisions cannot be deleted'); END;
CREATE TRIGGER change_locked BEFORE UPDATE ON change_orders WHEN OLD.status IN ('APPROVED','REJECTED')
  BEGIN SELECT RAISE(ABORT,'A decided change order is locked'); END;
CREATE TRIGGER change_no_delete BEFORE DELETE ON change_orders BEGIN SELECT RAISE(ABORT,'Change orders cannot be deleted'); END;
