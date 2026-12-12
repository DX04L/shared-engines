CREATE TABLE IF NOT EXISTS reminders(
 uid TEXT, id TEXT, rev INTEGER, source TEXT, title TEXT, due INTEGER,
 state TEXT, attempts INTEGER DEFAULT 0, available INTEGER, lease TEXT,
 PRIMARY KEY(uid,id));
CREATE INDEX IF NOT EXISTS ready ON reminders(state,available);
CREATE INDEX IF NOT EXISTS reminder_queue ON reminders(available,uid,id)
 WHERE state IN ('pending','sending');
CREATE INDEX IF NOT EXISTS reminder_list ON reminders(uid,due,id);
CREATE TABLE IF NOT EXISTS reminder_delivery(
 uid TEXT NOT NULL, id TEXT NOT NULL, rev INTEGER NOT NULL,
 device TEXT NOT NULL, outcome TEXT NOT NULL, status INTEGER,
 attempted INTEGER NOT NULL, tries INTEGER NOT NULL,
 PRIMARY KEY(uid,id,rev,device));
