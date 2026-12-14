# Font Studio v0.4 — 繁體中文技術驗證版

## Current development contract — Stroke-first Engine (2026-12-13)

**Goal:** learn the writing style from photographs (handwriting, calligraphy, historical pages or printed samples) and reconstruct unseen Traditional Chinese glyphs on a suitable licensed skeleton. Output installable TTF for MOE 4,808 and extended 13,000. Reading the text is not the objective.

**Architecture:** local photo intake → geometric ink/stroke extraction → confidence/quality filtering → per-stroke-family style learning → skeleton selection → stroke reconstruction → topology/coverage/TTF audit. Horizontal and vertical layouts affect image extraction only; the same style-learning and reconstruction engine consumes upright geometry. OCR is optional evidence for reliable glyph correspondence, never the final acceptance requirement. Ignore uncertain labels, ambiguous crossings, bad crops and duplicate regions; never invent a label or pretend that unreadable ink has been learned. A usable isolated stroke may be retained without knowing the character. If evidence is insufficient, report it accurately; never silently output an unchanged base as a successful learned font.

**Priority and acceptance**
1. P0: independent stroke extraction — conservative unbranched geometric path candidates without OCR. Stage 1 research module `stroke_first.py` in Shared Engines: seven native tests passed; on a 589×400 crop of the user's screenshot (not original image), 34 candidate paths from 173 ink components, direction counts 12 horizontal / 13 down-diagonal / 8 vertical / 1 up-diagonal. 139 components skipped. These are geometric candidates, not verified semantic strokes. Need robust segmentation, junction/connection handling, dots and short hooks, scale and evidence checks. Do not commit user photos.
2. P0: style learning — existing paired geometric widths, tilt, curves and endpoints are partial. Learn repeatable family distributions, terminal shapes and geometry from unlabelled paths, without claiming true pen order/pressure from static images. Validate against disjoint held-out glyphs; no default activation without evidence.
3. P1: skeleton library/selection — existing Sans/Serif, optional WenKai; expand licensed Kai, Xing, Li and handwriting skeletons using pinned version, license, outline/repertoire preflight and native/browser tests. No unverified font assets.
4. P1: reconstruction — transfer supported style to unseen characters, retain semantic/topology structure and report full/reduced/fallback counts. Existing renderer can emit TTF but is not full semantic reconstruction.
5. P1: full current-engine and desktop/mobile acceptance — real original photographs, OCR unavailable and zero labelled samples with adequate stroke evidence, 4,808/13,000 exports, exact cmap, valid contours, actual reopen/render/download/install; record quality and memory. Old native candidate results are not current-browser acceptance.
6. P2: semantic component learning — only after core stroke transfer works. Earlier geometric spacing experiment failed holdout quality and stays research-only.

No further investment in compulsory OCR, complex reading order, mandatory per-character confirmation or cosmetic redesign. Preserve current LF layout and other apps, local-first privacy, cancellation and rollback; no Actions reliance. Shared Engines is canonical, LF is adapter. Prefer small verified modules; no automatic release of unvalidated generation algorithms.

**Current release distinction:** LF Preview 2 auto-skips unreliable labels and proceeds when four distinct labelled samples remain. Preview 3 patch isolates recoverable photo/OCR/layout failures and makes optional sample previews lazy; still uses the existing labelled generator. The independent stroke extractor is a research-stage module, not yet an integrated OCR-free generator. FS-OCR-003 is a generic former catch-all; reproduced worker-teardown failure is one possible cause, not confirmed as the specific phone error. No full real-browser TTF or deployment acceptance claimed.

---

## Delivery hardening after Luxun V1 regression (2026-12-13)
- Canonical `delivery_quality.py` and `test_delivery_quality.py` are the shared source of the Preview 4 LF overlay. Unicode family/full/typographic names and collision-resistant ASCII PostScript name; relative aspect/extent/ink checks and provisional skeleton distance threshold. Five native isolated tests passed including actual TTF name roundtrip. Blob identities 3319d8febd7f4c5b2c65e0bd34a55f34612a76d4 and 535005cdf7e35a03d91d27c24eff2914206b1de9.
- Private user export regression: 4,808 CJK entries, 月 width 75/1000 em, height 707. Actual local raster comparison at normalized 160px against both local AR PL KaitiM Big5 and Noto Sans TC flagged 月 as aspect-mismatch; 一中人春夏秋冬 passed the geometric check with both bases. Small diagnostic only, not complete glyph correctness, not identical WenKai source. No private artifacts committed.
- LF Preview 4 candidate integrates guard before style fit (after base selection), prevents direct reviewed OCR crop substitution, guards inferred geometry and counts unchanged/fallback, adds font name field and cache keys. Both manual/page mock workers pass the name and quality module correctly; JS source parsed. Not actual Pyodide or complete TTF acceptance.
- No changes to legacy native runtime in this canonical module-only change. Stroke-first research PR #25 is independent; full OCR-free reconstruction and authentic calligraphy quality remain open.

