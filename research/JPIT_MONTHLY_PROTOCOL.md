# JUSTINDO monthly sales forecasting pilot

Research title: Comparative Evaluation of Statistical and Machine Learning Models for ERP-Based Demand Forecasting and Inventory Decision Support.

## Scope
This is a research-only monthly engine, separate from the existing weekly AI-04 pipeline. It evaluates recorded sales, not independently verified unconstrained demand. Do not redistribute company files, customer details, trained parameters or SKU-level results in this public repository.

## Inputs and execution
Prepare an authorized private CSV with columns sku,month,qty_kg,month_complete,source_status. Month is YYYY-MM; source_status is COMPANY_ATTESTED or FINANCE_VERIFIED. Mark complete months only after documentary reconciliation. Never convert monthly totals into invented weekly transactions. A zero must be independently justified, not inferred from absence of a row. Select the SKU cohort based on the initial training period only, and provide a complete balanced panel. Resolve units, returns, order duplicates, ambiguous product codes and the disputed June period before treating the results as verified.

Run from repository root:
```sh
python -m research.monthly_forecast --monthly-csv /private/monthly.csv --output /private/new_report.json --initial 8
python -m unittest discover -s tests -p 'test_monthly_forecast.py'
python -m unittest discover -s tests -p 'test_inventory_decision.py'
```

The first eight months are the initial training window, with at least four subsequent months for expanding-window one-step testing. Naive, MA4, SES (alpha 0.3), and normalized AR(4) Ridge (lambda 0.05, unpenalized intercept) are compared at common origins. Pooled Ridge is a post-hoc diagnostic only. Metrics are MAE, RMSE, wMAPE and signed bias (prediction minus actual); undefined percentage metrics return null. Previous exploratory results using provisional zero assumptions are not automatically equivalent to this strict completeness gate.

## Inventory decision support
The pure calculator estimates an order-up-to target using demand over the review plus lead-time period, independently determined safety stock, stock on hand, confirmed inbound, backorders, pack size and minimum order. No automatic purchase or stock write. Do not estimate actual savings, fill rate, or stockout reduction without reconciled inventory movements and procurement/cost records.

## Release gates
1. Code review and CI; synthetic constants in tests are software fixtures only.
2. Reconcile real monthly data and freeze cohort; record private provenance and approvals.
3. Reproduce experiments privately and report limitations, including small sample size and missing independent holdout.
4. Add authenticated dashboard and staging UAT only after review.
5. Production and manuscript require separate acceptance; no automatic deployment.

## Publication target
JUSTINDO (SINTA 3), University of Muhammadiyah Jember. Manuscript language: English, IEEE citations using the applicable 2027 author template. The former JPIT target is superseded. The legacy branch and protocol filename are retained for traceability. Confirm the current author guidelines before submission. Research results remain exploratory until independently reviewed.

## Reproducibility and history (API preview)
The backtest API returns a version, engine-source digest, canonical normalized input digest, configuration digest and result digest. The result digest is calculated over the original backtest report before provenance, timestamp and persistence fields are appended. These are integrity fingerprints, not independent proof of source authenticity. Archive the exact input and exported report in an authorized private research folder; do not commit them.

Aggregate database history is disabled by default. Enable MONTHLY_HISTORY_ENABLED=1 only in an authorized isolated environment with an approved retention policy and suitable private database. Admin and Manager may explicitly opt in to save each run with a non-PII document-register reference. The table stores aggregate metrics, configuration, fingerprints, actor ID and timestamp, not raw SKU observations or individual predictions. Technical may run previews without saving. The separate history endpoint returns the latest 100 rows to Admin and Manager. No model weights are persisted or deployed. A stored run records an experiment, not an approved model.

Staging must not reuse the shared company database or credentials. Use a separate environment; do not enter private sales data until data handling is approved. The public repository contains code and test fixtures only. Keep the legacy filename and branch to preserve traceability.
