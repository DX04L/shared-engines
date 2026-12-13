# Font Studio skeleton intake queue — 2026-12-13

Research only: these are not enabled runtime candidates. Do not change skeleton-catalog.json or distribute font files until all intake gates pass.

| Candidate | Intended style | Upstream | Published license claim |
|---|---|---|---|
| Iansui 芫荽 | Taiwanese traditional regular script / Kai-like | https://github.com/ButTaiwan/iansui | SIL OFL 1.1, Klee One derivative |
| ChenYuluoyan 辰宇落雁體 | Traditional handwritten | https://github.com/Chenyu-otf/chenyuluoyan_thin | SIL OFL 1.1 |
| Masa Font 正風毛筆 | Running script / brush | https://github.com/max32002/masafont | SIL OFL 1.1, based on Aoyagi Kozan brush running script |
| Clerical script 隸書 | Clerical | Not yet selected | Unknown; require verifiable modification and redistribution rights |

Published claims verified from upstream READMEs, not yet the exact downloadable font files. No downloaded binary, exact pinned release, license text, copyright/RFN verification, cmap coverage or rendering acceptance for these three new candidates. Container raw.githubusercontent.com DNS lookup failed; do not bypass environment restrictions.

Intake gates for each exact version:
1. Pin an immutable upstream version and record SHA-256 / Git blob plus license file hash.
2. Review full copyright notice, OFL and reserved font names, including derivative upstream notices. Preserve required notices in generated fonts and packaging; do not assume all free-to-use fonts allow modification.
3. Audit cmap against exact proof, MOE 4808, extended 13000 and required punctuation/Latin/space; record eligible scopes. A total glyph count is not proof of Traditional Chinese coverage.
4. Native and Pyodide render, outline and export tests on the actual downloaded font; reject corrupted or missing required glyphs. No silent replacement of glyphs from incompatible styles.
5. Distinct-character skeleton matching and held-out quality tests, including authentic sample photos; compare against existing Noto and WenKai.
6. Only after approval register immutable runtime assets and license metadata. No auto-enabling this queue, no production deployment.

The local AR PL KaitiM Big5 fixture is research-only: it passed identity selection on eight known supported glyphs but was previously found to lack full repertoire coverage. It is not a new runtime asset.
