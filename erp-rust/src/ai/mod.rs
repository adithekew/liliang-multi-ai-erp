mod matcher;

pub use matcher::{
    Candidate, CatalogItem, Explanation, Intent, METHOD, Requirement, interpret, normalized_tokens, product_form,
    query_intent, score_products,
};

/// The five synthetic flavors shown on the public landing preview. Company catalog rows never leave the app.
pub fn demo_catalog() -> Vec<CatalogItem> {
    [
        (
            1,
            "FLV-STRAW-01",
            "Strawberry Flavor",
            "Ripe sweet strawberry for dairy beverages",
            "dairy",
        ),
        (
            2,
            "FLV-VANI-02",
            "Vanilla Flavor",
            "Creamy vanilla for bakery and dairy",
            "bakery",
        ),
        (
            3,
            "FLV-MANG-03",
            "Mango Flavor",
            "Tropical mango for beverages",
            "beverage",
        ),
        (
            4,
            "FLV-CHOCO-04",
            "Chocolate Flavor",
            "Rich chocolate for dairy and bakery",
            "dairy",
        ),
        (
            5,
            "FLV-LEMON-05",
            "Lemon Flavor",
            "Citrus lemon for cold beverages",
            "beverage",
        ),
    ]
    .into_iter()
    .map(|(id, sku, name, description, application)| CatalogItem {
        id,
        sku: sku.to_owned(),
        name: name.to_owned(),
        description: description.to_owned(),
        application: application.to_owned(),
    })
    .collect()
}
