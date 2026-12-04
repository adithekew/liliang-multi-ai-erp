use app::models::{Role, User};
use laravel::model::create;
use laravel::testing::prelude::*;

#[laravel::test]
async fn the_landing_page_is_public(app: Application) {
    app.get("/").await.assert_ok().assert_inertia().component("Landing");
}

#[laravel::test]
async fn guests_are_redirected_from_beranda_to_login(app: Application) {
    app.get("/beranda").await.assert_redirect_to("/login");
}

#[laravel::test]
async fn registration_is_not_public(app: Application) {
    app.get("/register").await.assert_not_found();
}

#[laravel::test]
async fn users_can_log_in_and_the_login_is_audited(app: Application) -> laravel::Result<()> {
    let user = create!(User::factory() { password: "a-long-password" }).await?;

    app.post("/login")
        .form([("email", user.email.as_str()), ("password", "a-long-password")])
        .await
        .assert_redirect_to("/beranda")
        .assert_authenticated_as(&user);

    app.assert_database_has("audit_events", json!({ "user_id": user.id, "action": "LOGIN_SUCCESS" }))
        .await;

    Ok(())
}

#[laravel::test]
async fn users_cannot_log_in_with_the_wrong_password(app: Application) -> laravel::Result<()> {
    let user = create!(User::factory() { password: "a-long-password" }).await?;

    app.post("/login")
        .form([("email", user.email.as_str()), ("password", "wrong-password")])
        .await
        .assert_invalid(&["email"])
        .assert_guest();

    Ok(())
}

#[laravel::test]
async fn users_can_log_out(app: Application) -> laravel::Result<()> {
    let user = User::factory().create().await?;

    app.post("/logout")
        .acting_as(&user)
        .await
        .assert_redirect_to("/")
        .assert_guest();

    Ok(())
}

#[laravel::test]
async fn only_admins_open_user_management(app: Application) -> laravel::Result<()> {
    let admin = User::factory().role(Role::Admin).create().await?;
    let sales = User::factory().create().await?;

    app.get("/admin/users").acting_as(&admin).await.assert_ok();
    app.get("/admin/users").acting_as(&sales).await.assert_forbidden();

    Ok(())
}

#[laravel::test]
async fn admins_create_accounts_with_a_role(app: Application) -> laravel::Result<()> {
    let admin = User::factory().role(Role::Admin).create().await?;

    app.post("/admin/users")
        .acting_as(&admin)
        .form([
            ("name", "Rina Technical"),
            ("email", "Rina@Liliang.local"),
            ("password", "a-long-password"),
            ("role", "technical"),
        ])
        .await
        .assert_redirect();

    app.assert_database_has("users", json!({ "email": "rina@liliang.local", "role": "technical" }))
        .await;
    app.assert_database_has("audit_events", json!({ "user_id": admin.id, "action": "CREATE_USER" }))
        .await;

    Ok(())
}
