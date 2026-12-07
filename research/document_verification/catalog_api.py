"""Opt-in research API for private, non-persistent catalog review previews."""
from fastapi import Depends, HTTPException, Response
from pydantic import BaseModel, Field
from .catalog_parser import parse_catalog
from .owner_review import record_owner_review


class CatalogPreviewRequest(BaseModel):
    source_text: str = Field(min_length=1, max_length=500_000)


class OwnerReviewRequest(CatalogPreviewRequest):
    source_sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    row_count: int = Field(gt=0, le=10_000)
    owner_attestation: str = Field(min_length=10, max_length=1000)


def mount_catalog_review(app, permit):
    @app.post("/v1/research/supplier-documents/catalog-preview")
    def preview(data: CatalogPreviewRequest, response: Response,
                user=Depends(permit("admin", "technical", "manager"))):
        response.headers["Cache-Control"] = "no-store"
        return parse_catalog(data.source_text.encode("utf-8"))

    @app.post("/v1/research/supplier-documents/owner-review-preview")
    def owner_preview(data: OwnerReviewRequest, response: Response,
                      user=Depends(permit("admin", "manager"))):
        response.headers["Cache-Control"] = "no-store"
        parsed = parse_catalog(data.source_text.encode("utf-8"))
        try:
            return record_owner_review(
                parsed, expected_sha256=data.source_sha256,
                expected_row_count=data.row_count, actor_ref=str(user["id"]),
                attestation=data.owner_attestation)
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc
