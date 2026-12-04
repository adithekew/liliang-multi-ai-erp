use laravel::prelude::*;
use serde_json::{Value, json};

use crate::ai;

#[laravel::query]
pub struct PreviewQuery {
    pub q: Option<String>,
}

/// Public AI-01/AI-02 preview for the landing page. Runs only on the synthetic demo catalog.
pub async fn index(Query(query): Query<PreviewQuery>) -> Json<Value> {
    let text: String = query.q.unwrap_or_default().chars().take(300).collect();

    Json(json!({
        "requirement": ai::interpret(&text),
        "candidates": ai::score_products(&text, &ai::demo_catalog()),
    }))
}
