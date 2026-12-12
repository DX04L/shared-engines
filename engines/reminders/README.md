# Reminder Engine v0.1.0（候選）

## 下次評估先提醒 Darren（2026-12-12 暫停）

當 Darren 回來詢問提醒引擎、Second Brain 私人提醒或 LinFamily 推播進度時，先核對 [PR #17](https://github.com/DX04L/shared-engines/pull/17) 與最新部署狀態，再提醒他以下決定與待評估事項。

- 已選定共用程式、分開運作。各 App 與 Second Brain 各自管理資料、排程、授權及版本。更新模式叫 Build-time Vendoring + Version Pinning（建置時引入並鎖版）。定期檢查新版、分別開升級 PR 的自動化尚未啟用。
- 暫停時 v0.1.0 已通過本機模擬及跨庫隔離測試，尚未合併或上線。下一步先評估私人 Worker 與 LinFamily 的接入順序，並用本人手機驗證關閉網頁後仍能收到通知。
- 特別提醒：Core AI 當時仍規定一般提醒走 AI 原生排程。待評估如何經本人授權，讓「晚上九點提醒我」從 ChatGPT、GPE 或 Brain Dump 寫進私人 Second Brain，避免重複排程。另需接入網頁、行事曆與待辦的改期和取消。此紀錄不變更現行路由。


穩定 ID：reminders。由 LinFamily 提醒原型抽出，僅提供單次排程和投遞核心。此庫不部署服務、不持有私密資料。尚無正式消費端。

## 整合邊界
- App 各自指定可信的服務、資料庫及裝置目錄。LinFamily 可沿用 Web Push 加密工具，需另走本人通知路徑。
- Second Brain 的私人 Worker 單獨綁定 D1、Cron、授權、裝置目錄與通知偏好。禁用跨庫 fallback。Core AI 管理路由規則與驗收，不把提醒內容寫入 Git。私人推播預設隱藏正文。
- 伺服器依授權決定目標服務與 uid，不接受用戶端選庫。source 僅供溯源。共用裝置時由發送端替 tag 加服務與帳號的匿名範圍前綴，避免互相覆蓋。
- 建置時各自鎖定完整 Git SHA，將 engine.mjs 與 schema.sql 一起納入版本管理。定期檢查差異，分別測試、審核及升級。資料庫只在首次初始化套用本版 schema，升級需評估遷移。不得在執行時抓 main。

## 介面
D1 相容資料庫，執行環境需 crypto.randomUUID。無 npm 依賴。

    await save(db, uid, {action:'set', source:'calendar', id:'event-123', rev:1,
      title:'準備開會', at:'2030-01-01T21:00:00+08:00'})
    await save(db, uid, {action:'cancel', source:'calendar', id:'event-123', rev:2})
    await tick(db, devices, vapid, send)

id 在同一帳號內唯一。重送沿用版本，改期、取消遞增 rev。排程時間需含時區。每分鐘由消費端呼叫 tick，最多領取 20 筆。devices(uid) 只回傳已驗證、屬於本服務的訂閱，包含 uid、enabled、key、endpoint、keys。key 必須符合 vapid.publicKey。send(subscription, payload, vapid) 須驗證推播目的地、套用隱私及偏好並回傳帶 ok 的 Response。私鑰只放消費端機密。

## 驗收與限制
在本目錄使用 Node 24 執行 node test.mjs。SQLite 模擬 D1，測試版本衝突、取消、改期、重試、帳號篩選、併發領取及跨庫隔離。尚未實測雲端和手機。
accepted 代表服務受理。全失敗最多嘗試五次，partial 不補送。租約逾時可能重送，已發出無法撤回。正式接入前需補投遞紀錄、逾時、失效訂閱清理及監控。
