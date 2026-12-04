use app::models::User;
use argon2::password_hash::SaltString;
use argon2::{Argon2, PasswordHasher};
use laravel::model::create;
use laravel::testing::prelude::*;

fn pilot_hash(password: &str) -> String {
    let salt = SaltString::encode_b64(b"liliang-pilot-salt").expect("valid salt");
    Argon2::default()
        .hash_password(password.as_bytes(), &salt)
        .expect("argon2 hash")
        .to_string()
}

#[laravel::test]
async fn pilot_accounts_log_in_once_with_argon2_then_use_bcrypt(app: Application) -> laravel::Result<()> {
    let user = create!(User::factory() {
        password: "not-the-pilot-password",
        legacy_password_hash: pilot_hash("pilot-password-1"),
    })
    .await?;

    app.post("/login")
        .form([("email", user.email.as_str()), ("password", "pilot-password-1")])
        .await
        .assert_redirect_to("/beranda")
        .assert_authenticated_as(&user);

    let user = User::find_or_fail(user.id).await?;
    assert!(user.legacy_password_hash.is_none());
    assert!(laravel::hash::check("pilot-password-1", &user.password).await);
    app.assert_database_has(
        "audit_events",
        json!({ "user_id": user.id, "action": "PASSWORD_REHASHED" }),
    )
    .await;

    Ok(())
}

#[laravel::test]
async fn a_wrong_password_never_matches_the_legacy_hash(app: Application) -> laravel::Result<()> {
    let user = create!(User::factory() {
        password: "not-the-pilot-password",
        legacy_password_hash: pilot_hash("pilot-password-1"),
    })
    .await?;

    app.post("/login")
        .form([("email", user.email.as_str()), ("password", "wrong-password")])
        .await
        .assert_invalid(&["email"])
        .assert_guest();

    let user = User::find_or_fail(user.id).await?;
    assert!(user.legacy_password_hash.is_some());

    Ok(())
}
