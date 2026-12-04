use app::ai::{self, CatalogItem};
use serde_json::Value;

fn fixture() -> Value {
    serde_json::from_str(include_str!("fixtures/matcher_parity.json")).expect("valid parity fixture")
}

fn strings(value: &Value) -> Vec<String> {
    value
        .as_array()
        .unwrap()
        .iter()
        .map(|v| v.as_str().unwrap().to_owned())
        .collect()
}

fn catalog(fixture: &Value) -> Vec<CatalogItem> {
    fixture["products"]
        .as_array()
        .unwrap()
        .iter()
        .map(|p| CatalogItem {
            id: p["id"].as_i64().unwrap(),
            sku: p["sku"].as_str().unwrap().to_owned(),
            name: p["name"].as_str().unwrap().to_owned(),
            description: p["description"].as_str().unwrap().to_owned(),
            application: p["application"].as_str().unwrap().to_owned(),
        })
        .collect()
}

#[test]
fn tokens_match_the_python_normalizer() {
    let fixture = fixture();
    for case in fixture["tokens"].as_array().unwrap() {
        let input = case["input"].as_str().unwrap();
        assert_eq!(
            ai::normalized_tokens(input),
            strings(&case["normalized"]),
            "tokens for {input:?}"
        );
    }
}

#[test]
fn intent_matches_the_python_reader() {
    let fixture = fixture();
    for case in fixture["cases"].as_array().unwrap() {
        let query = case["query"].as_str().unwrap();
        let intent = ai::query_intent(query);
        let expected = &case["intent"];
        assert_eq!(intent.flavors, strings(&expected["flavors"]), "flavors for {query:?}");
        assert_eq!(
            intent.applications,
            strings(&expected["applications"]),
            "applications for {query:?}"
        );
        assert_eq!(intent.forms, strings(&expected["forms"]), "forms for {query:?}");
        assert_eq!(
            intent.keywords,
            strings(&expected["keywords"]),
            "keywords for {query:?}"
        );
        assert_eq!(intent.tokens, strings(&expected["tokens"]), "tokens for {query:?}");
    }
}

#[test]
fn ranking_matches_the_python_baseline() {
    let fixture = fixture();
    let catalog = catalog(&fixture);
    for case in fixture["cases"].as_array().unwrap() {
        let query = case["query"].as_str().unwrap();
        let ranked = ai::score_products(query, &catalog);
        let expected = case["candidates"].as_array().unwrap();
        assert_eq!(ranked.len(), expected.len(), "candidate count for {query:?}");
        for (candidate, expected) in ranked.iter().zip(expected) {
            assert_eq!(candidate.sku, expected["sku"].as_str().unwrap(), "order for {query:?}");
            assert_eq!(
                candidate.rank as i64,
                expected["rank"].as_i64().unwrap(),
                "rank for {query:?}"
            );
            assert_eq!(
                candidate.product_form,
                expected["product_form"].as_str().unwrap(),
                "form for {query:?}"
            );
            let score = expected["score"].as_f64().unwrap();
            assert!(
                (candidate.score - score).abs() < 1e-3,
                "score for {query:?}: {} vs {score}",
                candidate.score
            );
        }
    }
}

#[test]
fn an_unknown_flavor_abstains_instead_of_substituting() {
    assert!(ai::score_products("Butuh raspberry flavor untuk minuman", &ai::demo_catalog()).is_empty());
}
