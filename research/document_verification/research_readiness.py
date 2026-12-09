"""Operational readiness only; catalog and PDF counts are not benchmark results."""
def summarize_readiness(db):
    catalogs = db.execute(
        "SELECT COUNT(*) AS n, COALESCE(SUM(row_count),0) AS rows FROM research_catalog_reviews"
    ).fetchone()
    groups = db.execute(
        "SELECT document_type, COUNT(*) AS n FROM research_pdf_extractions GROUP BY document_type ORDER BY document_type"
    ).fetchall()
    by_type = {row["document_type"]: int(row["n"]) for row in groups}
    return {
        "catalog_snapshots": int(catalogs["n"]),
        "catalog_rows_across_snapshots": int(catalogs["rows"]),
        "pdf_snapshots": sum(by_type.values()),
        "pdf_snapshots_by_type": by_type,
        "independently_adjudicated_gold_claims": None,
        "locked_benchmark_runs": None,
        "metrics": None,
        "benchmark_ready": False,
        "note": "Operational inventory only. No locked gold labels or comparative benchmark results are recorded by this workspace.",
    }
