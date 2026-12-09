import json
import sqlite3
from datetime import datetime, timezone


class JobState:
    def __init__(self, db_path):
        self.db_path = str(db_path)
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS jobs (
                    job_id TEXT PRIMARY KEY,
                    status TEXT NOT NULL,
                    shot_id TEXT,
                    payload TEXT,
                    error TEXT,
                    created_at TEXT,
                    updated_at TEXT
                )
            """)

    def upsert(self, job_id, status, payload):
        now = datetime.now(timezone.utc).isoformat()
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                INSERT INTO jobs (job_id, status, shot_id, payload, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(job_id) DO UPDATE SET
                    status=excluded.status,
                    shot_id=excluded.shot_id,
                    payload=excluded.payload,
                    updated_at=excluded.updated_at
                """,
                (job_id, status, payload.get("shot_id"), json.dumps(payload, ensure_ascii=False), now, now),
            )

    def get(self, job_id):
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            row = conn.execute(
                "SELECT job_id, status, shot_id, payload, error, created_at, updated_at FROM jobs WHERE job_id=?",
                (job_id,),
            ).fetchone()
        if row is None:
            return None
        result = dict(row)
        result["payload"] = json.loads(result["payload"]) if result["payload"] else {}
        return result

    def update_status(self, job_id, status, error=None):
        now = datetime.now(timezone.utc).isoformat()
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "UPDATE jobs SET status=?, error=?, updated_at=? WHERE job_id=?",
                (status, error, now, job_id),
            )

    def list_by_status(self, status):
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                "SELECT job_id, status, shot_id, payload, error, created_at, updated_at FROM jobs WHERE status=? ORDER BY created_at, job_id",
                (status,),
            ).fetchall()
        result = []
        for row in rows:
            item = dict(row)
            item["payload"] = json.loads(item["payload"]) if item["payload"] else {}
            result.append(item)
        return result
