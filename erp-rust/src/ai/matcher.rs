//! Port of `research/catalog_matcher.py`: a conservative BM25 baseline with flavor,
//! form and application gates. Parity with the Python version is checked in
//! `tests/matcher.rs` against a fixture generated from the original code.

use std::collections::{BTreeSet, HashMap, HashSet};
use std::sync::LazyLock;

use serde::Serialize;
use unicode_normalization::UnicodeNormalization;

pub const METHOD: &str = "bm25-catalog-constraint-v0.3";

static ALIASES: LazyLock<HashMap<&'static str, &'static str>> = LazyLock::new(|| {
    HashMap::from([
        ("stoberi", "strawberry"),
        ("stroberi", "strawberry"),
        ("strawberi", "strawberry"),
        ("strowbery", "strawberry"),
        ("strawbery", "strawberry"),
        ("stroberry", "strawberry"),
        ("strawberri", "strawberry"),
        ("mangga", "mango"),
        ("coklat", "chocolate"),
        ("cokelat", "chocolate"),
        ("vanila", "vanilla"),
        ("vanili", "vanilla"),
        ("kelapa", "coconut"),
        ("durian", "durian"),
        ("leci", "lychee"),
        ("litchi", "lychee"),
        ("lecih", "lychee"),
        ("nanas", "pineapple"),
        ("pisang", "banana"),
        ("alpukat", "avocado"),
        ("anggur", "grape"),
        ("apel", "apple"),
        ("melon", "melon"),
        ("semangka", "watermelon"),
        ("kopi", "coffee"),
        ("teh", "tea"),
        ("matcha", "matcha"),
        ("pandan", "pandan"),
        ("karamel", "caramel"),
        ("kacang", "peanut"),
        ("jahe", "ginger"),
        ("markisa", "passionfruit"),
        ("sirsak", "soursop"),
        ("jambu", "guava"),
        ("mint", "mint"),
        ("peppermint", "mint"),
        ("milk", "milk"),
        ("susu", "milk"),
        ("yoghurt", "yogurt"),
        ("bubuk", "powder"),
        ("serbuk", "powder"),
        ("powders", "powder"),
        ("cair", "liquid"),
        ("cairan", "liquid"),
        ("roti", "bakery"),
        ("kue", "bakery"),
        ("cake", "bakery"),
        ("cakes", "bakery"),
        ("minuman", "beverage"),
        ("drink", "beverage"),
        ("drinks", "beverage"),
        ("jelly", "confectionery"),
        ("permen", "confectionery"),
        ("candy", "confectionery"),
        ("gurih", "savory"),
        ("makanan", "food"),
        ("rasa", "flavor"),
        ("perisa", "flavor"),
        ("flavour", "flavor"),
        ("untuk", "for"),
        ("butuh", "need"),
        ("membutuhkan", "need"),
        ("produksi", "production"),
        ("bentuk", "form"),
        ("dalam", "in"),
        ("yang", "which"),
        ("dengan", "with"),
        ("pada", "in"),
        ("produk", "product"),
        ("sedang", "currently"),
    ])
});

// Longest phrase first, matching the Python replacement order.
const PHRASES: [(&[&str], &str); 7] = [
    (&["white", "chocolate"], "whitechocolate"),
    (&["black", "currant"], "blackcurrant"),
    (&["passion", "fruit"], "passionfruit"),
    (&["dragon", "fruit"], "dragonfruit"),
    (&["jeruk", "nipis"], "lime"),
    (&["jeruk", "lemon"], "lemon"),
    (&["green", "tea"], "greentea"),
];

