"""Copy the Python pilot's data (Neon PostgreSQL) into the Laravel Rust schema (MySQL).

The pilot connection is opened read-only; nothing is written to Neon. All MySQL writes run in
one transaction and are checked against the source row counts before commit.

Run from erp-rust/ after `cargo run -- migrate` on an empty database, and before `db:seed`:
    ../.venv/Scripts/python database/tools/import_pilot.py            # requires empty target tables
    ../.venv/Scripts/python database/tools/import_pilot.py --replace  # wipes the target tables first

Reads PILOT_DATABASE_URL and DATABASE_URL from erp-rust/.env.
"""
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote, urlsplit

import psycopg
import pymysql
from psycopg.rows import dict_row

APP = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(APP.parent))
from research.catalog_matcher import _product_form  # noqa: E402

# Insert order respects foreign keys; deletes run in reverse.
TARGETS = ["users", "products", "physical_stocks", "inquiries", "match_runs", "match_candidates", "reviews", "audit_events"]
NOT_IMPORTED = [
    "audits", "user_sessions", "sample_requests", "sample_uat_balances", "sample_uat_movements",
    "wms_demo_movements", "ai_sales_orders", "ai_sales_lines", "catalog_import_batches",
    "catalog_product_details", "catalog_stock_import_batches", "catalog_stock_reference",
    "physical_stock_confirmation", "physical_stock_before_snapshot", "reset_archives",
]


def read_env():
    values = {}
    for line in (APP / ".env").read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip().strip('"')
    return values


def mysql_connect(url):
    parts = urlsplit(url)
    if parts.scheme not in ("mysql", "mariadb"):
        sys.exit("DATABASE_URL must be a mysql:// URL")
    return pymysql.connect(
        host=parts.hostname, port=parts.port or 3306, user=unquote(parts.username or "root"),
        password=unquote(parts.password or ""), database=parts.path.lstrip("/"),
        charset="utf8mb4", autocommit=False,
    )


def utc(text):
    """Pilot timestamps are ISO text; MySQL DATETIME(6) takes naive UTC."""
    if not text:
        return None
    value = datetime.fromisoformat(str(text).replace("Z", "+00:00"))
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc).replace(tzinfo=None)


def as_json(text):
    try:
        return json.dumps(json.loads(text or "{}"), ensure_ascii=False)
    except (TypeError, ValueError):
        return "{}"


