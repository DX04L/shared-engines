# auth

通用身分、角色、登入隔離介面；現有 CLC Vault 尚未抽離，不改正式登入。

新增前讀 [Shared Engines 入口](../README.md) 與 [分類索引](../INDEX.json)。新增項目記錄穩定 ID、用途、版本、依賴、來源、測試和狀態；未驗證不得標為正式。此目錄目前為分類入口，不代表所有實作已遷入。

- [Identity Engine v1](identity/README.md) — candidate logical-person projection; no permission or login replacement.
- [People Registry v1](identity/README.md#people-registry-v1--identity-people-001) — candidate single source of who-is-who and per-site roles (`people.json` + `CLCPeople` + `sync.mjs` generator).
