"""Persistent, immutable catalog attestations in the isolated staging database."""
import json

SCHEMA = """
CREATE TABLE IF NOT EXISTS research_catalog_reviews (
    source_sha256 TEXT PRIMARY KEY,
    row_count INTEGER NOT NULL CHECK (row_count > 0),
    actor_id INTEGER NOT NULL,
    actor_role TEXT NOT NULL,
    recorded_at TEXT NOT NULL,
    dataset_json TEXT NOT NULL,
    FOREIGN KEY(actor_id) REFERENCES users(id)
);
"""

def install_catalog_review_schema(db):
    db.execute(SCHEMA.strip())

def save_owner_review(db, reviewed, user, audit):
    """Save exactly one immutable record per source; audit atomically with insertion."""
    source = reviewed["source_sha256"]
    meta = reviewed["owner_review"]
    if meta["recorded_by"] != str(user["id"]):
        raise ValueError("Review actor mismatch")
    reviewed = {**reviewed, "owner_review": {**meta, "recorded_in_erp": True}}
    payload = json.dumps(reviewed, ensure_ascii=False, sort_keys=True)
    with db:
        cur = db.execute(
            """INSERT INTO research_catalog_reviews
               (source_sha256,row_count,actor_id,actor_role,recorded_at,dataset_json)
               VALUES (?,?,?,?,?,?) ON CONFLICT(source_sha256) DO NOTHING""",
            (source, len(reviewed["rows"]), user["id"], user["role"],
             meta["recorded_at_utc"], payload))
        if cur.rowcount != 1:
            existing = db.execute(
                "SELECT dataset_json FROM research_catalog_reviews WHERE source_sha256=?",
                (source,)).fetchone()
            if not existing:
                raise RuntimeError("Review record could not be recovered")
            return json.loads(existing["dataset_json"]), False
        audit(db, user, "RESEARCH_CATALOG_OWNER_REVIEW", "research_catalog",
              user["id"], after={"source_sha256":source, "row_count":len(reviewed["rows"]),
                                  "scope":"CATALOG_EXCERPT", "status":"OWNER_REVIEWED"})
    return reviewed, True

def list_reviews(db):
    return [dict(row) for row in db.execute(
        """SELECT source_sha256,row_count,actor_id,actor_role,recorded_at
           FROM research_catalog_reviews ORDER BY recorded_at DESC LIMIT 100""").fetchall()]

def get_review(db, source):
    row = db.execute("SELECT dataset_json FROM research_catalog_reviews WHERE source_sha256=?",
                     (source,)).fetchone()
    return json.loads(row["dataset_json"]) if row else None
