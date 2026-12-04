# Liliang ERP · Laravel Rust

Rebuild of the PT Liliang ERP pilot on [Laravel for Rust](https://laravel.com/rust) (Axum + Tokio) with Inertia, React, TypeScript, Tailwind and Vite+. The Python pilot in the repository root stays live until this version reaches parity.

## Requirements

- Rust 1.99 or later, Node.js 24.11 or later, MySQL 8.4
- Windows: Visual Studio Build Tools with the C++ workload (the framework compiles C dependencies)
- For the pilot import: the repository's Python venv with `psycopg` and `pymysql`

## Run locally

```shell
npm install
cp .env.example .env          # set DATABASE_URL (mysql://), PILOT_DATABASE_URL and SEED_PASSWORD
cargo run -- key:generate
cargo run -- migrate
../.venv/Scripts/python database/tools/import_pilot.py   # copy the pilot's Neon data, read-only
cargo run -- db:seed          # adds missing <role>@liliang.local accounts; demo SKUs only if the catalog is empty
npm run dev                   # Rust server, queue worker and Vite together
```

Accounts imported from the pilot keep their passwords. The pilot stored argon2 hashes; the first login verifies the argon2 hash, saves a bcrypt hash and clears the old one.

The import copies users, products, physical stock, inquiries, matching runs, candidates, reviews and the audit trail, checks row counts before committing, and records an `IMPORT_PILOT` audit event. It does not copy sessions, the older `audits` table, the unverified PDF stock reference, catalog import metadata or the empty sample/WMS tables.

The `laravel` CLI is optional: every `laravel <command>` also runs as `cargo run -- <command>`.

## Check

```shell
cargo test                    # feature tests use numbered copies of the MySQL database
cargo clippy --all-targets -- -D warnings
npm run types:check && npm run check
```

## AI engine

`src/ai` is a port of `../research/catalog_matcher.py` (AI-01 requirement reading, AI-02 BM25 with flavor, form and application gates). `tests/matcher.rs` checks it against `tests/fixtures/matcher_parity.json`, generated from the Python code:

```shell
../.venv/Scripts/python tests/fixtures/generate_matcher_parity.py
```

## Milestones

1. Done: landing, login, app shell, Beranda, Transaksi (create inquiry and run matching), Katalog with physical stock, AI Lab, Laporan list, Admin accounts, audit events, MySQL import of the pilot data.
2. Next: Technical review (labels 0–3), Manager decision, sample flow, Gudang stock and Surat Jalan, PDF reports, catalog detail import, deployment.