def main():
    replace = "--replace" in sys.argv
    env = read_env()
    now = datetime.now(timezone.utc).replace(tzinfo=None)

    pilot = psycopg.connect(env["PILOT_DATABASE_URL"], row_factory=dict_row, connect_timeout=20)
    pilot.read_only = True
    target = mysql_connect(env["DATABASE_URL"])
    src = pilot.cursor()
    dst = target.cursor()

    def rows(sql):
        src.execute(sql)
        return src.fetchall()

    def count(table):
        dst.execute(f"SELECT COUNT(*) FROM `{table}`")
        return dst.fetchone()[0]

    existing = {table: count(table) for table in TARGETS}
    if any(existing.values()):
        if not replace:
            sys.exit(f"Target tables are not empty: {existing}. Re-run with --replace to wipe them first.")
        for table in reversed(TARGETS):
            dst.execute(f"DELETE FROM `{table}`")

    users = rows("SELECT id, email, name, role, hash FROM users ORDER BY id")
    dst.executemany(
        "INSERT INTO users (id, name, email, role, email_verified_at, password, legacy_password_hash, created_at, updated_at)"
        " VALUES (%s, %s, %s, %s, %s, '!', %s, %s, %s)",
        [(u["id"], u["name"], u["email"].lower(), u["role"], now, u["hash"], now, now) for u in users],
    )
    user_ids = {u["id"] for u in users}

    products = rows("SELECT id, sku, name, description, profile, application, source_ref FROM products ORDER BY id")
    dst.executemany(
        "INSERT INTO products (id, sku, name, description, profile, application, source_ref, created_at, updated_at)"
        " VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
        [(p["id"], p["sku"], p["name"], p["description"], p["profile"], p["application"], p["source_ref"] or "PILOT", now, now)
         for p in products],
    )
    product_by_id = {p["id"]: p for p in products}

    stocks = rows(
        "SELECT p.id AS product_id, s.* FROM physical_inventory_stock s JOIN products p ON p.sku = s.sku ORDER BY p.id"
    )
    dst.executemany(
        "INSERT INTO physical_stocks (product_id, product_type, qty_packages, package_uom, package_content, content_uom,"
        " dispatch_uom_status, confirmation_status, source_sha256, confirmed_at, created_at, updated_at)"
        " VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
        [(s["product_id"], s["product_type"], s["qty_packages"], s["package_uom"], s["package_content"], s["content_uom"],
          s["dispatch_uom_status"], s["confirmation_status"], s["source_sha256"], utc(s["confirmed_at"]), now, now)
         for s in stocks],
    )

    inquiries = rows("SELECT id, requirement, customer_ref, created_by, status, created_at FROM inquiries ORDER BY id")
    dst.executemany(
        "INSERT INTO inquiries (id, user_id, customer_ref, requirement, status, created_at, updated_at)"
        " VALUES (%s, %s, %s, %s, %s, %s, %s)",
        [(i["id"], i["created_by"], i["customer_ref"] or "ANON", i["requirement"], i["status"].lower(),
          utc(i["created_at"]), utc(i["created_at"])) for i in inquiries],
    )

    # Candidates and reviews of products removed by the pilot's catalog reset cannot keep a foreign key.
    candidates = [c for c in rows("SELECT id, run_id, product_id, score, rank, unknown FROM candidates ORDER BY run_id, rank")
                  if c["product_id"] in product_by_id]
    per_run = {}
    for candidate in candidates:
        per_run[candidate["run_id"]] = per_run.get(candidate["run_id"], 0) + 1

    runs = rows(
        "SELECT r.id, r.inquiry_id, r.method, r.latency_ms, r.created_at, i.created_by,"
        " (SELECT e.actor_id FROM transaction_events e WHERE e.action = 'MATCH_BASELINE' AND e.entity = 'run'"
        "  AND e.entity_id = r.id::text LIMIT 1) AS actor_id"
        " FROM runs r JOIN inquiries i ON i.id = r.inquiry_id ORDER BY r.id"
    )
    dst.executemany(
        "INSERT INTO match_runs (id, inquiry_id, user_id, method, latency_ms, candidate_count, created_at, updated_at)"
        " VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
        [(r["id"], r["inquiry_id"], r["actor_id"] if r["actor_id"] in user_ids else r["created_by"], r["method"],
          r["latency_ms"] or 0, per_run.get(r["id"], 0), utc(r["created_at"]), utc(r["created_at"])) for r in runs],
    )
    run_created = {r["id"]: utc(r["created_at"]) for r in runs}

    def form(product_id):
        product = product_by_id[product_id]
        return _product_form({"name": product["name"], "description": product["description"]}) or "UNKNOWN"

    dst.executemany(
        "INSERT INTO match_candidates (id, match_run_id, product_id, `rank`, score, product_form, explanation, created_at, updated_at)"
        " VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
        [(c["id"], c["run_id"], c["product_id"], c["rank"], float(c["score"]), form(c["product_id"]),
          json.dumps({"imported_from": "pilot", "unknown_attributes": [u for u in (c["unknown"] or "").split(",") if u]}),
          run_created[c["run_id"]], run_created[c["run_id"]]) for c in candidates],
    )

    reviews = [v for v in rows(
        "SELECT v.id, v.run_id, v.product_id, v.reviewer_id, v.decision, v.label, v.note,"
        " (SELECT e.at FROM transaction_events e WHERE e.action = 'EXPERT_REVIEW' AND e.entity = 'review'"
        "  AND e.entity_id = v.id::text LIMIT 1) AS reviewed_at"
        " FROM reviews v ORDER BY v.id"
    ) if v["product_id"] in product_by_id]
    dst.executemany(
        "INSERT INTO reviews (id, match_run_id, product_id, user_id, decision, label, note, created_at, updated_at)"
        " VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
        [(v["id"], v["run_id"], v["product_id"], v["reviewer_id"], v["decision"].lower(), v["label"], v["note"] or "",
          utc(v["reviewed_at"]) or run_created[v["run_id"]], utc(v["reviewed_at"]) or run_created[v["run_id"]])
         for v in reviews],
    )

    events = rows(
        "SELECT actor_id, actor_role, action, entity, entity_id, at, before_json, after_json, payload_sha256"
        " FROM transaction_events ORDER BY at, id"
    )
    dst.executemany(
        "INSERT INTO audit_events (user_id, actor_role, action, entity, entity_id, before_state, after_state,"
        " payload_sha256, created_at, updated_at) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
        [(e["actor_id"] if e["actor_id"] in user_ids else None, e["actor_role"], e["action"], e["entity"],
          str(e["entity_id"]), as_json(e["before_json"]), as_json(e["after_json"]), e["payload_sha256"],
          utc(e["at"]), utc(e["at"])) for e in events],
    )

    expected = {
        "users": len(users), "products": len(products), "physical_stocks": len(stocks),
        "inquiries": len(inquiries), "match_runs": len(runs), "match_candidates": len(candidates),
        "reviews": len(reviews), "audit_events": len(events),
    }
    actual = {table: count(table) for table in TARGETS}
    if actual != expected:
        target.rollback()
        sys.exit(f"Row counts differ, nothing committed.\nexpected {expected}\nactual   {actual}")

    skipped = {}
    for table in NOT_IMPORTED:
        src.execute(f"SELECT COUNT(*) AS n FROM {table}")
        skipped[table] = src.fetchone()["n"]
    dropped = {
        "candidates_of_removed_products": len(rows("SELECT id FROM candidates")) - len(candidates),
        "reviews_of_removed_products": len(rows("SELECT id FROM reviews")) - len(reviews),
    }
    summary = {"imported": actual, "dropped": dropped, "not_imported": skipped}
    payload = json.dumps({"action": "IMPORT_PILOT", "summary": summary, "at": now.isoformat()}, sort_keys=True)
    dst.execute(
        "INSERT INTO audit_events (user_id, actor_role, action, entity, entity_id, before_state, after_state,"
        " payload_sha256, created_at, updated_at) VALUES (NULL, 'system', 'IMPORT_PILOT', 'database', 'pilot', '{}', %s, %s, %s, %s)",
        (json.dumps(summary), hashlib.sha256(payload.encode()).hexdigest(), now, now),
    )
    target.commit()
    pilot.rollback()

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
