# Public benchmark annotation protocol v0.2 — 11 December 2026

The nine public document candidates remain discovery/pilot only. Three source pages were visually inspected for annotation design:
- TDS-01 (H.L. Agro): specification ranges, inequalities and units.
- COA-02 (PT Pancasakti): distinguish specification and measured result columns.
- SDS-01 (National Flavors): explicit unavailable properties must not be interpreted as numeric zero.

The original PDF bytes could not be downloaded from the assistant runtime. Do not invent hashes, OCR results, independent annotations or comparative metrics. A previously available unrelated 14-page SDS was used only for a local intake smoke test; all 14 pages had embedded text of at least 30 characters and duplicate/missing file detection passed. It is not part of the nine candidate corpus or PT Liliang data.

## Intake gates
1. Acquire original bytes under permitted conditions; record URL, retrieval timestamp, SHA-256 and page count. Review versions, rights and duplicates; preserve originals privately.
2. Record text-layer and sparse-page counts. Visually check layout and OCR where required. A successful parser does not establish extraction accuracy.
3. Freeze document scope and supplier/template groups before held-out evaluation. Pilot files used to tune rules/prompts cannot enter locked test.
4. Two independent human reviewers record source values, units, one-based page and table row or section, occurrence and context. Keep reviewers blind to model output and each other's labels.
5. Presence vocabulary: PRESENT, EXPLICITLY_UNAVAILABLE, NOT_STATED, NOT_APPLICABLE, UNREADABLE. Distinguish COA SPECIFICATION_LIMIT and MEASURED_RESULT. Preserve units, comparators and dates. Finalize a field-name mapping to the ERP vocabulary before experiments.
6. Adjudicate differences with a separate human reviewer, retain original labels and reason. No AI-generated annotation is independent ground truth.
7. Only evaluate C3 against independently authorized relevant reference evidence; do not infer company SKU mappings or manufacture unsupported claims. Report abstentions, coverage and undefined FAR when applicable.

The 151 owner-reviewed company catalog rows remain an implementation case, not public document gold labels. No changes to production or hosted database are required by this protocol.
