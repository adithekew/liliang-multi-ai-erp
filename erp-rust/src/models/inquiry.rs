use laravel::model::model;
use laravel::prelude::*;
use laravel::time::Timestamp;
use serde::{Deserialize, Serialize};

use crate::models::{Role, User};

#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize, Enum)]
#[serde(rename_all = "snake_case")]
pub enum InquiryStatus {
    New,
    Matched,
    NoMatch,
    TechReviewed,
    Approved,
    Returned,
}

impl InquiryStatus {
    pub const ALL: [InquiryStatus; 6] = [
        InquiryStatus::New,
        InquiryStatus::NoMatch,
        InquiryStatus::Matched,
        InquiryStatus::TechReviewed,
        InquiryStatus::Approved,
        InquiryStatus::Returned,
    ];

    /// The desk that acts next on an inquiry in this status.
    pub fn next_role(self) -> Role {
        match self {
            InquiryStatus::New | InquiryStatus::NoMatch | InquiryStatus::Returned => Role::Sales,
            InquiryStatus::Matched => Role::Technical,
            InquiryStatus::TechReviewed => Role::Manager,
            InquiryStatus::Approved => Role::Gudang,
        }
    }
}

#[model]
pub struct Inquiry {
    pub id: i64,
    pub user_id: i64,
    pub customer_ref: String,
    pub requirement: String,
    #[default]
    pub status: InquiryStatus,
    pub created_at: Timestamp,
    pub updated_at: Timestamp,
}

impl Inquiry {
    /// Sales sees only its own inquiries; Gudang sees only approved work, never the free-text requirement.
    pub fn visible_to(&self, user: &User) -> bool {
        match user.role {
            Role::Sales => self.user_id == user.id,
            Role::Gudang => self.status == InquiryStatus::Approved,
            Role::Admin | Role::Technical | Role::Manager => true,
        }
    }
}
