CREATE TABLE IF NOT EXISTS reminder_devices(
 uid TEXT NOT NULL, device_id TEXT NOT NULL, endpoint TEXT NOT NULL UNIQUE,
 p256dh TEXT NOT NULL, auth TEXT NOT NULL, key TEXT NOT NULL, expires INTEGER NOT NULL,
 PRIMARY KEY(uid,device_id));
CREATE INDEX IF NOT EXISTS reminder_device_expiry ON reminder_devices(uid,expires);
