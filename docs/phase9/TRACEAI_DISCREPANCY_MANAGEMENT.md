# TRACEAI — Discrepancy Management (Phase 9)

Every discrepancy receives a stable check identifier, observed value, expected value or rule, evidence location, severity proposed by the auditor, and disposition. The original received dossier and the external report are retained. Corrections are new versions or append-only records; silent mutation is prohibited.

`compare_audits` preserves all status divergences, including checks present in only one report. Agreement is not proof of correctness when both implementations share assumptions.
