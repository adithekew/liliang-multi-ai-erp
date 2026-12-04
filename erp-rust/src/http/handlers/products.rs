use laravel::auth::Authenticated;
use laravel::inertia::{self, Page, props};
use laravel::prelude::*;
use serde_json::{Value, json};

use crate::models::{PhysicalStock, Product, User};

#[laravel::query]
pub struct CatalogFilters {
    pub q: Option<String>,
}

pub async fn index(_user: Authenticated<User>, Query(filters): Query<CatalogFilters>) -> laravel::Result<Page> {
    let q = filters.q.unwrap_or_default().trim().to_owned();
    let needle = q.to_lowercase();
    let catalog = Product::query().order_by(Product::sku).get().await?;
    let total = catalog.len();

    let shown: Vec<&Product> = catalog
        .iter()
        .filter(|p| {
            needle.is_empty()
                || p.sku.to_lowercase().contains(&needle)
                || p.name.to_lowercase().contains(&needle)
                || p.application
                    .as_deref()
                    .unwrap_or_default()
                    .to_lowercase()
                    .contains(&needle)
        })
        .take(200)
        .collect();
    let stocks = PhysicalStock::query()
        .filter(PhysicalStock::product_id.is_in(shown.iter().map(|p| p.id)))
        .get()
        .await?;

    let products: Vec<Value> = shown
        .iter()
        .map(|p| {
            let stock = stocks.iter().find(|s| s.product_id == p.id);
            json!({
                "id": p.id,
                "sku": p.sku,
                "name": p.name,
                "profile": p.profile,
                "application": p.application,
                "form": p.form(),
                "source_ref": p.source_ref,
                "stock": stock.map(|s| json!({
                    "packages": s.qty_packages.to_string(),
                    "uom": s.package_uom,
                    "status": s.confirmation_status,
                })),
            })
        })
        .collect();

    Ok(inertia::render("Katalog", props! { products, total, q }))
}
