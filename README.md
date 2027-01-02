# Shared Engines

跨專案共用資源庫。不是 Second Brain 子資料庫，不是網站，不需 Cloudflare 或 Firebase。Core AI 可於明確啟用的開發任務中查找此庫；未來按需整合，不自動搬移或複製知識正本。

## AI 開發入口
先讀 [分類索引](INDEX.json)，確認適合的分類、版本、依賴、來源、測試與適用範圍；優先重用，無適合元件才新增。新增資源前搜尋重複項目，放入最合適分類，補 README / INDEX、穩定 ID、用途、介面、版本、依賴、來源及驗收狀態。跨類別以連結避免重複正本。`description` 必填，用一句話寫用途；誰在用以 Core AI `catalog/apps.json` 的 `uses`（`shared:<id>`）為準，`consumers` 記版本與驗收證據。分類不明先標記待分類，不任意搬動現有路徑。使用前確認相容性及授權；不得將候選視為正式版。遵守 [Core AI](https://github.com/DX04L/core-AI) 明確啟用邊界及開發規則。現有站台不得受破壞。

## 分類
- [games-engine](games-engine/README.md)：遊戲引擎、模式與控制器集中分類。
- [platform](platform/README.md)：網站平台引擎、Header、桌面、導航、App 櫃；現有實作暫保留 shared/desktop 與原站。
- [components](components/README.md)：通用 UI 元件、對話框、工具列、搜尋、上傳；現有 shared/dialog、shared/toolbar、shared/search、shared/admin-shell。
- [configs](configs/README.md)：跨專案可覆寫的預設參數、設計 tokens、尺寸、RWD 斷點、功能開關；不存秘密或個人設定。
- [policies](policies/README.md)：可執行的共用政策與限制，如權限預設、資料保留、安全及相容政策；不取代各站正式權限規則。
- [utilities](utilities/README.md)：與產品無關的日期、格式轉換、資料處理及純函式。
- [engines](engines/README.md)：可重用功能引擎；Testing、PDF、Execution 的集中整理見 [遷移計畫](migration/ENGINE-CONSOLIDATION-2026-12-10.md)；舊 testing-engine/ 保留來源鎖定快照。Core AI 保留規則，Testing Runner 維護正本已集中，既有副本維持固定版本；其他引擎依各自驗收狀態切換。
- [integrations](integrations/README.md)：外部服務通用介面與連接器；不放金鑰、正式帳號或使用者資料。
- [schemas](schemas/README.md)：版本化 JSON Schema、資料交換格式與 API 契約。
- [standards](standards/README.md)：跨專案技術、UI、品質、命名與驗收標準；引用既有正本而非製造衝突副本。
- [adapters](adapters/README.md)：產品、站台或環境專屬適配層；品牌、網址、資料庫配置與通用引擎分離。
- [auth](auth/README.md)：通用身分、角色、登入隔離介面；現有 CLC Vault 尚未抽離，不改正式登入。

Repository 正式名稱為 `DX04L/shared-engines`。原有檔案路徑保留。

---

# Original Platform Core migration baseline

Private, reusable source library. No public website, Cloudflare project, Firebase project or runtime dependency on this repository.

## Migration baseline
Source: CLC-Darren/clc-dx04@bd732fb1f64b45c9faef3286914f83d9ce2bad40. This initial extraction copies original components without rewriting them. Production remains unchanged. Baseline is a candidate, not a fully accepted release.

## Design rules
- Existing features first; copy before remove; no data migration or permission broadening.
- Build-time vendoring at an explicit immutable Git revision, never runtime fetch from a private repository.
- Site adapters own identity, URL prefixes, branding, persistence, API endpoints and secrets.
- Legacy names and embedded site assumptions in imported components are not yet generalized. Audit dependencies before declaring a component portable.
- LF is the upper-level entry: LF /dx/, /dx/ya/, /dx/sr/. DX independent /, /ya/, /sr/. YA and SR retain independent origins. Legacy DX /lf/ remains compatible until verified migration.
- No production changes until regression, preview, and real-device acceptance. Separate branches for Hymn System migration; reconcile latest main before integration.

## Layout
- shared/: original browser modules, retained paths for compatibility.
- testing-engine/: original runner and baseline configuration; suite references require adaptation before use in this library.
- migration/source-lock.json: provenance and exact Git blob IDs for imported files.

Authentication, routing, platform publication, upload, widgets and service integrations remain in their current production repositories pending dependency review. Do not remove original files.

## Complete shared source snapshot
All 73 files under DX baseline shared/ and testing-engine/ are retained verbatim. See [source lock](migration/source-lock.json). Site-specific authentication, publication APIs, widgets, icons and endpoint dependencies remain compatibility candidates; the original production implementation remains authoritative until consumers are tested and switched. Do not expose secrets or deploy this repository. The original statements describing the initial partial extraction above are historical.

## 同步／校驗工具（2026-12-06）
`migration/sync-tool.mjs`：`check --source <DX clone>` 比對快照與來源鎖、列出上游漂移；`refresh --source <dir> --rev <40碼>` 只更新已登錄檔並寫回 lock；`consumer --repo <站 clone>` 檢查消費端 vendored 檔與其 `migration/shared-engines-lock.json` 一致。純本機、不連網、不讀 token。測試：`node --test migration/sync-tool.test.mjs`。
