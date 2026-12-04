use laravel::model::model;
use laravel::time::Timestamp;

#[model]
pub struct MatchRun {
    pub id: i64,
    pub inquiry_id: i64,
    pub user_id: i64,
    pub method: String,
    pub latency_ms: i64,
    pub candidate_count: i32,
    pub created_at: Timestamp,
    pub updated_at: Timestamp,
}

#[model]
pub struct MatchCandidate {
    pub id: i64,
    pub match_run_id: i64,
    pub product_id: i64,
    pub rank: i32,
    pub score: f64,
    pub product_form: String,
    pub explanation: serde_json::Value,
    pub created_at: Timestamp,
    pub updated_at: Timestamp,
}
