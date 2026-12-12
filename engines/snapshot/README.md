# Snapshot Engine v1 (candidate)

分類：engines/snapshot；不屬於 UI components 或 Offline Engine。核心只處理版本、期限、owner、可信資料來源、寫入、上傳成功確認及唯讀診斷。畫面、登入權限、儲存 key、路由由各站 adapter 負責。

- 預設 24 小時；過期、未知版本、時鐘倒退、錯誤 owner 一律不使用進站快照。
- LF: 只以 server-confirmed 資料更新 last-home；保留既有 UI，舊快取不得當成新鮮資料。
- DX/YA/SR: 原站卡畫法保留；版本及期限失效，失敗不延長上傳節流；軌道可見首頁安靜後更新。公開預設站卡不得包含私人資訊，既有 R2 發布政策需要另外檢查。
- 版本需隨相關部署內容更新；v1 初次整合使用明確 revision，後續須將 revision bump 納入發布回歸檢查。不得清空整個 localStorage 或變更正式登入。
- 診斷：inspect() 只回傳時間、revision、reason，不能輸出快照內容、帳號或憑證。
- 測試：node --test engines/snapshot/snapshot.test.cjs；另需 LF/DX 真實登入、桌面/手機、LF 掛載、YA/SR R2、現有 UI/登入/離線回歸。未驗收不得宣稱 production 正常。
