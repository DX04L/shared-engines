# EDU-ENGINE-001 | Education Engine shared implementation

Candidate extraction (2026-12-10), not a runtime migration. Canonical education policy remains https://github.com/DX04L/core-AI/blob/main/knowledge/education/CORE.ENGINE.EDUCATION-ENGINE.000036.md . Existing Core AI tool paths remain compatible during validation. Do not duplicate future development: shared candidate becomes implementation authority after regression and consumer migration; then leave legacy compatibility wrappers or references.

Tools copied verbatim from Core AI blob SHAs:
- `tools/archive-batch.cjs` — dd5641bde9a6f0b8cd73897fc8a5149e50f1ca41
- `tools/exam_pair_candidates.cjs` — 7997e26225ea41e3df9061532c3e0820743835e2
- `tools/exam_pdf_triage.py` — f9f5e20f8fcb9193323e927be3083311aafd6b2b

- archive-batch: education source tracking, filename-based candidate pairing, hashing/duplicate audit; injected authorized adapter.
- exam_pair_candidates: deterministic candidate anchor/answer alignment, no automatic approval.
- exam_pdf_triage: mixed PDF preflight + exam-specific heuristics. Split generic PDF text/render operations into document engine only after tests; use [OCR Engine](../ocr/README.md) for actual recognition, never reimplement model.

No raw exams, private ledger, private Drive IDs, credentials or output caches here. Source records remain Core AI; deployed apps retain existing code and data. Validate exact copied blobs and rerun regression before switching. AI handles content, answer correctness, visual ambiguities, curriculum, and quality gates. No reduction of research quality or automatic frequency eligibility.

## Integrated exam-pair entry
`python engines/education/analyze_exam_pair.py /private/paper.pdf /private/answer.pdf /private/new-run --device cpu` invokes the Shared OCR SDK, using both high profiles for both files, and then the existing deterministic pair candidate parser separately for each profile. Native text and raw OCR results remain available for AI comparison. Handoff status is always review-required or blocked; no ledger promotion, frequency counting, grading or production UI changes. No private source files sent to CI. Use the shared code directly for new research after runtime acceptance.

Shared `exam_pdf_triage.py` now reuses `../../pdf/pdf_core.py`; original source hash above denotes provenance, not current blob. Original Core AI script retained for compatibility. Synthetic preflight JSON, text, and render bytes matched locally. No grading/heuristics changed.

## Mock-exam selection candidate
`exam/exam-engine.js` is the unchanged LinFamily SchoolExam selection/clock/scoring/snapshot implementation, copied from the pinned source (blob 2adb4e6371c8998ef1ef3020aff6aa6173d0e23f). Existing synthetic suite adapted only its require path; 100 selection simulations and four modes, timers, snapshots passed on Node 22. No question banks, student records or UI moved. General mastery/lives/rewards remain separate until Chinese/Math contracts and fixtures are compared. LF production unchanged.