## Stroke-first P0-B research update (2026-12-13)

- Added `unlabelled_style.py`, `test_unlabelled_style.py` and `benchmark_unlabelled.py` as isolated native research. No LF runtime or UI changes. Existing extractor and candidate contour renderer reused; no OCR/character labels accepted by the new profile. Per-page medians, exact mask deduplication, minimum five paths, four directions, reversal-symmetric nine-point width shape, straightness, support/source counts and median absolute deviation. Calibrated width comparison uses fixed em-length strata; unsupported directions and junctions stay neutral. Unknown pixels/em permits shape description only, not absolute width transfer. Thresholds provisional, not semantic stroke recognition.
- Native local source reconstructed from connector text because git checkout failed DNS. Original extractor hash 92ab0c4a4d5c1fbe38c04e480b086a62d09fe0b0; paired stroke_style 81c19fe55c12c336d5fbe3e4f9ac260115ed2aa6; candidate contour_style cad560824987d731d4a3e0020cbf227fcd5d123d. Six new unit tests passed; tested new blobs 35077f1c0ade4b808501d866590707b4aeb147cf, c7df7160680c2c144f12b6a4de5484c9f1860ff3, 167fdd63f67282f2fc24d9f98e702b2fa0617ba3 respectively.
- Digital Noto TC face 3, 160 pixels/em, 82 training / 49 distinct holdout glyphs. Sans Regular->Bold: 17 base / 10 target paths, only one supported horizontal length stratum, factor 1.76; mean mask IoU original .651174, unlabelled .709358, labelled paired .758724; 4/49 unchanged, zero component/hole signature failures. Sans Regular->Serif Regular: 17/22 paths, no shared supported strata, original and unlabelled .522157, paired .494525, 49/49 unchanged, zero signature failures. This is width-only transfer with known scale and digital fonts, not authentic photo reconstruction, font export or semantic topology proof.
- No runtime activation: insufficient multi-direction and cross-script support, unknown photograph scale unresolved. Exact duplicate masks only (not near-duplicate photos); no endpoint asymmetry or branch recovery yet. Next: improve independent candidate yield and scale estimation without OCR, validate on disjoint real photographs and additional skeletons, then integrate only validated reconstruction. Benchmark requires the pinned candidate contour_style.py alongside main modules. No Actions, generated fonts or private photos committed.

## Stroke-first P0-B follow-up: connected ink body evidence
- Research only: reuse existing stroke_style.features local direction/radius. Reject near-endpoints, junction proximity, thin/unresolved ink, edge/large/rule components. Count per connected component, then page median; not semantic pen paths, no terminal learning. Width proxy 2*EDT-1; calibrated scale required for transfer, unsupported directions and endpoints stay neutral. Six new native tests plus six prior profile tests passed (12/12), including synthetic crosses, exact 2x repeated raster scale, duplicates, noise, support, weight. A cv2 redrawn scaled fixture initially failed due to raster width change; no claim of arbitrary resolution invariance.
- Local Noto TC face 3, same 82 train/49 holdout, width-only contour guard. Sans Regular->Bold: 126/109 base/target supported connected components (not comparable units to complete paths). Target directional counts 79/51/85/60. IoU base .651174, previous .709358, new .761452; 3/49 unchanged, 0 signature failures. Sans Regular->Serif: 126/134 components, target 97/56/96/58; base and previous .522157, new .487405; 0 signature failures. Reject cross-script activation: more evidence does not prove correct shape transfer.
- Actual private Luxun manuscript 648x896: diagnostic crop x55:595,y40:856, local contrast Gaussian sigma12, thresholds 18/24/30. Old full-path candidate counts 13/9/3; new resolved body components 1/0/0. No reliable body profile, no calibrated em or successful style transfer. Do not upscale and claim new evidence. Need robust photo cleanup, scale estimation, and preferably higher resolution original for validation. No private image/TTF committed.
- New locally tested blobs: stroke_body.py 92adadea8e1de333284507c3ae0a2c01f83fccb6, test_stroke_body.py f87e6ad1db593959f77c70a9e266f769f5f33193, benchmark_stroke_body.py eb3f4698d614d4ce81d1a971e8b1b5d31075575d. Benchmark requires pinned contour_style.py from candidate branch as before. No production runtime changes, no full TTF/browser tests, no Actions intentionally triggered. Reconcile main delivery hardening PR #26 without discarding prior research. LF #196 remains separate draft.

