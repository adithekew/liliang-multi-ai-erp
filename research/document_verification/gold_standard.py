"""Independent Technical labels and leakage-safe group splits for the gold set."""
from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
import random
from typing import Mapping

from .evaluation import canonical_value


class AgreementStatus(StrEnum):
    AGREED = "AGREED"
    PENDING_ADJUDICATION = "PENDING_ADJUDICATION"
    ADJUDICATED = "ADJUDICATED"


@dataclass(frozen=True, slots=True)
class ReviewerFieldLabel:
    document_sha256: str
    split_group_id: str
    field_supported: str
    value: str
    verbatim_value: str
    page_or_section: str
    reviewer_code: str
    review_round: str
    context: str | None = None


@dataclass(frozen=True, slots=True)
class GoldFieldLabel:
    document_sha256: str
    split_group_id: str
    field_supported: str
    gold_value: str
    verbatim_value: str
    page_or_section: str
    context: str | None
    agreement_status: AgreementStatus
    reviewer_codes: tuple[str, ...]
    adjudicator_code: str | None = None


def _validate_label(label: ReviewerFieldLabel) -> None:
    if len(label.document_sha256) != 64 or any(
        character not in "0123456789abcdefABCDEF" for character in label.document_sha256
    ):
        raise ValueError("document_sha256 must be a 64-character hexadecimal SHA-256")
    required = (
        label.split_group_id,
        label.field_supported,
        label.value,
        label.verbatim_value,
        label.page_or_section,
        label.reviewer_code,
        label.review_round,
    )
    if any(not item or not item.strip() for item in required):
        raise ValueError("gold labels require group, field, value, quotation, locator, reviewer and round")


def compare_independent_labels(
    first: ReviewerFieldLabel,
    second: ReviewerFieldLabel,
) -> AgreementStatus:
    """Compare two blind labels for the same document field and context."""
    _validate_label(first)
    _validate_label(second)
    if first.reviewer_code == second.reviewer_code:
        raise ValueError("Independent labels must come from two different reviewers")
    if (
        first.document_sha256.lower() != second.document_sha256.lower()
        or first.split_group_id != second.split_group_id
        or first.field_supported != second.field_supported
        or canonical_value(first.context) != canonical_value(second.context)
        or first.review_round != second.review_round
    ):
        raise ValueError(
            "Reviewer labels must refer to the same document, group, field, context and review round"
        )
    if (
        canonical_value(first.value) == canonical_value(second.value)
        and canonical_value(first.verbatim_value) == canonical_value(second.verbatim_value)
        and first.page_or_section == second.page_or_section
    ):
        return AgreementStatus.AGREED
    return AgreementStatus.PENDING_ADJUDICATION


def finalize_agreed_labels(
    first: ReviewerFieldLabel,
    second: ReviewerFieldLabel,
) -> GoldFieldLabel:
    """Finalize only an independently agreed pair; disagreements cannot auto-pass."""
    status = compare_independent_labels(first, second)
    if status != AgreementStatus.AGREED:
        raise ValueError("Disagreement requires an independent adjudicator")
    return GoldFieldLabel(
        document_sha256=first.document_sha256,
        split_group_id=first.split_group_id,
        field_supported=first.field_supported,
        gold_value=first.value,
        verbatim_value=first.verbatim_value,
        page_or_section=first.page_or_section,
        context=first.context,
        agreement_status=AgreementStatus.AGREED,
        reviewer_codes=tuple(sorted((first.reviewer_code, second.reviewer_code))),
    )


def adjudicate_labels(
    first: ReviewerFieldLabel,
    second: ReviewerFieldLabel,
    *,
    adjudicated_value: str,
    adjudicated_verbatim_value: str,
    adjudicated_page_or_section: str,
    adjudicator_code: str,
) -> GoldFieldLabel:
    """Resolve a disagreement with an explicit third-party Technical adjudicator."""
    status = compare_independent_labels(first, second)
    if status != AgreementStatus.PENDING_ADJUDICATION:
        raise ValueError("Adjudication is only used when the two reviewers disagree")
    if not adjudicator_code.strip() or adjudicator_code in {first.reviewer_code, second.reviewer_code}:
        raise ValueError("Adjudicator must be identified separately from both reviewers")
    if not all(
        item and item.strip()
        for item in (adjudicated_value, adjudicated_verbatim_value, adjudicated_page_or_section)
    ):
        raise ValueError("Adjudication requires a value, exact quotation and page/section locator")
    if canonical_value(adjudicated_value) not in canonical_value(adjudicated_verbatim_value):
        raise ValueError("Adjudicated value must be present in its verbatim source quotation")
    return GoldFieldLabel(
        document_sha256=first.document_sha256,
        split_group_id=first.split_group_id,
        field_supported=first.field_supported,
        gold_value=adjudicated_value,
        verbatim_value=adjudicated_verbatim_value,
        page_or_section=adjudicated_page_or_section,
        context=first.context,
        agreement_status=AgreementStatus.ADJUDICATED,
        reviewer_codes=tuple(sorted((first.reviewer_code, second.reviewer_code))),
        adjudicator_code=adjudicator_code,
    )


def split_documents_by_group(
    document_groups: Mapping[str, str],
    *,
    seed: int = 42,
    train_ratio: float = 0.70,
    development_ratio: float = 0.15,
    test_ratio: float = 0.15,
) -> dict[str, str]:
    """Assign documents by group so one supplier/template group never leaks.

    Group IDs should be pseudonymized stable IDs. A minimum of three distinct
    groups is required to populate train, development and locked_test splits.
    """
    ratios = (train_ratio, development_ratio, test_ratio)
    if any(ratio <= 0 for ratio in ratios) or abs(sum(ratios) - 1.0) > 1e-9:
        raise ValueError("split ratios must be positive and sum to 1.0")
    if not document_groups:
        raise ValueError("document_groups is empty")
    if any(not document_id.strip() or not group_id.strip() for document_id, group_id in document_groups.items()):
        raise ValueError("document and group identifiers must be non-empty")

    groups = sorted(set(document_groups.values()))
    if len(groups) < 3:
        raise ValueError("At least three independent groups are required for three-way splitting")

    shuffled = groups[:]
    random.Random(seed).shuffle(shuffled)
    exact_counts = [len(groups) * ratio for ratio in ratios]
    counts = [int(value) for value in exact_counts]
    remainder = len(groups) - sum(counts)
    fractional_order = sorted(
        range(3),
        key=lambda index: (exact_counts[index] - counts[index], -index),
        reverse=True,
    )
    for index in fractional_order[:remainder]:
        counts[index] += 1

    # Guarantee each split has a group by moving one from the largest split.
    for empty_index, count in enumerate(counts):
        if count == 0:
            donor = max(range(3), key=lambda index: counts[index])
            if counts[donor] <= 1:
                raise ValueError("Not enough independent groups for all three splits")
            counts[donor] -= 1
            counts[empty_index] = 1

    split_names = ("train", "development", "locked_test")
    assignments: dict[str, str] = {}
    cursor = 0
    group_split: dict[str, str] = {}
    for split_name, count in zip(split_names, counts):
        for group_id in shuffled[cursor : cursor + count]:
            group_split[group_id] = split_name
        cursor += count

    for document_id, group_id in document_groups.items():
        assignments[document_id] = group_split[group_id]

    # Defensive invariant: every document from one group has one split.
    seen: dict[str, str] = {}
    for document_id, group_id in document_groups.items():
        split = assignments[document_id]
        if group_id in seen and seen[group_id] != split:
            raise AssertionError("Group leakage detected")
        seen[group_id] = split
    return assignments
