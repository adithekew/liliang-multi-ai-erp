# PT Liliang ERP (Laravel for Rust)

The Laravel for Rust rebuild of the PT Liliang ERP research pilot that lives in the repository root (Python FastAPI). Inertia + React + TypeScript + Tailwind, with a custom "browsing machine" design (no component library). There is no public registration: Admin creates accounts and each account has one role (`admin`, `sales`, `technical`, `manager`, `gudang`).

## Project Layout

- `src/app.rs` — Application configuration (`Application::configure()`), migrations, auth, routing, and middleware.
- `src/ai/` — AI-01 requirement reading and AI-02 BM25 matching, ported from `../research/catalog_matcher.py`. `tests/matcher.rs` checks parity against `tests/fixtures/matcher_parity.json`; regenerate it with `tests/fixtures/generate_matcher_parity.py` whenever the Python matcher changes.
- `src/routes/` — Route definitions (`web.rs`, `api.rs`, `channels.rs`).
- `src/http/handlers/` — Request handlers organized by resource (`auth/sessions.rs` for login/logout, `admin/users.rs` for account management).
- `src/http/middleware/` — Application middleware (including `HandleInertiaRequests`).
- `src/models/` — Database models and factories. Every state change writes an `AuditEvent` in the same transaction.
- `src/config/` — Application configuration structs.
- `src/console/` — Console commands.
- `database/migrations/` — Migrations, one table per file: the app runs on MySQL, where DDL commits implicitly.
- `database/tools/import_pilot.py` — Read-only copy of the Python pilot's Neon data into this schema (see README).
- `database/seeders/` — Local demo products and one account per role (requires `SEED_PASSWORD`; refuses to run in production).
- `resources/js/pages/` — Inertia React page components (`auth/Login`, `Landing`, `Beranda`, `transaksi/*`, `Katalog`, `AiLab`, `Laporan`, `admin/Users`).
- `resources/js/layouts/AppLayout.tsx` — The app shell: centred nav capsule, address bar, loading sweep, page transitions, and the post-login boot overlay.
- `tests/` — Feature and direct component tests (`#[laravel::test]`).

## Product rules

- AI output is advisory. BM25 scores are uncalibrated ranking scores, never accuracy percentages, and halal/regulatory status is always `UNKNOWN` until a human verifies it.
- Sales sees only its own inquiries. Gudang never receives the free-text requirement or customer reference.
- The public `/api/preview` endpoint only runs on the synthetic demo catalog in `src/ai/mod.rs`; company catalog rows never leave authenticated pages.
- UI copy is short: 1–3 word headings and labels, no explanatory paragraphs or disclaimers on screen.

## Commands

- Run tests: `cargo test` (filter by name, e.g. `cargo test posts`)
- Run app commands: `laravel <command>` (e.g. `laravel route:list`, `laravel list`, `laravel migrate`), or `cargo run -- <command>` if the `laravel` CLI is not installed
- Lint Rust: `cargo clippy --all-targets`
- Format Rust: `cargo fmt`
- Typecheck frontend: `npm run types:check`
- Lint/format frontend: `npm run check` / `npm run check:fix`
- Build frontend assets: `npm run build` (or `npm run build:ssr` for SSR)

## Conventions

- Check the installed framework docs first. Never guess Laravel for Rust APIs from Laravel PHP or other Rust frameworks—use the `writing-laravel-rust-apps` skill to locate and read the exact Markdown docs for the installed `laravel-rust` version.
- Check sibling files before adding new code and match the application's existing patterns. Be disciplined about creating new folders—organize cleanly by domain, keep a model's factory and policy in the same file as the model, and group small sets of events or listeners together rather than splitting every type into its own file.
- Keep handlers lean and resource-oriented, using standard CRUD actions (`index`, `show`, `create`, `store`, `edit`, `update`, `destroy`). When an operation doesn't fit those verbs, create a focused sub-resource handler module rather than adding custom verb functions to an existing resource.
- Write expressive, direct, idiomatic Rust. Favor clear domain names, short cohesive functions, and shallow structure over layers of indirection (no speculative repositories or abstract wrappers). Use comments sparingly—only for a non-obvious *why*, never to narrate what the code does.
- Keep tests straightforward and focused on app behavior. Write HTTP feature tests (`app.get`, `app.post`, etc.) with subsystem fakes (`queue::fake`, `mail::fake`, etc.), and test jobs, listeners, and scheduled logic directly in their own test files. Verify changes with real tests rather than throwaway scripts, and do not test framework behavior itself.

## Skills

Load the relevant skill under `.agents/skills/` when working on these areas:

- `writing-laravel-rust-apps` — Locating version-matched framework docs, application structure, resource handlers, models, validation, queues, and Rust idioms.
- `testing-laravel-rust-apps` — Writing feature tests, faking subsystems, and testing jobs, listeners, and scheduled tasks directly.
- `inertia-frontend` — Building Inertia v3 + React + TypeScript pages, forms, shared props, and Vite Plus assets.
