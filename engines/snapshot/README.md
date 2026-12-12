# Snapshot Engine v1 — production assets verified; authenticated device acceptance pending

分類：engines/snapshot；不屬於 UI components 或 Offline Engine。核心只處理版本、期限、owner、可信資料來源、寫入、上傳成功確認及唯讀診斷。畫面、登入權限、儲存 key、路由由各站 adapter 負責。

- 預設 24 小時；過期、未知版本、時鐘倒退、錯誤 owner 一律不使用進站快照。
- LF: 只以 server-confirmed 資料更新 last-home；保留既有 UI，舊快取不得當成新鮮資料。
- DX/YA/SR: 原站卡畫法保留；版本及期限失效，失敗不延長上傳節流；軌道可見首頁安靜後更新。公開預設站卡不得包含私人資訊，既有 R2 發布政策需要另外檢查。
- 版本需隨相關部署內容更新；v1 初次整合使用明確 revision，後續須將 revision bump 納入發布回歸檢查。不得清空整個 localStorage 或變更正式登入。
- 診斷：inspect() 只回傳時間、revision、reason，不能輸出快照內容、帳號或憑證。
- 測試：node --test engines/snapshot/snapshot.test.cjs；另需 LF/DX 真實登入、桌面/手機、LF 掛載、YA/SR R2、現有 UI/登入/離線回歸。未驗收不得宣稱 production 正常。

## 2026-12-12 合併紀錄
- Shared #18 `c6dff77454c7c554cd3f9acb1573606636ca9f30`；LF #141 `d6feb71edae08a932e67ce591e6fa86ee81a578f`；DX #127 `fec3758df91c36312814ab070ad7693735f34eab`。
- 三個 main 的 engine blob 皆為 `2e32c6e42f0e6281bd6a809ff5d4e0bb1dbdd2fb`。
- LF/DX premerge CI 全部通過；DX Chromium 站卡專用測試含手機／電腦、過期、繪圖、固定版面公開文字遮蔽、失敗重試、淡出及預設卡。
- Production smoke：`node engines/snapshot/release-smoke.mjs`，唯讀比對公開資產與掛載入口；不登入、不讀私有資料。正式站 HTTP smoke 14/14 通過（2026-12-12 09:43 Asia/Taipei，[GitHub Actions run](https://github.com/DX04L/shared-engines/actions/runs/48914694896)），三個線上核心資產 SHA256 一致，九個入口 HTML 及兩個轉場程式符合新版本；LF/DX post-merge CI 全部通過。使用者實機登入及真實 R2 上傳仍未驗收。
- 目前 release revision 明確手動標記；未接 Cloudflare build SHA 自動注入，不得稱每次部署皆自動版本失效。
