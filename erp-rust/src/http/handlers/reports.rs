use laravel::auth::Authenticated;
use laravel::inertia::{self, Page, props};
use serde_json::{Value, json};

use crate::models::{Role, User};

use Role::{Admin, Gudang, Manager, Sales, Technical};

const REPORTS: [(&str, &str, &[Role]); 14] = [
    ("inquiries", "Inquiry", &[Admin, Sales, Technical, Manager]),
    ("matching", "Matching BM25", &[Admin, Sales, Technical, Manager]),
    ("technical_reviews", "Review Technical", &[Admin, Technical, Manager]),
    ("manager_decisions", "Keputusan Manager", &[Admin, Manager]),
    ("stock_movements", "Pergerakan stok", &[Admin, Gudang, Manager]),
    ("wms_demo", "WMS UAT", &[Admin, Gudang, Manager]),
    ("catalog", "Katalog produk", &[Admin, Sales, Technical, Manager, Gudang]),
    ("audit", "Jejak audit", &[Admin]),
    ("ai_requirement", "AI-01 Kebutuhan", &[Admin, Sales, Technical, Manager]),
    ("ai_hybrid", "AI-02 Lab hybrid", &[Admin, Sales, Technical, Manager]),
    ("ai_bundling", "AI-03 Bundling", &[Admin, Sales, Manager]),
    ("ai_forecast", "AI-04 Forecast", &[Admin, Sales, Manager, Gudang]),
    ("ai_research", "AI-02 Bukti riset", &[Admin, Technical, Manager]),
    ("ai_sales_facts", "Impor data penjualan", &[Admin]),
];

pub async fn index(user: Authenticated<User>) -> Page {
    let reports: Vec<Value> = REPORTS
        .iter()
        .filter(|(_, _, roles)| roles.contains(&user.role))
        .map(|(id, title, _)| json!({ "id": id, "title": title, "group": if id.starts_with("ai_") { "AI" } else { "Operasional" } }))
        .collect();

    inertia::render("Laporan", props! { reports })
}
