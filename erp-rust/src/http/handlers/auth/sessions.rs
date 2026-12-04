use argon2::{Argon2, PasswordVerifier};
use laravel::auth::Auth;
use laravel::hash::Password;
use laravel::inertia::{self, Page};
use laravel::model::update;
use laravel::prelude::*;
use laravel::rate_limit::{self, Limit};
use laravel::validation::ValidRequest;
use serde_json::json;

use crate::http::handlers::beranda;
use crate::models::{AuditEvent, User};

#[laravel::input]
#[validate(anyone)]
pub struct Login {
    #[validate(required, email)]
    email: String,
    #[validate(required)]
    password: Password,
    #[serde(default)]
    remember: bool,
}

#[laravel::auth::page(login)]
pub async fn create() -> Page {
    inertia::render("auth/Login", ())
}

pub async fn store(auth: Auth<User>, login: ValidRequest<Login>) -> laravel::Result<Redirect> {
    let limit = Limit::per_minute(5);
    let key = format!("login:{}|{}", login.email.to_lowercase(), login.request().ip());

    rate_limit::check(&key, limit).await??;

    if let Err(error) = auth
        .attempt(&login.email, &login.password)
        .remember(login.remember)
        .await
    {
        match upgrade_legacy_password(&login.email, &login.password).await? {
            Some(user) => auth.login(&user).remember(login.remember).await?,
            None => {
                rate_limit::hit(&key, limit).await?;
                return Err(error);
            }
        }
    }

    rate_limit::clear(&key).await?;

    if let Some(user) = auth.user().await? {
        AuditEvent::record(
            &user,
            "LOGIN_SUCCESS",
            "auth",
            user.id,
            json!({}),
            json!({ "role": user.role }),
        )
        .await?;
    }

    // The app shell plays its boot sequence once, right after a successful login.
    inertia::flash("boot", true)?;

    Ok(Redirect::intended(beranda::show, ()))
}

/// Accounts imported from the Python pilot still hold an argon2 hash. When it verifies,
/// store a bcrypt hash of the same password and drop the legacy one.
async fn upgrade_legacy_password(email: &str, password: &Password) -> laravel::Result<Option<User>> {
    let Some(mut user) = User::first_where(User::email.eq(email.to_lowercase())).await? else {
        return Ok(None);
    };
    let Some(legacy) = user.legacy_password_hash.as_deref() else {
        return Ok(None);
    };
    let verified = argon2::PasswordHash::new(legacy).is_ok_and(|hash| {
        Argon2::default()
            .verify_password(password.as_str().as_bytes(), &hash)
            .is_ok()
    });
    if !verified {
        return Ok(None);
    }

    update!(user {
        password: password,
        legacy_password_hash: None::<String>,
    })
    .await?;
    AuditEvent::record(
        &user,
        "PASSWORD_REHASHED",
        "user",
        user.id,
        json!({ "hash": "argon2" }),
        json!({ "hash": "bcrypt" }),
    )
    .await?;

    Ok(Some(user))
}

pub async fn destroy(auth: Auth<User>) -> laravel::Result<Redirect> {
    auth.logout().await?;

    Ok(Redirect::to("/"))
}
