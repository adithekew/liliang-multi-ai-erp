"""Generate the AI-01/AI-02 parity fixture from the original Python matcher.

Run from the repository root with the Python venv:
    .venv/Scripts/python erp-rust/tests/fixtures/generate_matcher_parity.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from research.catalog_matcher import normalized_tokens, query_intent, score_products  # noqa: E402

PRODUCTS = [
    {"id": 1, "sku": "FLV-STRAW-01", "name": "Strawberry Flavor", "description": "Ripe sweet strawberry for dairy beverages", "profile": "strawberry", "application": "dairy"},
    {"id": 2, "sku": "FLV-VANI-02", "name": "Vanilla Flavor", "description": "Creamy vanilla for bakery and dairy", "profile": "vanilla", "application": "bakery"},
    {"id": 3, "sku": "FLV-MANG-03", "name": "Mango Flavor", "description": "Tropical mango for beverages", "profile": "mango", "application": "beverage"},
    {"id": 4, "sku": "FLV-CHOCO-04", "name": "Chocolate Flavor", "description": "Rich chocolate for dairy and bakery", "profile": "chocolate", "application": "dairy"},
    {"id": 5, "sku": "FLV-LEMON-05", "name": "Lemon Flavor", "description": "Citrus lemon for cold beverages", "profile": "lemon", "application": "beverage"},
    {"id": 6, "sku": "T-LEMON-PWD", "name": "Lemon Powder Flavor", "description": "Product type powder for beverage drinks", "profile": "lemon", "application": "beverage"},
    {"id": 7, "sku": "T-LEMON-LIQ", "name": "Lemon Flavor", "description": "Type liquid for bakery", "profile": "lemon", "application": "bakery"},
    {"id": 8, "sku": "T-STRAW-VAPE", "name": "Strawberry Ice", "description": "Cooling strawberry", "profile": "strawberry", "application": "e-cigarettes vaping"},
    {"id": 9, "sku": "T-COCO-PASTE", "name": "Coconut Flavor", "description": "Type paste for dairy dessert", "profile": "coconut", "application": "dairy"},
    {"id": 10, "sku": "T-MILK", "name": "Milk Flavor", "description": "Fresh milk note", "profile": "milk", "application": "dairy"},
    {"id": 11, "sku": "T-GREENTEA", "name": "Green Tea Flavor", "description": "Japanese green tea", "profile": "tea", "application": "beverage"},
]

QUERIES = [
    "Butuh strawberry flavor untuk minuman susu dairy",
    "Butuh mango flavor untuk beverage",
    "Butuh vanilla flavor untuk bakery",
    "Butuh lemon powder untuk minuman; verifikasi bentuk",
    "Butuh raspberry flavor untuk minuman",
    "Butuh Rasa Susu Strowbery",
    "strawberry flavor untuk minuman susu dairy",
    "rasa lemon serbuk untuk produksi roti",
    "butuh rasa mangga minuman",
    "rasa kelapa untuk minuman",
    "Butuh rasa susu",
    "green tea untuk minuman",
    "vanila bakery",
    "lemon cair untuk roti",
    "strawberry untuk vape",
    "STROBERI Yoghurt!!",
    "flavor",
    "",
]

TOKENS = ["strowbery", "stroberry", "vanillla", "chocolat", "lemmon", "mangoo", "pineaple", "coconat", "Crème brûlée", "jeruk nipis"]


def main():
    cases = []
    for q in QUERIES:
        intent = query_intent(q)
        ranked = score_products(q, PRODUCTS)
        cases.append({
            "query": q,
            "intent": {k: intent[k] for k in ("flavors", "applications", "forms", "keywords", "tokens")},
            "candidates": [{"sku": r["sku"], "rank": r["rank"], "score": r["score"], "product_form": r["product_form"]} for r in ranked],
        })
    fixture = {
        "generated_by": "research/catalog_matcher.py",
        "products": PRODUCTS,
        "tokens": [{"input": t, "normalized": normalized_tokens(t)} for t in TOKENS],
        "cases": cases,
    }
    out = Path(__file__).with_name("matcher_parity.json")
    out.write_text(json.dumps(fixture, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {out} with {len(cases)} cases")


if __name__ == "__main__":
    main()
