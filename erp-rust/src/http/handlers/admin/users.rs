use laravel::auth::Authenticated;
use laravel::db;
use laravel::hash::Password;
use laravel::inertia::{self, Page, props};
use laravel::model::create;
use laravel::prelude::*;
use serde_json::{Value, json};

use crate::models::{AuditEvent, Role, User};

#[laravel::input]
#[validate(authenticated)]
pub struct NewUser {
    #[validate(required, max_length(120))]
    pub name: String,
    #[transform(lowercase)]
    #[validate(required, email, max_length(255), unique(User::email))]
    pub email: String,
    #[validate(required, password)]
    pub password: Password,
    pub role: Role,
}

pub async fn index(user: Authenticated<User>) -> laravel::Result<Page> {
    laravel::abort_unless(user.role == Role::Admin, 403)?;

    let users: Vec<Value> = User::query()
        .order_by(User::id)
        .get()
        .await?
        .iter()
        .map(|u| json!({ "id": u.id, "name": u.name, "email": u.email, "role": u.role }))
        .collect();
    let roles: Vec<Value> = Role::ALL
        .iter()
        .map(|r| json!({ "value": r, "label": r.label() }))
        .collect();

    Ok(inertia::render("admin/Users", props! { users, roles }))
}

pub async fn store(user: Authenticated<User>, Valid(input): Valid<NewUser>) -> laravel::Result<Redirect> {
    laravel::abort_unless(user.role == Role::Admin, 403)?;

    db::transaction(async |_| {
        let created = create!(User {
            name: &input.name,
            email: &input.email,
            role: input.role,
            password: &input.password,
        })
        .await?;
        AuditEvent::record(
            &user,
            "CREATE_USER",
            "user",
            created.id,
            json!({}),
            json!({ "role": created.role }),
        )
        .await?;
        Ok(())
    })
    .await?;

    inertia::flash("toast", "Akun dibuat")?;

    Ok(Redirect::back())
}
