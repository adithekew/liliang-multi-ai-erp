"""Conservative heuristic classification of supplier document types."""
from __future__ import annotations

from dataclasses import dataclass
import re

from .schema import EvidenceType


# Phrases are deliberately specific. A low score or ambiguous tie abstains.
TYPE_CUES: dict[EvidenceType, tuple[tuple[str, int], ...]] = {
    EvidenceType.TDS: (
        ("technical data sheet", 5),
        ("product data sheet", 4),
        ("technical specification", 3),
        ("physical properties", 2),
        ("typical properties", 2),
        ("product specification", 2),
    ),
    EvidenceType.COA: (
        ("certificate of analysis", 5),
        ("certified of analysis", 4),
        ("analysis report", 3),
        ("date of analysis", 2),
        ("test result", 1),
        ("lot no", 1),
        ("batch no", 1),
    ),
    EvidenceType.SDS: (
        ("safety data sheet", 5),
        ("material safety data sheet", 5),
        ("lembar data keselamatan", 5),
        ("lembar data keselamatan bahan", 5),
        ("msds", 4),
        ("hazard identification", 2),
        ("identifikasi bahaya", 2),
        ("tindakan pertolongan pertama", 2),
        ("kontrol paparan", 2),
        ("informasi pengangkutan", 1),
        ("first-aid measures", 2),
        ("first aid measures", 2),
        ("handling and storage", 2),
        ("exposure controls", 2),
    ),
    EvidenceType.HALAL_CERT: (
        ("halal certificate", 5),
        ("sertifikat halal", 5),
        ("halal certification", 4),
    ),
    EvidenceType.ALLERGEN: (
        ("allergen declaration", 5),
        ("allergen statement", 4),
        ("allergen information", 3),
    ),
    EvidenceType.GMO: (
        ("gmo declaration", 5),
        ("non-gmo statement", 4),
        ("genetically modified organism", 3),
    ),
    EvidenceType.REGULATORY: (
        ("regulatory certificate", 4),
        ("certificate of conformity", 3),
        ("declaration of conformity", 3),
        ("regulatory compliance", 2),
    ),
    EvidenceType.OTHER: (),
}


@dataclass(frozen=True, slots=True)
class DocumentTypeClassification:
    evidence_type: EvidenceType | None
    scores: dict[str, int]
    margin: int
    reason: str
    abstained: bool


def classify_document_type(
    text: str,
    *,
    minimum_score: int = 2,
    minimum_margin: int = 1,
) -> DocumentTypeClassification:
    """Classify a document using phrase counts; never force a weak prediction."""
    if not text or not text.strip():
        return DocumentTypeClassification(
            evidence_type=None,
            scores={kind.value: 0 for kind in TYPE_CUES},
            margin=0,
            reason="No text was available for classification",
            abstained=True,
        )

    normalized = re.sub(r"\s+", " ", text.casefold())
    scores: dict[EvidenceType, int] = {}
    for evidence_type, cues in TYPE_CUES.items():
        score = 0
        for phrase, weight in cues:
            if phrase in normalized:
                score += weight
        scores[evidence_type] = score

    ordered = sorted(scores.items(), key=lambda item: (-item[1], item[0].value))
    best_type, best_score = ordered[0]
    second_score = ordered[1][1]
    margin = best_score - second_score

    if best_score < minimum_score:
        return DocumentTypeClassification(
            evidence_type=None,
            scores={key.value: value for key, value in scores.items()},
            margin=margin,
            reason="No document type reached the minimum heuristic score",
            abstained=True,
        )
    if margin < minimum_margin:
        return DocumentTypeClassification(
            evidence_type=None,
            scores={key.value: value for key, value in scores.items()},
            margin=margin,
            reason="Document type is ambiguous; human classification is required",
            abstained=True,
        )

    return DocumentTypeClassification(
        evidence_type=best_type,
        scores={key.value: value for key, value in scores.items()},
        margin=margin,
        reason=f"Highest heuristic score: {best_type.value} ({best_score})",
        abstained=False,
    )
