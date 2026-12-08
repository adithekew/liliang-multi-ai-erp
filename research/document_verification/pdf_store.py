"""Immutable extraction snapshots; original PDFs are not retained."""
import json
from datetime import datetime, timezone

def install_pdf_review_schema(db):
    db.execute("""CREATE TABLE IF NOT EXISTS research_pdf_extractions (
        source_sha256 TEXT PRIMARY KEY,
        source_file_name TEXT NOT NULL,
        document_type TEXT NOT NULL,
        actor_id INTEGER NOT NULL,
        recorded_at TEXT NOT NULL,
        result_json TEXT NOT NULL,
        FOREIGN KEY(actor_id) REFERENCES users(id)
    )""")

def save_pdf_extraction(db, result, user, audit):
    """Persist only server-generated extraction output, never a client result."""
    source = result["source_sha256"]
    saved = {**result, "persisted": True, "original_pdf_retained": False,
             "recorded_at": datetime.now(timezone.utc).isoformat(),
             "recorded_by": user["id"]}
    if result.get("technical_approval") is not False or result.get("external_llm_used") is not False:
        raise ValueError("Only advisory local extraction may be saved")
    with db:
        cur = db.execute("""INSERT INTO research_pdf_extractions
            (source_sha256,source_file_name,document_type,actor_id,recorded_at,result_json)
            VALUES (?,?,?,?,?,?) ON CONFLICT(source_sha256) DO NOTHING""",
            (source,saved["source_file_name"],saved["document_type"],user["id"],
             saved["recorded_at"],json.dumps(saved,ensure_ascii=False,sort_keys=True)))
        if cur.rowcount != 1:
            found = get_pdf_extraction(db,source)
            if found is None:
                raise RuntimeError("Existing snapshot not found")
            return found, False
        audit(db,user,"RESEARCH_PDF_EXTRACTION_SAVED","research_pdf",user["id"],
              after={"source_sha256":source,"method":saved["method"],
                     "document_type":saved["document_type"],"field_count":len(saved["fields"]),
                     "technical_approval":False,"original_pdf_retained":False})
    return saved, True

def list_pdf_extractions(db):
    return [dict(r) for r in db.execute("""SELECT source_sha256,source_file_name,document_type,
        actor_id,recorded_at FROM research_pdf_extractions ORDER BY recorded_at DESC LIMIT 100""").fetchall()]

def get_pdf_extraction(db, source):
    row = db.execute("SELECT result_json FROM research_pdf_extractions WHERE source_sha256=?",(source,)).fetchone()
    return json.loads(row["result_json"]) if row else None
