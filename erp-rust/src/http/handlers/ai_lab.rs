use laravel::auth::Authenticated;
use laravel::inertia::{self, Page, props};

use crate::ai;
use crate::models::{Role, User};

pub async fn show(user: Authenticated<User>) -> laravel::Result<Page> {
    laravel::abort_if(user.role == Role::Gudang, 403)?;

    Ok(inertia::render("AiLab", props! { method => ai::METHOD }))
}
