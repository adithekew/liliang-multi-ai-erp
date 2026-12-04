use laravel::auth::Authenticated;
use laravel::inertia::{self, Page, props};
use serde_json::{Value, json};

use crate::http::handlers::inquiries;
use crate::models::{Inquiry, InquiryStatus, Role, User};

const DESKS: [Role; 4] = [Role::Sales, Role::Technical, Role::Manager, Role::Gudang];

#[laravel::auth::page(home)]
pub async fn show(user: Authenticated<User>) -> laravel::Result<Page> {
    let mut desks = Vec::new();
    for role in DESKS {
        let count = Inquiry::query()
            .filter(Inquiry::status.is_in(statuses_for(role)))
            .count()
            .await?;
        desks.push(json!({ "role": role, "name": role.label(), "count": count, "mine": user.role == role }));
    }

    let mut queue = Inquiry::query().latest(Inquiry::created_at).limit(8);
    queue = match user.role {
        Role::Admin => queue,
        Role::Sales => queue
            .filter(Inquiry::user_id.eq(user.id))
            .filter(Inquiry::status.is_in(statuses_for(Role::Sales))),
        role => queue.filter(Inquiry::status.is_in(statuses_for(role))),
    };
    let hide = user.role == Role::Gudang;
    let queue: Vec<Value> = queue.get().await?.iter().map(|i| inquiries::summary(i, hide)).collect();

    Ok(inertia::render("Beranda", props! { desks, queue }))
}

fn statuses_for(role: Role) -> Vec<InquiryStatus> {
    InquiryStatus::ALL
        .into_iter()
        .filter(|status| status.next_role() == role)
        .collect()
}
