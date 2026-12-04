use app::models::{Inquiry, InquiryStatus, PhysicalStock, Product, Role, User};
use laravel::model::create;
use laravel::numeric::Decimal;
use laravel::testing::prelude::*;

async fn strawberry() -> laravel::Result<Product> {
    create!(Product::factory() {
        sku: "FLV-STRAW-01",
        name: "Strawberry Flavor",
        description: "Ripe sweet strawberry for dairy beverages",
        application: "dairy",
    })
    .await
}

#[laravel::test]
async fn sales_creates_an_inquiry(app: Application) -> laravel::Result<()> {
    let sales = User::factory().create().await?;

    app.post("/transaksi")
        .acting_as(&sales)
        .form([
            ("requirement", "Butuh strawberry flavor untuk minuman susu dairy"),
            ("customer_ref", ""),
        ])
        .await
        .assert_redirect();

    app.assert_database_has(
        "inquiries",
        json!({ "user_id": sales.id, "customer_ref": "ANON", "status": "new" }),
    )
    .await;
    app.assert_database_has("audit_events", json!({ "user_id": sales.id, "action": "NEW_INQUIRY" }))
        .await;

    Ok(())
}

#[laravel::test]
async fn gudang_cannot_create_inquiries(app: Application) -> laravel::Result<()> {
    let gudang = User::factory().role(Role::Gudang).create().await?;

    app.post("/transaksi")
        .acting_as(&gudang)
        .form([("requirement", "Butuh strawberry flavor untuk minuman")])
        .await
        .assert_forbidden();

    Ok(())
}

#[laravel::test]
async fn matching_stores_the_top_candidates_once(app: Application) -> laravel::Result<()> {
    let sales = User::factory().create().await?;
    let product = strawberry().await?;
    let inquiry = create!(Inquiry {
        user_id: sales.id,
        customer_ref: "ANON",
        requirement: "Butuh strawberry flavor untuk minuman susu dairy",
    })
    .await?;

    app.post(format!("/transaksi/{}/match", inquiry.id))
        .acting_as(&sales)
        .await
        .assert_redirect();

    app.assert_database_has("inquiries", json!({ "id": inquiry.id, "status": "matched" }))
        .await;
    app.assert_database_has("match_candidates", json!({ "product_id": product.id, "rank": 1 }))
        .await;
    app.assert_database_has(
        "audit_events",
        json!({ "action": "MATCH_BASELINE", "entity_id": inquiry.id.to_string() }),
    )
    .await;

    app.post(format!("/transaksi/{}/match", inquiry.id))
        .acting_as(&sales)
        .await
        .assert_conflict();

    Ok(())
}

#[laravel::test]
async fn an_unknown_flavor_ends_with_no_match(app: Application) -> laravel::Result<()> {
    let sales = User::factory().create().await?;
    strawberry().await?;
    let inquiry = create!(Inquiry {
        user_id: sales.id,
        customer_ref: "ANON",
        requirement: "Butuh raspberry flavor untuk minuman",
    })
    .await?;

    app.post(format!("/transaksi/{}/match", inquiry.id))
        .acting_as(&sales)
        .await
        .assert_redirect();

    let inquiry = Inquiry::find_or_fail(inquiry.id).await?;
    assert_eq!(inquiry.status, InquiryStatus::NoMatch);

    Ok(())
}

#[laravel::test]
async fn sales_only_sees_its_own_inquiries(app: Application) -> laravel::Result<()> {
    let owner = User::factory().create().await?;
    let other = User::factory().create().await?;
    let inquiry = create!(Inquiry {
        user_id: owner.id,
        customer_ref: "ANON",
        requirement: "Butuh mango flavor"
    })
    .await?;

    app.get(format!("/transaksi/{}", inquiry.id))
        .acting_as(&owner)
        .await
        .assert_ok();
    app.get(format!("/transaksi/{}", inquiry.id))
        .acting_as(&other)
        .await
        .assert_forbidden();
    app.post(format!("/transaksi/{}/match", inquiry.id))
        .acting_as(&other)
        .await
        .assert_forbidden();

    Ok(())
}

#[laravel::test]
async fn gudang_never_receives_the_requirement_text(app: Application) -> laravel::Result<()> {
    let sales = User::factory().create().await?;
    let gudang = User::factory().role(Role::Gudang).create().await?;
    let inquiry = create!(Inquiry {
        user_id: sales.id,
        customer_ref: "PT CONTOH",
        requirement: "Butuh mango flavor",
        status: InquiryStatus::Approved,
    })
    .await?;

    app.get(format!("/transaksi/{}", inquiry.id))
        .acting_as(&gudang)
        .await
        .assert_ok()
        .assert_inertia()
        .component("transaksi/Show")
        .equals("inquiry.requirement", json!(null))
        .equals("inquiry.customer_ref", "REDACTED");

    Ok(())
}

#[laravel::test]
async fn the_public_preview_only_uses_the_demo_catalog(app: Application) {
    app.get("/api/preview?q=butuh%20rasa%20mangga%20untuk%20minuman")
        .await
        .assert_ok()
        .assert_json_path("requirement.flavor", "mango")
        .assert_json_path("candidates.0.sku", "FLV-MANG-03");
}

#[laravel::test]
async fn the_catalog_shows_physical_stock_in_packages(app: Application) -> laravel::Result<()> {
    let user = User::factory().create().await?;
    let product = strawberry().await?;
    create!(PhysicalStock {
        product_id: product.id,
        product_type: "Powder",
        qty_packages: Decimal::from(12),
        package_uom: "UNIT",
        dispatch_uom_status: "UNIT_DEFINED",
        confirmation_status: "USER_CONFIRMED_PHYSICAL",
        source_sha256: "0".repeat(64),
    })
    .await?;

    app.get("/katalog?q=straw")
        .acting_as(&user)
        .await
        .assert_ok()
        .assert_inertia()
        .component("Katalog")
        .equals("products.0.sku", "FLV-STRAW-01")
        .equals("products.0.stock.uom", "UNIT");

    Ok(())
}