## Stroke-first P0 photo ink evidence research (2026-12-14)
- Added `photo_ink.py` and `test_photo_ink.py` as isolated research. Native-resolution two-scale local contrast, robust MAD thresholds, conservative long-axis rule detection (odd morphology kernels), strong-seeded connected weak-ink candidate mask. Entire rule-touching component excluded from candidate, not cut into fake terminal strokes. No OCR, no inpainting, no inferred pixels/em. Strong/possible masks are diagnostic, not verified pen geometry.
- Actual local Python/OpenCV 4.13.0: 7/7 new unit tests passed. Five simple synthetic ruled/gradient/noise fixtures: strong mask recall 99.45–99.63%, precision 99.93–100%; candidate mask 100% on those fixtures only. Not real handwriting accuracy. Tests cover input immutability, dark rules, gradual faint connected stroke, rule crossing, blank gradient and RGB validation. Exact locally tested blobs 637def47c66bbcebdf6f61bb41195f663df7f411 and 822b123c6eb35d455517598e8bb6269ca2e4777a.
- Real private manuscript native crop x55:595,y40:856: 15,275 strong pixels, 24,513 possible, 23,328 shape-candidate pixels; thresholds 18.04/36.08, Gaussian sigmas 3/6. No long rule met the detector threshold. Visually inspected: candidate restores some weak connected ink but significant fine-stroke fragmentation remains. Exact prior stroke_first.py blob 92ab0c4a4d5c1fbe38c04e480b086a62d09fe0b0 locally reconstructed and verified. Current grayscale re-run of prior sigma12 thresholds 18/24/30 produced 13/6/3 complete-path candidates (middle result differs from prior recorded 9; not silently reconciled). Strong mask yielded 0, new candidate 1 horizontal path. Therefore reject default activation: no improved complete-path yield on real input, no reliable calibrated width estimate, no verified style generation.
- Git checkout remains DNS-blocked. No private images/font files, no LF/UI changes, no Actions initiated, no full TTF or real-browser validation. Next investigate color/contrast and lower-resolution geometry evidence using held-out photographed/printed samples, without fabricating stroke widths; separate paper pitch from glyph em. Existing LF #196 remains pending; research branch only.

## Stroke-first P0 thin orientation evidence (2026-12-14)
- New research-only `thin_evidence.py` and `test_thin_evidence.py`: preserve native-resolution direction evidence when width is unresolved, rather than upsample or infer a pen width. Requires unique strong-to-possible connected component match, stable principal axis and span, minimum elongation and seed support, excludes edge/large components. Existing photo_ink rule-safe candidate mask is reused; merged strong components and unstable growth are rejected. This is an orientation descriptor only, not complete stroke decomposition, curvature, endpoints, calibrated scale or proof of correct classification. An elongated component can still contain multiple semantic strokes.
- Native Python/OpenCV 4.13.0: 7/7 new tests passed, including one-pixel four-direction lines, threshold merge and growth, rule crossing via exact photo_ink.py blob 637def47c66bbcebdf6f61bb41195f663df7f411, edge and cross rejection, input immutability and explicit no-width contract. Exact tested blobs f5da607543b025bace97d520badb9a69f1725461 and 267099bb9028582e7ee967c9d3cd37094e842c81.
- Diagnostic synthetic degraded digital-font pages: 88 characters each, Noto Sans/Serif TC face 3, native 18/28/48 px font sizes, simulated gradient, blur and noise. Orientation candidate counts Sans 19/23/0, Serif 13/36/36. Counts are not precision/recall or comparison to complete-path yield; zero Sans 48 illustrates selection bias. No real manuscript available in this turn; no successful real handwriting or style transfer claim. Do not activate in generation or use as calibrated width or skeleton selection evidence yet.
- LF Preview 4 PR #196 checked: open draft, head 3e16a9c403c988b484f690601344f44d4ac084c9. Source review confirms fontName propagation and compile_glyphs uses name_records, with license-only symbol name IDs 0/13/14. Full integrated Pyodide, real photo and TTF export acceptance remain open. Git checkout still blocked by DNS. No Actions intentionally triggered; no private images, TTF, UI, adapter or main changes.