static FLAVORS: LazyLock<HashSet<&'static str>> = LazyLock::new(|| {
    HashSet::from([
        "strawberry",
        "lemon",
        "lime",
        "orange",
        "mango",
        "chocolate",
        "whitechocolate",
        "vanilla",
        "coconut",
        "durian",
        "lychee",
        "pineapple",
        "banana",
        "avocado",
        "grape",
        "apple",
        "melon",
        "watermelon",
        "coffee",
        "tea",
        "greentea",
        "matcha",
        "pandan",
        "caramel",
        "peanut",
        "ginger",
        "passionfruit",
        "soursop",
        "guava",
        "mint",
        "blueberry",
        "raspberry",
        "blackcurrant",
        "blackberry",
        "cherry",
        "peach",
        "apricot",
        "milk",
        "butter",
        "cheese",
        "yogurt",
        "almond",
        "hazelnut",
        "pistachio",
        "taro",
        "tiramisu",
        "mocha",
        "kiwi",
        "papaya",
        "tamarind",
        "jackfruit",
        "honey",
        "vanillin",
        "cream",
        "custard",
        "cinnamon",
        "chicken",
        "beef",
        "fish",
        "shrimp",
        "garlic",
        "onion",
        "wasabi",
        "lemongrass",
        "basil",
        "cucumber",
        "tomato",
        "tuna",
        "seafood",
    ])
});

const APPLICATIONS: [&str; 7] = [
    "bakery",
    "beverage",
    "dairy",
    "confectionery",
    "snack",
    "savory",
    "vape",
];
const FORMS: [&str; 5] = ["powder", "liquid", "paste", "emulsion", "oil"];
const TYPO_PREFIXES: [&str; 8] = ["str", "blu", "cho", "van", "pin", "man", "coc", "lem"];

static STOPWORDS: LazyLock<HashSet<&'static str>> = LazyLock::new(|| {
    HashSet::from([
        "flavor",
        "flavours",
        "flavour",
        "need",
        "for",
        "form",
        "in",
        "which",
        "with",
        "currently",
        "production",
        "product",
        "food",
        "artificial",
        "natural",
        "type",
        "applications",
        "application",
        "text",
        "catalog",
        "percentage",
        "of",
        "the",
        "a",
        "and",
        "is",
        "want",
        "looking",
        "requested",
        "flavouring",
        "rasa",
        "mixture",
        "bahan",
        "ingredient",
        "bahanbaku",
        "aku",
        "kami",
        "customer",
        "butuh",
        "manufacture",
        "technical",
        "company",
        "packing",
        "sku",
        "halal",
        "sertifikat",
        "dokumen",
        "document",
        "jika",
        "dipakai",
        "perlu",
        "mohon",
        "dapat",
        "please",
    ])
});

/// A catalog row as the matcher sees it. Missing text columns are empty strings.
#[derive(Debug, Clone)]
pub struct CatalogItem {
    pub id: i64,
    pub sku: String,
    pub name: String,
    pub description: String,
    pub application: String,
}

#[derive(Debug, Clone, PartialEq, Serialize)]
pub struct Intent {
    pub flavors: Vec<String>,
    pub applications: Vec<String>,
    pub forms: Vec<String>,
    pub keywords: Vec<String>,
    pub tokens: Vec<String>,
}

/// AI-01: the requirement attributes read from free text. Halal and regulatory status are never inferred.
#[derive(Debug, Clone, Serialize)]
pub struct Requirement {
    pub flavor: Option<String>,
    pub application: Option<String>,
    pub form: Option<String>,
    pub flavors: Vec<String>,
    pub applications: Vec<String>,
    pub forms: Vec<String>,
}

#[derive(Debug, Clone, Serialize)]
pub struct Candidate {
    pub product_id: i64,
    pub sku: String,
    pub name: String,
    pub rank: usize,
    pub score: f64,
    pub product_form: String,
    pub explanation: Explanation,
}

#[derive(Debug, Clone, Serialize)]
pub struct Explanation {
    pub matched_terms: Vec<String>,
    pub flavor_match: bool,
    pub application_match: bool,
    pub form_match: bool,
}

pub fn normalized_tokens(value: &str) -> Vec<String> {
    let folded = value.nfkc().collect::<String>().to_lowercase().replace('ß', "ss");
    let cleaned: String = folded
        .chars()
        .map(|c| {
            if c.is_ascii_lowercase() || c.is_ascii_digit() {
                c
            } else {
                ' '
            }
        })
        .collect();
    let raw: Vec<&str> = cleaned.split_whitespace().collect();

    let mut words = Vec::with_capacity(raw.len());
    let mut i = 0;
    'scan: while i < raw.len() {
        for (phrase, tag) in PHRASES {
            if raw[i..].starts_with(phrase) {
                words.push(tag);
                i += phrase.len();
                continue 'scan;
            }
        }
        words.push(raw[i]);
        i += 1;
    }

    words.into_iter().map(correct_token).collect()
}

fn correct_token(token: &str) -> String {
    let mapped = ALIASES.get(token).copied().unwrap_or(token);
    if mapped == token && token.len() >= 6 && TYPO_PREFIXES.contains(&&token[..3]) {
        let possible: Vec<&str> = FLAVORS
            .iter()
            .copied()
            .filter(|flavor| flavor.len() >= 6 && flavor[..3] == token[..3] && similarity(token, flavor) >= 0.83)
            .collect();
        if let [only] = possible[..] {
            return only.to_owned();
        }
    }
    mapped.to_owned()
}

/// `difflib.SequenceMatcher(None, a, b).ratio()` for short ASCII tokens (no autojunk below 200 items).
fn similarity(a: &str, b: &str) -> f64 {
    let (a, b) = (a.as_bytes(), b.as_bytes());
    let mut b2j: HashMap<u8, Vec<usize>> = HashMap::new();
    for (j, byte) in b.iter().enumerate() {
        b2j.entry(*byte).or_default().push(j);
    }

    let mut matched = 0;
    let mut queue = vec![(0, a.len(), 0, b.len())];
    while let Some((alo, ahi, blo, bhi)) = queue.pop() {
        let (i, j, k) = longest_match(a, &b2j, (alo, ahi), (blo, bhi));
        if k > 0 {
            matched += k;
            if alo < i && blo < j {
                queue.push((alo, i, blo, j));
            }
            if i + k < ahi && j + k < bhi {
                queue.push((i + k, ahi, j + k, bhi));
            }
        }
    }
    2.0 * matched as f64 / (a.len() + b.len()) as f64
}

fn longest_match(
    a: &[u8],
    b2j: &HashMap<u8, Vec<usize>>,
    (alo, ahi): (usize, usize),
    (blo, bhi): (usize, usize),
) -> (usize, usize, usize) {
    let (mut best_i, mut best_j, mut best_size) = (alo, blo, 0);
    let mut j2len: HashMap<usize, usize> = HashMap::new();
    for (i, byte) in a.iter().enumerate().take(ahi).skip(alo) {
        let mut next = HashMap::new();
        for &j in b2j.get(byte).map(Vec::as_slice).unwrap_or_default() {
            if j < blo {
                continue;
            }
            if j >= bhi {
                break;
            }
            let k = j.checked_sub(1).and_then(|prev| j2len.get(&prev)).copied().unwrap_or(0) + 1;
            next.insert(j, k);
            if k > best_size {
                (best_i, best_j, best_size) = (i + 1 - k, j + 1 - k, k);
            }
        }
        j2len = next;
    }
    (best_i, best_j, best_size)
}

pub fn query_intent(query: &str) -> Intent {
    let tokens = normalized_tokens(query);
    let has = |word: &str| tokens.iter().any(|t| t == word);

    let mut flavors: BTreeSet<String> = tokens
        .iter()
        .filter(|t| FLAVORS.contains(t.as_str()))
        .cloned()
        .collect();
    let mut applications: BTreeSet<String> = tokens
        .iter()
        .filter(|t| APPLICATIONS.contains(&t.as_str()))
        .cloned()
        .collect();
    // Milk or yogurt next to another flavor describes the target product, not the flavor.
    if (has("milk") || has("yogurt")) && flavors.iter().any(|f| f != "milk" && f != "yogurt") {
        flavors.remove("milk");
        flavors.remove("yogurt");
        applications.insert("dairy".to_owned());
    }
    let forms: BTreeSet<String> = tokens.iter().filter(|t| FORMS.contains(&t.as_str())).cloned().collect();
    let keywords: BTreeSet<String> = tokens
        .iter()
        .filter(|t| {
            !STOPWORDS.contains(t.as_str())
                && !APPLICATIONS.contains(&t.as_str())
                && !FORMS.contains(&t.as_str())
                && t.len() > 2
        })
        .cloned()
        .collect();

    Intent {
        flavors: flavors.into_iter().collect(),
        applications: applications.into_iter().collect(),
        forms: forms.into_iter().collect(),
        keywords: keywords.into_iter().collect(),
        tokens,
    }
}

