use laravel::model::model;
use laravel::prelude::*;
use laravel::time::Timestamp;
use serde::{Deserialize, Serialize};

#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize, Enum)]
#[serde(rename_all = "snake_case")]
pub enum ReviewDecision {
    Accept,
    Reject,
    NeedsInfo,
}

/// A Technical expert's 0–3 relevance label for one candidate of one matching run.
#[model]
pub struct Review {
    pub id: i64,
    pub match_run_id: i64,
    pub product_id: i64,
    pub user_id: i64,
    pub decision: ReviewDecision,
    pub label: i16,
    pub note: String,
    pub created_at: Timestamp,
    pub updated_at: Timestamp,
}
