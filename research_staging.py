"""Fail-closed entry point for separately provisioned research staging."""
import os
from urllib.parse import urlsplit
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse

def configured(env):
    uri = urlsplit(env.get("DATABASE_URL", ""))
    return (
        env.get("APP_ENV") == "research-staging"
        and env.get("ENABLE_SUPPLIER_DOCUMENT_RESEARCH", "").lower() == "true"
        and uri.scheme in ("postgresql", "postgres")
        and uri.hostname is not None
        and uri.path == "/liliang_supplier_research"
        and bool(env.get("ADMIN_EMAIL", "").strip())
        and len(env.get("ADMIN_PASSWORD", "")) >= 12
        and len(env.get("SECRET_KEY", "")) >= 32
    )

def build_app():
    if configured(os.environ):
        from app import app as erp
        return erp
    setup = FastAPI(title="Supplier research staging setup", docs_url=None,
                    redoc_url=None, openapi_url=None)

    @setup.get("/healthz")
    def health():
        return {"status":"setup_required","ready":False}

    @setup.get("/readyz")
    def ready():
        return JSONResponse({"ready":False,"status":"setup_required"},status_code=503)

    @setup.get("/")
    @setup.get("/research/supplier-documents")
    def setup_page():
        return HTMLResponse(
            '<!doctype html><html lang="id"><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>Liliang Research Staging</title>'
            '<body style="font:16px system-ui;background:#f4f7fc;color:#17304f;margin:0;padding:8vw">'
            '<main style="max-width:720px;margin:auto;background:white;padding:32px;border-radius:16px">'
            '<small>PT LILIANG | RESEARCH STAGING</small>'
            '<h1>Supplier Document Center</h1><p>Konfigurasi administrator dan database belum lengkap.</p>'
            '<p>Administrator harus menyelesaikan konfigurasi melalui dashboard hosting. '
            'Tidak ada data perusahaan atau API ERP yang tersedia pada halaman ini.</p>'
            '</main></body></html>',status_code=503,headers={"Cache-Control":"no-store"})
    return setup

app = build_app()