pub fn interpret(text: &str) -> Requirement {
    let intent = query_intent(text);
    Requirement {
        flavor: intent.flavors.first().cloned(),
        application: intent.applications.first().cloned(),
        form: intent.forms.first().cloned(),
        flavors: intent.flavors,
        applications: intent.applications,
        forms: intent.forms,
    }
}

/// The structured supplier type ("type powder") wins over a form word in the product name.
pub fn product_form(name: &str, description: &str) -> Option<&'static str> {
    let description = normalized_tokens(description);
    let typed = description
        .windows(2)
        .filter(|pair| pair[0] == "type")
        .find_map(|pair| FORMS.iter().copied().find(|form| *form == pair[1]));
    if typed.is_some() {
        return typed;
    }
    let name = normalized_tokens(name);
    FORMS
        .iter()
        .copied()
        .find(|form| name.iter().any(|token| token == form))
}

fn product_applications(name: &str, application: &str) -> BTreeSet<String> {
    let application: HashSet<String> = normalized_tokens(application).into_iter().collect();
    let title: HashSet<String> = normalized_tokens(name).into_iter().collect();
    let vape = ["cigarette", "cigarettes", "vaping", "vape"]
        .iter()
        .any(|w| application.contains(*w))
        || ["vape", "vaping"].iter().any(|w| title.contains(*w));
    if vape {
        return BTreeSet::from(["vape".to_owned()]);
    }
    application
        .into_iter()
        .filter(|t| APPLICATIONS.contains(&t.as_str()))
        .collect()
}

struct Doc<'a> {
    item: &'a CatalogItem,
    name: Vec<String>,
    application: Vec<String>,
    description: Vec<String>,
    flavors: HashSet<String>,
    form: Option<&'static str>,
    applications: BTreeSet<String>,
}

/// AI-02: Top-5 lexical candidates. Abstains (returns nothing) instead of substituting another flavor.
pub fn score_products(query: &str, products: &[CatalogItem]) -> Vec<Candidate> {
    let intent = query_intent(query);
    let wanted_flavors: HashSet<&str> = intent.flavors.iter().map(String::as_str).collect();
    let wanted_apps: HashSet<&str> = intent.applications.iter().map(String::as_str).collect();
    let wanted_forms: HashSet<&str> = intent.forms.iter().map(String::as_str).collect();
    let keywords: HashSet<&str> = intent.keywords.iter().map(String::as_str).collect();

    let mut docs = Vec::new();
    for item in products {
        let name = normalized_tokens(&item.name);
        let flavors: HashSet<String> = name.iter().filter(|t| FLAVORS.contains(t.as_str())).cloned().collect();
        if !wanted_flavors.is_empty() && !flavors.iter().any(|f| wanted_flavors.contains(f.as_str())) {
            continue;
        }
        let form = product_form(&item.name, &item.description);
        if !wanted_forms.is_empty() && form.is_some_and(|f| !wanted_forms.contains(f)) {
            continue;
        }
        let applications = product_applications(&item.name, &item.application);
        let vape_only = applications.len() == 1 && applications.contains("vape");
        if !wanted_apps.is_empty() && vape_only && !wanted_apps.contains("vape") {
            continue;
        }
        if wanted_flavors.is_empty() && !name.iter().any(|t| keywords.contains(t.as_str())) {
            continue;
        }
        docs.push(Doc {
            item,
            application: normalized_tokens(&item.application),
            description: normalized_tokens(&item.description),
            name,
            flavors,
            form,
            applications,
        });
    }
    if docs.is_empty() {
        return Vec::new();
    }

    let terms: Vec<&str> = intent
        .tokens
        .iter()
        .map(String::as_str)
        .filter(|t| !STOPWORDS.contains(t) && !FORMS.contains(t))
        .collect();
    if terms.is_empty() {
        return Vec::new();
    }

    // Product names weigh three times as much as application text and catalog boilerplate.
    let term_docs: Vec<Vec<&str>> = docs
        .iter()
        .map(|doc| {
            let name = doc.name.iter().map(String::as_str);
            name.clone()
                .chain(name.clone())
                .chain(name)
                .chain(doc.application.iter().map(String::as_str))
                .chain(doc.description.iter().take(35).map(String::as_str))
                .collect()
        })
        .collect();
    let total = docs.len() as f64;
    let mut frequencies: HashMap<&str, usize> = HashMap::new();
    for doc in &term_docs {
        for word in doc.iter().copied().collect::<HashSet<_>>() {
            *frequencies.entry(word).or_default() += 1;
        }
    }
    let avgdl = (term_docs.iter().map(Vec::len).sum::<usize>() as f64 / total).max(1.0);
    let term_set: HashSet<&str> = terms.iter().copied().collect();

    let mut ranked = Vec::new();
    for (doc, term_doc) in docs.iter().zip(&term_docs) {
        let name_set: HashSet<&str> = doc.name.iter().map(String::as_str).collect();
        let title_overlap = keywords.iter().filter(|k| name_set.contains(*k)).count();
        let flavor_match = doc.flavors.iter().any(|f| wanted_flavors.contains(f.as_str()));
        let application_match = doc.applications.iter().any(|a| wanted_apps.contains(a.as_str()));
        let form_match = !wanted_forms.is_empty() && doc.form.is_some_and(|f| wanted_forms.contains(f));

        let mut score = bm25(&terms, term_doc, &frequencies, avgdl, total);
        if !wanted_flavors.is_empty() && flavor_match {
            score += 12.0;
        }
        score += 2.5 * title_overlap as f64;
        if form_match {
            score += 5.0;
        }
        if application_match {
            score += 3.0;
        } else if !wanted_apps.is_empty() && !doc.applications.is_empty() {
            score -= 2.5;
        }
        if score <= 0.0 {
            continue;
        }

        let mut matched_terms: Vec<String> = doc
            .name
            .iter()
            .chain(&doc.application)
            .chain(&doc.description)
            .filter(|t| term_set.contains(t.as_str()))
            .cloned()
            .collect::<BTreeSet<_>>()
            .into_iter()
            .collect();
        matched_terms.truncate(12);

        ranked.push(Candidate {
            product_id: doc.item.id,
            sku: doc.item.sku.clone(),
            name: doc.item.name.clone(),
            rank: 0,
            score: (score * 10_000.0).round() / 10_000.0,
            product_form: doc.form.unwrap_or("UNKNOWN").to_owned(),
            explanation: Explanation {
                matched_terms,
                flavor_match,
                application_match,
                form_match,
            },
        });
    }

    ranked.sort_by(|a, b| b.score.total_cmp(&a.score).then_with(|| a.sku.cmp(&b.sku)));
    ranked.truncate(5);
    for (index, candidate) in ranked.iter_mut().enumerate() {
        candidate.rank = index + 1;
    }
    ranked
}

fn bm25(terms: &[&str], document: &[&str], frequencies: &HashMap<&str, usize>, avgdl: f64, total: f64) -> f64 {
    let mut query_counts: Vec<(&str, usize)> = Vec::new();
    for term in terms {
        match query_counts.iter_mut().find(|(word, _)| word == term) {
            Some(entry) => entry.1 += 1,
            None => query_counts.push((term, 1)),
        }
    }
    let mut tf: HashMap<&str, usize> = HashMap::new();
    for word in document {
        *tf.entry(word).or_default() += 1;
    }
    let length = document.len() as f64;

    query_counts
        .into_iter()
        .filter_map(|(term, count)| {
            let f = *tf.get(term)? as f64;
            let n = frequencies.get(term).copied().unwrap_or(0) as f64;
            let idf = (1.0 + (total - n + 0.5) / (n + 0.5)).ln();
            Some(idf * (f * 2.2) / (f + 1.2 * (0.25 + 0.75 * length / avgdl)) * count.min(2) as f64)
        })
        .sum()
}
