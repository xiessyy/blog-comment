import sqlite3
from pathlib import Path

db = sqlite3.connect(":memory:")
db.execute("""
CREATE TABLE comments (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  slug TEXT NOT NULL,
  nick TEXT NOT NULL,
  email TEXT,
  content TEXT NOT NULL,
  ip TEXT,
  status INTEGER NOT NULL DEFAULT 1,
  created_at INTEGER NOT NULL
)
""")
migration = Path("migrations/0001_security_hardening.sql").read_text(encoding="utf-8")
db.executescript(migration)

tables = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
indexes = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='index'")}
assert "admin_login_attempts" in tables
assert {"idx_admin_login_ip_time", "idx_slug_status_time", "idx_ip_time"} <= indexes

source = Path("worker.js").read_text(encoding="utf-8")
assert 'nick.textContent = c.nick == null ? \'\' : String(c.nick);' in source
assert 'p === "/api/init"' not in source
assert "readJsonLimited(req, 8192)" in source
assert "admin_login_attempts" in source
print("Migration and security smoke checks passed.")
