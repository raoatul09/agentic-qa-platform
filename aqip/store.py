import json, os, sqlite3
from aqip.config import settings

def save_workflow(result: dict) -> None:
    os.makedirs(os.path.dirname(settings.db_path) or ".", exist_ok=True)
    with sqlite3.connect(settings.db_path) as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS workflows (workflow_id TEXT PRIMARY KEY, created_at TEXT DEFAULT CURRENT_TIMESTAMP, payload TEXT NOT NULL)")
        conn.execute("INSERT OR REPLACE INTO workflows(workflow_id,payload) VALUES (?,?)", (result["workflow_id"], json.dumps(result)))

def list_workflows() -> list[dict]:
    if not os.path.exists(settings.db_path): return []
    with sqlite3.connect(settings.db_path) as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS workflows (workflow_id TEXT PRIMARY KEY, created_at TEXT DEFAULT CURRENT_TIMESTAMP, payload TEXT NOT NULL)")
        rows = conn.execute("SELECT payload FROM workflows ORDER BY created_at DESC LIMIT 50").fetchall()
    return [json.loads(row[0]) for row in rows]
