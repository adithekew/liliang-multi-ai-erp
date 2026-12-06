"""Reproducible metrics for supplier-document extraction and validation."""
from __future__ import annotations

from math import ceil
from statistics import mean, median
from typing import Mapping, Sequence
import unicodedata

from .schema import CandidateFinding, ExtractedField


def canonical_value(value: object) -> str:
    """Normalize Unicode and whitespace only; preserve units and comparators."""
    if value is None:
        return ""
    normalized = unicodedata.normalize("NFKC", str(value)).casefold()
    return " ".join(normalized.split())


def evaluate_field_extraction(
    predictions: Sequence[Mapping[str, object]],
    references: Sequence[Mapping[str, object]],
) -> dict[str, float | int]:
    """Compute micro field Precision/Recall/F1 and document exact-match accuracy.

    A wrong non-empty value contributes one FP and one FN. Missing values
    contribute FN; unsupported extra values contribute FP. Each pair of
    mappings represents the same document and the sequences must be aligned.
    """
    if len(predictions) != len(references):
        raise ValueError("predictions and references must contain the same documents")

    true_positive = false_positive = false_negative = 0
    exact_documents = 0
    total_fields = 0

    for predicted, reference in zip(predictions, references):
        keys = set(predicted) | set(reference)
        document_exact = True
        for key in keys:
            pred_value = canonical_value(predicted.get(key))
            gold_value = canonical_value(reference.get(key))
            if not pred_value and not gold_value:
                continue
            total_fields += 1
            if pred_value and gold_value and pred_value == gold_value:
                true_positive += 1
            else:
                document_exact = False
                if pred_value:
                    false_positive += 1
                if gold_value:
                    false_negative += 1
        if document_exact:
            exact_documents += 1

    precision = true_positive / (true_positive + false_positive) if true_positive + false_positive else 0.0
    recall = true_positive / (true_positive + false_negative) if true_positive + false_negative else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    exact_match = exact_documents / len(references) if references else 0.0

    return {
        "documents": len(references),
        "nonempty_field_comparisons": total_fields,
        "true_positive": true_positive,
        "false_positive": false_positive,
        "false_negative": false_negative,
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "document_exact_match_accuracy": exact_match,
    }


def false_acceptance_rate(
    predictions: Sequence[CandidateFinding],
    references: Sequence[CandidateFinding],
) -> dict[str, float | int]:
    """Measure unsupported gold findings incorrectly marked as supported.

    All gold findings other than SUPPORTED_CANDIDATE count as not supported.
    The function measures a candidate AI finding, never an official Technical
    decision.
    """
    if len(predictions) != len(references):
        raise ValueError("predictions and references must have the same length")

    not_supported = sum(gold != CandidateFinding.SUPPORTED_CANDIDATE for gold in references)
    false_acceptances = sum(
        pred == CandidateFinding.SUPPORTED_CANDIDATE
        and gold != CandidateFinding.SUPPORTED_CANDIDATE
        for pred, gold in zip(predictions, references)
    )
    return {
        "false_acceptances": false_acceptances,
        "not_supported_references": not_supported,
        "false_acceptance_rate": false_acceptances / not_supported if not_supported else 0.0,
    }


def evidence_locator_completeness(fields: Sequence[ExtractedField]) -> dict[str, float | int]:
    """Measure fields carrying both a page/section locator and verbatim quote."""
    total = len(fields)
    traceable = sum(item.has_traceable_evidence for item in fields)
    return {
        "fields": total,
        "traceable_fields": traceable,
        "locator_completeness": traceable / total if total else 0.0,
    }


def human_evidence_support_rate(human_supported: Sequence[bool]) -> dict[str, float | int]:
    """Calculate support rate only from human-adjudicated evidence labels."""
    total = len(human_supported)
    supported = sum(bool(value) for value in human_supported)
    return {
        "human_reviewed_claims": total,
        "human_supported_claims": supported,
        "evidence_support_rate": supported / total if total else 0.0,
    }


def summarize_latency_ms(samples: Sequence[float]) -> dict[str, float | int]:
    """Return mean, median, and nearest-rank P95 latency in milliseconds."""
    values = sorted(float(value) for value in samples)
    if not values:
        return {"n": 0, "mean_ms": 0.0, "median_ms": 0.0, "p95_ms": 0.0}
    p95_index = max(0, ceil(0.95 * len(values)) - 1)
    return {
        "n": len(values),
        "mean_ms": mean(values),
        "median_ms": median(values),
        "p95_ms": values[p95_index],
    }
