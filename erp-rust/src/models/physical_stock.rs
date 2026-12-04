use laravel::model::model;
use laravel::numeric::Decimal;
use laravel::time::Timestamp;

/// User-confirmed on-hand stock, counted in packages (Powder 300 g, Paste 200 ml, Liquid 500 ml).
#[model]
pub struct PhysicalStock {
    pub id: i64,
    pub product_id: i64,
    pub product_type: String,
    pub qty_packages: Decimal,
    pub package_uom: String,
    pub package_content: Option<Decimal>,
    pub content_uom: Option<String>,
    pub dispatch_uom_status: String,
    pub confirmation_status: String,
    pub source_sha256: String,
    pub confirmed_at: Option<Timestamp>,
    pub created_at: Timestamp,
    pub updated_at: Timestamp,
}