## Stroke-first P0 red-rule colour evidence (2026-12-14)
- Added research-only `photo_colour.py` and `test_photo_colour.py`. Compare unchanged grayscale baseline against red-channel local contrast only on RGB pages with at least two long red-dominant line groups. Morphological gap closing is used for detecting line evidence, not generating ink. No OCR, image mutation, upsampling or width/em estimation. No automatic adoption of the alternative.
- Actual local OpenCV 4.13.0 / Python: five new unit tests passed. Five deterministic synthetic cream-paper fixtures with red vertical rules crossing dark strokes: baseline shape candidate recall 0% (whole connected rule components excluded), alternative recall and precision 100% in these deliberately clean simulated examples. First 9px gap closing missed crossed rules; 25px detection-only closing passed. This is a targeted synthetic demonstration, not real photographic accuracy or semantic stroke recovery. No-rule, single-rule, red-dot and grayscale negatives passed. Real paper shadows, oblique rules, mixed/red inks, compressed images and scale remain open. Do not use alternative as style evidence until real independent validation.
- Local baseline blob 637def47c66bbcebdf6f61bb41195f663df7f411; new tested blobs b96769ebbe6561a1eae0474733619366c75c061b and cc6b4eadbb18032252540c4fc2e7e0c076e155c5 verified against GitHub. Concurrent thin_evidence update at 9ff98272cde8a809fd66abcc8d443dd8a7d48a31 retained; no overwrite. No private files, no runtime or main changes. Git checkout remains DNS-blocked; no Actions intentionally requested.

## Stroke-first P0 grid pitch evidence (2026-12-14)
- Added research-only page_scale.py and test_page_scale.py. Native rule-mask projection with long-run evidence, at least four rules, conservative gap variation and thick-band rejection. Reports horizontal/vertical physical-grid pitch separately; never infers pixels/em. Relative magnification requires explicit same physical grid plus two-axis agreement. Single-axis, missing-line irregularity and anisotropic cases stay uncalibrated. No perspective correction or guessed missing rules; evenly skipped lines and non-grid long repeated lines can still be ambiguous.
- Actual local Python/OpenCV 4.13.0: 9 new unit tests plus 7 existing thin-evidence tests passed (16/16). Exact local Git blobs 971112a8212e0d33a37b3ff7ba90ceb5106ab244 and 3b2e7b6921c3cf48bdd4d02e243205db2127ffd3. Existing photo_ink.py hash 637def47c66bbcebdf6f61bb41195f663df7f411. Synthetic rectangular grid recovered 40/50 px; a repeated raster at 2x recovered relative magnification 2.0 only with explicit same-grid evidence. No real photo/handwriting or font-em calibration claim.
- Preserved red-rule colour research and thin evidence. Native direct Git checkout still failed DNS; connector used to publish exact tested files. No runtime/UI/main changes, no private files, no Actions intentionally requested. Real original photos, calibration and style reconstruction remain unverified.

## Historical implementation and validation notes

私人預覽、字表授權、驗收與目前限制見 [PREVIEW.md](PREVIEW.md)。下方保留原型使用與歷史紀錄。
狀態：High Priority / Pilot，尚未正式部署。目標：一張手寫照片輸入，自動比對骨架、抽取筆畫風格、生成含未見字的可安裝 TTF。先繁體中文，多語言保留擴充。

## 使用
Python 3.10+，使用明確授權允許修改及衍生的字體，未內附任何字體。
```sh
python -m pip install -r requirements.txt
python local_app.py --base "C:/path/to/your-licensed-font.ttf" --base "C:/path/to/another-licensed-font.otf"
```
開啟 http://127.0.0.1:8765 。上傳水平排列、背景乾淨、字距明顯的照片。可手動確認文字；留白需另裝 Tesseract chi_tra 模型及 PATH。TTC 指定 path.ttc::3（face index 須確認）。僅本機 loopback，勿公開部署。
```sh
python font_studio.py photo.png --text 永木林森天地 --base base1.ttf --base base2.otf --out Pilot.ttf
python -m unittest -v test_pilot
```

