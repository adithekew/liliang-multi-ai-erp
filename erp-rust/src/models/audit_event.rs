use laravel::model::{create, model};
use laravel::time::Timestamp;
use serde_json::{Value, json};
use sha2::{Digest, Sha256};

use crate::models::User;

/// An append-only, low-PII record written in the same transaction as the change it describes.
#[model]
pub struct AuditEvent {
    pub id: i64,
    pub user_id: Option<i64>,
    pub actor_role: String,
    pub action: String,
    pub entity: String,
    pub entity_id: String,
    pub before_state: Value,
    pub after_state: Value,
    pub payload_sha256: String,
    pub created_at: Timestamp,
    pub updated_at: Timestamp,
}

impl AuditEvent {
    pub async fn record(
        actor: &User,
        action: &str,
        entity: &str,
        entity_id: impl ToString,
        before: Value,
        after: Value,
    ) -> laravel::Result<AuditEvent> {
        let entity_id = entity_id.to_string();
        let actor_role = actor.role.slug();
        let payload = json!({
            "actor": actor.id,
            "role": actor_role,
            "action": action,
            "entity": entity,
            "entity_id": entity_id,
            "before": before,
            "after": after,
            "at": laravel::now().to_string(),
        });
        let payload_sha256 = format!("{:x}", Sha256::digest(payload.to_string().as_bytes()));

        create!(AuditEvent {
            user_id: actor.id,
            actor_role,
            action,
            entity,
            entity_id,
            before_state: before,
            after_state: after,
            payload_sha256,
        })
        .await
    }
}
