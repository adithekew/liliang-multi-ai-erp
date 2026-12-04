use laravel::model::{Faker, IntoCreate, create, factory, model};
use laravel::time::Timestamp;

use crate::ai::CatalogItem;

#[model]
pub struct Product {
    pub id: i64,
    pub sku: String,
    pub name: String,
    pub description: Option<String>,
    pub profile: Option<String>,
    pub application: Option<String>,
    pub source_ref: String,
    pub created_at: Timestamp,
    pub updated_at: Timestamp,
}

impl Product {
    pub fn catalog_item(&self) -> CatalogItem {
        CatalogItem {
            id: self.id,
            sku: self.sku.clone(),
            name: self.name.clone(),
            description: self.description.clone().unwrap_or_default(),
            application: self.application.clone().unwrap_or_default(),
        }
    }

    pub fn form(&self) -> &'static str {
        crate::ai::product_form(&self.name, self.description.as_deref().unwrap_or_default()).unwrap_or("UNKNOWN")
    }
}

#[factory(Product)]
pub struct ProductFactory;

impl ProductFactory {
    fn definition(fake: &mut Faker) -> impl IntoCreate<Product> {
        create!(Product {
            sku: format!("FLV-TEST-{}", fake.unique().alphanumeric(8).to_uppercase()),
            name: "Strawberry Flavor",
            description: "Ripe sweet strawberry for dairy beverages",
            profile: "strawberry",
            application: "dairy",
            source_ref: "TEST",
        })
    }
}