## 已知限制與驗收
目前只做輪廓細化、中心線距離、方向性粗細比例轉移，尚非語意筆畫拆解或個人筆跡學習。原始樣本向量化，其餘字由基礎骨架推算。候選字庫覆蓋優先、再比較骨架距離。字數不符拒絕猜測。未接入 Gemini、方寸、Shared OCR 或 AI Gateway，未驗證真實手寫與 Windows/macOS 安裝。原型紀錄：使用 Noto CJK 合成樣本六字、兩候選骨架測試：104 字（98 個未見字），指定字集零缺字，TTFont 重新讀取及 Pillow 渲染通過。測試環境需有對應 Noto TTC 或設定 FONT_STUDIO_TEST_SANS、FONT_STUDIO_TEST_SERIF；預設 face index 3。

## 下一階段
1. 比較方寸 FANGCUN / GlyphWiki KAGE / Make Me a Hanzi，固定版本及授權；重用成熟工具。
2. 筆順約束對齊、筆鋒曲率、壓力代理特徵、結構與連筆；靜態照片不能確定真實筆壓或筆順。
3. 真實筆跡 holdout 測試，先品質再擴充 4,808/約 13,000 字；報告缺字、風格未轉換與輪廓錯誤。
4. Local First；Google Shared API 僅在有需要、免費額度及使用者同意時用於低信心辨識；不逐字呼叫，不放金鑰。
5. 本目錄為唯一維護正本；不建立獨立 Font Studio repo 或 Firebase 專案。LF Apps、DX、YA、SR、Hymn、eBook 等站台按需使用版本鎖定的共用模組；入口與權限由各站 adapter 負責。現有 Shared OCR 與 AI Gateway 優先重用，尚未整合。不得改動既有站台，任何 UI 修改先提案。

研究參考：https://github.com/beastt1992/fangcuntw 、https://github.com/skishore/makemeahanzi 、https://glyphwiki.org/ 、https://github.com/fonttools/fonttools 。各來源授權須分別審核。

## 維護與來源
穩定 ID：`font-studio`；版本 `0.4.0-candidate`。2026-12-12 依使用者指示直接將維護正本定位在 Shared Engines utilities。來源 DX04L/ideas-incubator@676eea3c8030f61bd825d651bb2028c4a88dc01f（核心、依賴及測試檔位元組一致）。本機 UI adapter 由原型補入並加強 Host 驗證，尚需重新驗收。公開庫僅放程式與合成測試，不放使用者照片、字體檔、金鑰或生成結果。舊來源僅為歷史快照。瀏覽器純靜態版本尚待研究，不宣稱已部署。

## v0.2 2026-12-12
新增 `stroke_style.py`：四個不分書寫方向的局部筆畫角度、端點／中段半徑、樣本支持數及低支持回退；以新 profile 生成未見字，保留原報告 width_ratio 欄位。不是筆順、真實筆壓或語意筆畫辨識。局部測試 `python -m unittest -v test_stroke_style test_pilot`：4/4 通過；104 字、98 未見、零缺字。`python stress_test.py --base /usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc --count 1000`：1,000 字（994 未見），零缺字、零空輪廓、TTF 567,660 bytes，約 7.34 秒。4,808 字測試在執行環境時間限制內未完成，不列為通過；均為基礎字體合成樣本，非教育部正式字表、非真實手寫驗收。真實照片筆跡相似度、完整字庫、網站部署與 OCR/AI 串接仍待驗收。

## v0.3
新增保守全局斜度估測，配對骨架以中位誤差比較候選 shear，至少三字且改善超過門檻才套用；不聲稱筆順、語意筆畫或個人字形完全還原。本機合成測試 5/5 通過（104 字、98 未見、零缺字）；4,808 字批次仍逾時，未通過。需補真實手寫及大字庫驗收。

## 2026-12-12 後續 CI 與 v0.4
v0.3 CI #48909993498 通過 5/5 及抽樣 4,808／13,000 字（零缺字、零空輪廓），非正式字表。v0.4 增加選配 `--guard-topology`、低信心 OCR 拒絕與字距安全分組、`--all-cjk`（所選基礎字體 BMP CJK U+3400–U+9FFF）及 local_app 的 `--target-file` 選項。低信心不盲目生成。11 項本機合成測試通過；14 字 subset 模式完整。新 CI/HTTP 驗收看最新 run。真實手寫風格、正式字表及部署仍未完成。完整開發與集中驗收規格：[COMPLETION-HANDOFF.md](COMPLETION-HANDOFF.md)。
