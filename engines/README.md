# engines

可重用功能引擎；通用程式集中於此；Core AI 保留規則與驗收紀錄，舊路徑保持相容。

新增前讀 [Shared Engines 入口](../README.md) 與 [分類索引](../INDEX.json)。新增項目記錄穩定 ID、用途、版本、依賴、來源、測試和狀態；未驗證不得標為正式。此目錄目前為分類入口，不代表所有實作已遷入。

- Pinky-L Assistant v1：已搬到專屬 repo [DX04L/Pinky-L](https://github.com/DX04L/Pinky-L)（`engine/`）。

- [Offline Engine](offline/README.md) v2 candidate：LF/DX 原始導覽抽離與公開閱讀白名單；Node 5/5，未接正式站。

- [Scroll Chaining Engine](scroll-chain/README.md) v2 candidate：LF/DX 垂直捲動接力、手機手勢及回歸測試。

- [Arcade Engine](arcade/README.md) v1 candidate: fullscreen, adaptive layout, independent local/cloud TOP 10.

- [OCR Engine](ocr/README.md) candidate: upstream high-quality local OCR/layout profiles; Taiwan gold-page acceptance pending.
- [Education Engine](education/README.md) candidate: copied exam research tools; Core AI policy remains authoritative; consumers unchanged.

- [Markup Engine](markup/README.md) v0.1 candidate: page-local, non-destructive annotation model and Konva / Perfect Freehand adapter; no live consumers yet. [Text Annotation layer](markup/text-annotation/README.md) v0.1.0 candidate for reflowable text selection; separate from canvas ink.

- [Testing Engine](testing/README.md): portable runner maintenance source; existing consumer copies pinned, Core AI governs policy.
- [PDF Engine](pdf/README.md): local PDF primitives reused by shared OCR and education; actual-model acceptance pending.
- [Execution Engine](execution/README.md): design only; no runtime.

- [Hymn Core](hymn/README.md) v0.1 candidate: source-preserving document operations and multi-song file codec.

- [Export Engine](export/README.md) v1 candidate: one prepared print layout for native print, high-resolution JPG, PDF and editable DOCX; legacy canvas API retained.

- [Snapshot Engine](snapshot/README.md) v1 candidate: entry snapshot lifecycle, version, expiry, owner validation and safe diagnostics; separate from Offline Engine.

- [Reminder Engine](reminders/README.md) v0.2.0 candidate：獨立排程、取消與本人推播，App 和 Second Brain 分庫鎖版。

- [Memory Engine](memory/README.md) MEM-ENGINE-001: deferred design only, provider-neutral memory storage/retrieval; owner-approved Firestore first implementation via replaceable adapter, no runtime.

- [Schedule Engine](schedule/README.md) v1.0.0 candidate: build-time reusable schedule sheet, template JSON, calendar icon, person filters, common tasks, print and dark mode; first consumer LF family-plan.

- [News Intelligence Engine](news-intelligence/README.md) v1.0.0 candidate: stdlib Python RSS/Atom news-candidate collector shared by Renee breaking-news, lifestyle and weekly-events profiles; offline tests only, not connected to any GPT schedule.

- [Human Body Illustration Engine](human-body/README.md) v1.2.0 candidate: reusable schematic WebGL body and organ palette; LF Vital-X first consumer, real-device acceptance pending.

- [Health Records](health-records/README.md) v1.0.0 candidate：血壓與體重的共用格式與驗證，供 Vital-X 與 Nexus 雙向同步。
