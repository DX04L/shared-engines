CREATE TABLE IF NOT EXISTS reminders(
 uid TEXT, id TEXT, rev INTEGER, source TEXT, title TEXT, due INTEGER,
 state TEXT, attempts INTEGER DEFAULT 0, available INTEGER, lease TEXT,
 PRIMARY KEY(uid,id));
CREATE INDEX IF NOT EXISTS ready ON reminders(state,available);
