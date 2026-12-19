-- Existing comments table is already present in the production D1 database.
-- This migration adds bounded admin-login throttling and query indexes.
CREATE TABLE IF NOT EXISTS admin_login_attempts (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ip TEXT NOT NULL,
  created_at INTEGER NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_admin_login_ip_time
  ON admin_login_attempts(ip, created_at);

CREATE INDEX IF NOT EXISTS idx_slug_status_time
  ON comments(slug, status, created_at);

CREATE INDEX IF NOT EXISTS idx_ip_time
  ON comments(ip, created_at);
