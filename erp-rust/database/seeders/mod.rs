use laravel::config::app::Environment;
use laravel::db::seeder;
use laravel::model::create;

use crate::config::services::Seeding;
use crate::models::{Product, Role, User};

const DEMO_PRODUCTS: [(&str, &str, &str, &str, &str); 5] = [
    (
        "FLV-STRAW-01",
        "Strawberry Flavor",
        "Ripe sweet strawberry for dairy beverages",
        "strawberry",
        "dairy",
    ),
    (
        "FLV-VANI-02",
        "Vanilla Flavor",
        "Creamy vanilla for bakery and dairy",
        "vanilla",
        "bakery",
    ),
    (
        "FLV-MANG-03",
        "Mango Flavor",
        "Tropical mango for beverages",
        "mango",
        "beverage",
    ),
    (
        "FLV-CHOCO-04",
        "Chocolate Flavor",
        "Rich chocolate for dairy and bakery",
        "chocolate",
        "dairy",
    ),
    (
        "FLV-LEMON-05",
        "Lemon Flavor",
        "Citrus lemon for cold beverages",
        "lemon",
        "beverage",
    ),
];

#[seeder(default, without_events)]
pub async fn database() -> laravel::Result<()> {
    let config = laravel::config();
    if matches!(config.app.env, Environment::Production) {
        tracing::warn!("Refusing to seed demo accounts and products in production");
        return Ok(());
    }

    // Demo flavors only fill an empty catalog; an imported company catalog stays untouched.
    if !Product::query().exists().await? {
        for (sku, name, description, profile, application) in DEMO_PRODUCTS {
            create!(Product {
                sku,
                name,
                description,
                profile,
                application,
                source_ref: "DEMO-ONLY"
            })
            .await?;
        }
    }

    let Some(password) = config.section::<Seeding>().password.clone() else {
        tracing::warn!("SEED_PASSWORD is not set; skipping role accounts");
        return Ok(());
    };
    for role in Role::ALL {
        let email = format!("{}@liliang.local", role.slug());
        if User::first_where(User::email.eq(&email)).await?.is_none() {
            create!(User {
                name: role.label(),
                email: &email,
                role,
                password: &password,
                email_verified_at: laravel::now(),
            })
            .await?;
        }
    }

    Ok(())
}
