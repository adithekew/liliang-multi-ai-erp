# JUSTINDO AI-04: staging and acceptance checklist

## Verified development checkpoint
Commit tested: ad10d5bb35da8bd107110a1901a8a00fd28f8901.
- [ERP Pilot CI](https://github.com/adithekew/liliang-multi-ai-erp/actions/runs/48026711039): 93 automated tests, OK, including general PostgreSQL smoke.
- [Monthly Research Integration](https://github.com/adithekew/liliang-multi-ai-erp/actions/runs/48026711237): SQLite and PostgreSQL mounted API tests passed, using real application login and five roles; standalone dashboard JavaScript syntax passed.
- These are engineering checks using disposable fixtures, not company-data validation, browser UAT, or operational effectiveness evidence.

## Isolated staging setup
Create a separate Render web service (Free, Singapore if available), repository adithekew/liliang-multi-ai-erp, branch research/jpit-ai04-monthly, Python runtime, build command `pip install -r requirements.txt`, start command `uvicorn app:app --host 0.0.0.0 --port $PORT`. Disable automatic deployment until reviewed. Set health check to /healthz. Configure APP_ENV=pilot, PYTHON_VERSION=3.12.7, a dedicated ADMIN_EMAIL, a strong unique ADMIN_PASSWORD, a unique SECRET_KEY (at least 32 characters), and DATABASE_PATH=/tmp/liliang-demand-staging.db through the Render environment UI. Never share credentials in repository or chat. Do not reuse the existing ERP or supplier staging database. SQLite is disposable; MONTHLY_HISTORY_ENABLED stays 0 until private storage and retention are approved. Do not upload actual sales to public-facing staging unless data handling is authorized. Start with explicitly labeled software test fixtures only. No paid resources required for this preliminary setup.

## Acceptance evidence (not yet executed by business users)
Record tester role, date/time, deployed commit, browser, result, issue reference and redacted screenshot. Never record a JWT, password, customer identifier, confidential sales row or live stock figure.
| ID | Role | Test | Acceptance |
|---|---|---|---|
| U01 | Admin | Login, open AI-04 and navigate to Monthly Research Lab | Correct session and page |
| U02 | Manager | Upload approved complete test panel | Five models, common test origins, displayed metrics |
| U03 | Technical | Run preview and export JSON | Provenance and predictions visible; no history save |
| U04 | Sales | Attempt research API directly | 403, no confidential response |
| U05 | Gudang | Enter inventory parameters | Order suggestion only; no stock or PO change |
| U06 | Admin | Submit incomplete or duplicate panel | 422, no silent imputation |
| U07 | Admin | Submit explicit zero without verification | 422 |
| U08 | Manager | Enable history only on authorized isolated database; save with source reference | Aggregate record and audit event, no raw sales or predictions |
| U09 | Admin | Logout and retry API | 401 |
| U10 | All authorized roles | Check desktop and mobile layout | Readable, no overflow preventing operation |
| U11 | Manager | Verify history disabled by default | No accidental persistence |
| U12 | Admin | Check /healthz and /readyz and deployment commit | Healthy isolated staging |

## Research release gates
Do not treat automated tests as UAT. Independently reconcile June, units, SKU identity, returns and duplicate candidates. Missing sales are not confirmed zero demand. Preserve the original private dataset and experiment manifest; four-SKU monthly results are exploratory, D1 is a post-hoc diagnostic. Report inventory decision support as a functional calculator only until real inventory movement and costs are available. Do not merge or deploy to the existing ERP until authorized review.
