"""Claim-aligned evaluation for the locked supplier-document benchmark.

Inputs must be independently annotated claims, not owner-reviewed catalog rows.
This module does not run inference and never infers missing gold labels.
"""
from collections import Counter
from dataclasses import dataclass
from typing import Mapping
import unicodedata

SUPPORTED = "SUPPORTED"
UNSUPPORTED = "UNSUPPORTED"
ABSTAIN = "ABSTAIN"
VALID_GOLD = {SUPPORTED, UNSUPPORTED}
VALID_PRED = VALID_GOLD | {ABSTAIN}


@dataclass(frozen=True)
class GoldClaim:
    claim_id: str
    document_sha256: str
    field_name: str
    context: str
    value: str
    decision: str


def exact_value(value: str) -> str:
    """Preserve case, punctuation, units and leading zeros; normalize whitespace."""
    return " ".join(unicodedata.normalize("NFC", value).split())


def evaluate_claims(gold: list[GoldClaim], predictions: Mapping[str, str]) -> dict:
    """Score every frozen claim; a missing prediction is an explicit abstention."""
    if not gold:
        raise ValueError("Locked gold claims are required")
    ids = [item.claim_id for item in gold]
    if any(not key.strip() for key in ids) or len(set(ids)) != len(ids):
        raise ValueError("Gold claim identifiers must be nonempty and unique")
    if any(item.decision not in VALID_GOLD for item in gold):
        raise ValueError("Gold decisions must be independently resolved")
    if any(len(item.document_sha256) != 64 or any(c not in "0123456789abcdefABCDEF" for c in item.document_sha256) for item in gold):
        raise ValueError("Every gold claim must identify its source SHA-256")
    if set(predictions) - set(ids):
        raise ValueError("Unexpected prediction IDs outside the frozen benchmark")
    if any(value not in VALID_PRED for value in predictions.values()):
        raise ValueError("Invalid prediction decision")
    counts = Counter((item.decision, predictions.get(item.claim_id, ABSTAIN)) for item in gold)
    positives = sum(item.decision == SUPPORTED for item in gold)
    negatives = len(gold) - positives
    tp = counts[SUPPORTED, SUPPORTED]
    fp = counts[UNSUPPORTED, SUPPORTED]
    tn = counts[UNSUPPORTED, UNSUPPORTED]
    abstained = sum(counts[decision, ABSTAIN] for decision in VALID_GOLD)
    return {
        "claims": len(gold), "documents": len({item.document_sha256.lower() for item in gold}),
        "supported_gold": positives, "unsupported_gold": negatives,
        "false_acceptances": fp, "true_acceptances": tp, "true_rejections": tn,
        "false_acceptance_rate": fp / negatives if negatives else None,
        "supported_claim_recall": tp / positives if positives else None,
        "acceptance_precision": tp / (tp + fp) if tp + fp else None,
        "abstention_rate": abstained / len(gold),
        "coverage": (len(gold) - abstained) / len(gold),
        "accuracy_including_abstentions": (tp + tn) / len(gold),
        "missing_predictions": len(set(ids) - set(predictions)),
        "confusion_matrix": {
            decision: {pred: counts[decision, pred] for pred in (SUPPORTED, UNSUPPORTED, ABSTAIN)}
            for decision in (SUPPORTED, UNSUPPORTED)
        },
    }


def compare_methods(gold: list[GoldClaim], methods: Mapping[str, Mapping[str, str]]) -> dict:
    """Use one identical gold benchmark for all three experimental arms."""
    if set(methods) != {"C1", "C2", "C3"}:
        raise ValueError("All three experimental arms C1, C2 and C3 are required")
    return {method: evaluate_claims(gold, methods[method]) for method in ("C1", "C2", "C3")}
