# Font Studio v0.5 reviewed samples

## v0.5 candidate (2026-12-13)
Development branch only. Reviewed OCR symbol boxes from up to 12 local photos, compare PSM 6/5/11, correct/exclude characters before fitting. Limit 160 candidates and four per character, retain single-image manual mode. No external image upload. Existing v0.4 backbone and topology guard retained. Candidate does not yet implement automatic deskew/border cleanup for whole pages, arbitrary manual box editing, full semantic stroke fitting, or additional licensed base fonts. PSM comparison is not proven vertical OCR accuracy. True handwritten and historical page OCR, complete Pyodide generation, 4,808/13,000 glyph exports, device and release smoke are outstanding.

Evidence: built-in V8 executed OCR symbol parsing, mode scoring, duplicate caps, review correction, syntax and DOM ID/worker-message contracts. Local Python with exact page_samples.py blob d66db85ea680d507dd133fb4a12169d3546e645b and copied existing normalization passed two synthetic Chinese page extraction, rejection (border, invalid box, blank crop), minimum sample count, duplicate cap and report wrapper tests; style fitter was stubbed for isolated tests, not end-to-end. GitHub checkout failed DNS in local container. No production switch until complete runtime acceptance.

Canonical shared Python sources are copied to LF v05 directory with exact blob parity. Existing v0.4 package remains available. Next gate: end-to-end browser runtime with real samples and full glyph outputs; do not claim complete or deploy prematurely.
