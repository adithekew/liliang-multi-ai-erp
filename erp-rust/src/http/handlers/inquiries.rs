use laravel::auth::Authenticated;
use laravel::db;
use laravel::inertia::{self, Page, props};
use laravel::model::create;
use laravel::prelude::*;
use serde_json::{Value, json};

use crate::ai;
use crate::models::{AuditEvent, Inquiry, InquiryStatus, MatchCandidate, MatchRun, Product, Role, User};

pub const CREATORS: [Role; 2] = [Role::Sales, Role::Admin];

#[laravel::query]
pub struct CreateQuery {
    pub q: Option<String>,
}

#[laravel::input]
#[validate(authenticated)]
pub struct NewInquiry {
    #[validate(required, min_length(5), max_length(3000))]
    pub requirement: String,
    #[validate(max_length(80))]
    pub customer_ref: Option<String>,
}

pub async fn index(user: Authenticated<User>) -> laravel::Result<Page> {
    let mut query = Inquiry::query().latest(Inquiry::created_at).limit(100);
    query = match user.role {
        Role::Sales => query.filter(Inquiry::user_id.eq(user.id)),
        Role::Gudang => query.filter(Inquiry::status.eq(InquiryStatus::Approved)),
        Role::Admin | Role::Technical | Role::Manager => query,
    };
    let hide = user.role == Role::Gudang;
    let inquiries: Vec<Value> = query.get().await?.iter().map(|i| summary(i, hide)).collect();

    Ok(inertia::render(
        "transaksi/Index",
        props! {
            inquiries,
            can_create => user.is_any(&CREATORS),
        },
    ))
}

pub async fn create(user: Authenticated<User>, Query(query): Query<CreateQuery>) -> laravel::Result<Page> {
    laravel::abort_unless(user.is_any(&CREATORS), 403)?;

    Ok(inertia::render(
        "transaksi/Create",
        props! {
            requirement => query.q.unwrap_or_default(),
        },
    ))
}

pub async fn store(user: Authenticated<User>, Valid(input): Valid<NewInquiry>) -> laravel::Result<Redirect> {
    laravel::abort_unless(user.is_any(&CREATORS), 403)?;

    let customer_ref = match input.customer_ref.as_deref().map(str::trim) {
        Some(reference) if !reference.is_empty() => reference.to_owned(),
        _ => "ANON".to_owned(),
    };
    let requirement = input.requirement.trim().to_owned();

    let inquiry = db::transaction(async |_| {
        let inquiry = create!(Inquiry {
            user_id: user.id,
            customer_ref: &customer_ref,
            requirement: &requirement
        })
        .await?;
        AuditEvent::record(
            &user,
            "NEW_INQUIRY",
            "inquiry",
            inquiry.id,
            json!({}),
            json!({ "status": inquiry.status }),
        )
        .await?;
        Ok(inquiry)
    })
    .await?;

    Ok(Redirect::to(format!("/transaksi/{}", inquiry.id)))
}

pub async fn show(user: Authenticated<User>, inquiry: Inquiry) -> laravel::Result<Page> {
    laravel::abort_unless(inquiry.visible_to(&user), 403)?;

    let hide = user.role == Role::Gudang;
    let run = MatchRun::query()
        .filter(MatchRun::inquiry_id.eq(inquiry.id))
        .order_by(MatchRun::id.desc())
        .first()
        .await?;
    let candidates = match (&run, hide) {
        (Some(run), false) => candidate_rows(run.id).await?,
        _ => Vec::new(),
    };
    let can_match = inquiry.status == InquiryStatus::New
        && match user.role {
            Role::Admin | Role::Technical => true,
            Role::Sales => inquiry.user_id == user.id,
            Role::Manager | Role::Gudang => false,
        };

    Ok(inertia::render(
        "transaksi/Show",
        props! {
            inquiry => summary(&inquiry, hide),
            requirement => (!hide).then(|| ai::interpret(&inquiry.requirement)),
            run,
            candidates,
            can_match,
        },
    ))
}

pub fn summary(inquiry: &Inquiry, hide_requirement: bool) -> Value {
    json!({
        "id": inquiry.id,
        "status": inquiry.status,
        "next_role": inquiry.status.next_role(),
        "customer_ref": if hide_requirement { "REDACTED" } else { inquiry.customer_ref.as_str() },
        "requirement": (!hide_requirement).then_some(&inquiry.requirement),
        "created_at": inquiry.created_at,
    })
}

async fn candidate_rows(run_id: i64) -> laravel::Result<Vec<Value>> {
    let candidates = MatchCandidate::query()
        .filter(MatchCandidate::match_run_id.eq(run_id))
        .order_by(MatchCandidate::rank)
        .get()
        .await?;
    let ids: Vec<i64> = candidates.iter().map(|c| c.product_id).collect();
    let products = Product::find_many(ids).await?;

    Ok(candidates
        .iter()
        .map(|candidate| {
            let product = products.iter().find(|p| p.id == candidate.product_id);
            json!({
                "rank": candidate.rank,
                "score": candidate.score,
                "product_form": candidate.product_form,
                "explanation": candidate.explanation,
                "sku": product.map(|p| &p.sku),
                "name": product.map(|p| &p.name),
            })
        })
        .collect())
}
