"""Owner attestation for an exact catalog excerpt, separate from Technical evidence."""
from __future__ import annotations
from copy import deepcopy
from datetime import datetime, timezone
from hmac import compare_digest


def record_owner_review(dataset: dict, *, expected_sha256: str,
                        actor_ref: str, attestation: str,
                        expected_row_count: int) -> dict:
    """Apply explicit owner-review attestation to a parsed dataset, never master data.

    The authenticated actor records an owner's statement; their ERP role alone
    does not prove they are the owner. This function does not persist anything.
    """
    source = dataset.get("source_sha256", "")
    if not source or not compare_digest(source, expected_sha256):
        raise ValueError("Source hash does not match the reviewed excerpt")
    if not actor_ref.strip() or not attestation.strip():
        raise ValueError("Actor and explicit owner attestation are required")
    rows = dataset.get("rows", [])
    if not rows or len(rows) != expected_row_count or dataset.get("issues"):
        raise ValueError("Row count differs or unresolved parsing errors exist")
    keys = {(r["row_number"], r["product_code"]) for r in rows}
    if (len(keys) != len(rows) or len({r["product_code"] for r in rows}) != len(rows)
            or len({r["row_number"] for r in rows}) != len(rows)):
        raise ValueError("Duplicate product identities require resolution")
    reviewed = deepcopy(dataset)
    for row in reviewed["rows"]:
        prior = row.get("archived_format_notes", []) + row.get("flags", [])
        row["archived_format_notes"] = list(dict.fromkeys(prior))
        row["flags"] = []
        row["review_status"] = "OWNER_REVIEWED"
        row["review_source"] = "OWNER_ATTESTATION_RECORDED"
        row["review_scope"] = "CATALOG_EXCERPT"
    reviewed["technical_status"] = "NOT_INDEPENDENTLY_EVALUATED"
    reviewed["owner_review"] = {
        "status": "OWNER_REVIEWED", "source_sha256": source,
        "row_count": len(rows), "recorded_by": actor_ref,
        "attestation": attestation,
        "recorded_at_utc": datetime.now(timezone.utc).isoformat(),
        "independent_technical_validation": False, "recorded_in_erp": False,
    }
    return reviewed
