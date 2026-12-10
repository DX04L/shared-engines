# PDF Engine
Candidate local generic PDF primitives using existing PyMuPDF backend (1.26.7). Native text, file digest, image/drawing counts and exact existing rendering options. No OCR, question heuristics, viewer or remote upload. Tests: `python -m unittest discover -s engines/pdf -p 'test_*.py'`. Existing OCR/Education call sites untouched pending parity tests and separate integration; review upstream licensing before public release. Caller owns authorized paths and output privacy.

Local Python 3.13 / PyMuPDF 1.26.7: synthetic parity test passed (native text, hash, features, exact raster pixels at 300 DPI and scale 1.7, invalid options). Both local Git blob hashes matched the committed files. Consumer integration still pending.

## Consumer integration
Shared OCR and Education preflight now reuse PDF primitives. Synthetic before/after comparison (two PDF pages and image input) matched manifests, all emitted bytes, OCR constructor options, and existing output guards. Real model accuracy and full CI remain separate. Core AI legacy tool unchanged.
