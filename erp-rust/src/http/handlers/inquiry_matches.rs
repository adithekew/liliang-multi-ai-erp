use std::time::Instant;

use laravel::auth::Authenticated;
use laravel::db;
use laravel::model::{create, update};
use laravel::prelude::*;
use serde_json::json;

use crate::ai::{self, CatalogItem};
use crate::models::{AuditEvent, Inquiry, InquiryStatus, MatchCandidate, MatchRun, Product, Role, User};

/// Runs AI-02 once for a new inquiry and stores the Top-5. Scores are uncalibrated BM25, not accuracy.
pub async fn store(user: Authenticated<User>, inquiry: Inquiry) -> laravel::Result<Redirect> {
    let allowed = match user.role {
        Role::Admin | Role::Technical => true,
        Role::Sales => inquiry.user_id == user.id,
        Role::Manager | Role::Gudang => false,
    };
    laravel::abort_unless(allowed, 403)?;
    laravel::abort_if(inquiry.status != InquiryStatus::New, 409)?;

    let catalog: Vec<CatalogItem> = Product::all().await?.iter().map(Product::catalog_item).collect();
    let started = Instant::now();
    let candidates = ai::score_products(&inquiry.requirement, &catalog);
    let latency_ms = started.elapsed().as_millis() as i64;
    let status = if candidates.is_empty() {
        InquiryStatus::NoMatch
    } else {
        InquiryStatus::Matched
    };

    db::transaction(async |_| {
        // Claiming the status atomically stops a double click from storing two runs.
        let claimed = update!(Inquiry::query()
            .filter(Inquiry::id.eq(inquiry.id) & Inquiry::status.eq(InquiryStatus::New)) {
            status,
        })
        .await?;
        laravel::abort_if(claimed != 1, 409)?;

        let run = create!(MatchRun {
            inquiry_id: inquiry.id,
            user_id: user.id,
            method: ai::METHOD,
            latency_ms,
            candidate_count: candidates.len() as i32,
        })
        .await?;

        for candidate in &candidates {
            create!(MatchCandidate {
                match_run_id: run.id,
                product_id: candidate.product_id,
                rank: candidate.rank as i32,
                score: candidate.score,
                product_form: &candidate.product_form,
                explanation: json!(candidate.explanation),
            })
            .await?;
        }

        AuditEvent::record(
            &user,
            "MATCH_BASELINE",
            "inquiry",
            inquiry.id,
            json!({ "status": InquiryStatus::New }),
            json!({ "status": status, "run_id": run.id, "candidates": candidates.len(), "latency_ms": latency_ms }),
        )
        .await?;

        Ok(())
    })
    .await?;

    Ok(Redirect::to(format!("/transaksi/{}", inquiry.id)))
}
