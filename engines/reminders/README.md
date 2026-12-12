# Reminder Engine v0.2.0（候選）

穩定 ID reminders。2026-12-12 依 Darren 指示恢復共用層開發。下一次先核對 [PR #17](https://github.com/DX04L/shared-engines/pull/17)。尚未部署。到個別 App、私人設定時停下。

## 接入順序

1. 各服務採 Build-time Vendoring，鎖定同一完整 Git SHA 的 engine、dispatch、time、client、worker、webpush 模組及 schema.sql。獨立檢查升級，不在執行時抓 main。執行期不依賴 npm。此 repo 不部署。最初排程原型來自 LinFamily 設計，Web Crypto 實作改自 DX04L/LinFamily functions/_lib/webpush.js。
2. 每個信任範圍獨立 Worker、D1、Cron、目錄、授權與偏好。禁止跨庫回退。先備份，再套用 schema.sql（相容 v0.1，增加索引與投遞表）。回退前暫停排程並對帳已受理的裝置，舊引擎不識別投遞表。
3. 消費端提供下列介面，確認上線前不得連正式端點。

    import {createWorker} from './worker.mjs'
    import {sendPush} from './webpush.mjs'
    export default createWorker({scope,authorize,devices,send:sendPush})

- scope 為各服務獨立固定識別。env.DB 綁定 D1，env.VAPID 由消費端機密組成 {publicKey,privateKey,subject}。不可寫入 Git。建議每分鐘呼叫 scheduled。確認方案允許所需 D1 查詢及子請求量，監控積壓及 errors。
- authorize(request,env,action,source) 從標頭驗證權杖、服務、會員與權限，回傳 uid，拒絕時回傳 null。request 本文已解析。入口限制大小、流量、跨站及來源權限。list/get 為本人全庫讀權。不得使用前端自行指定的 uid。
- devices(uid,{signal},env) 只回傳本服務已核對歸屬、目前仍同意的 {uid,enabled:true,endpoint,keys,key}，key 等於 VAPID 公鑰。登出換帳號需撤銷。send(subscription,payload,vapid,{signal,ttl,topic},env) 回傳 {ok,status}。webpush.mjs 限定 HTTPS Apple、FCM、Mozilla 三個主機，禁止轉址。預設隱藏內容，preview:true 需自行取得同意。通知點擊由站台處理。
- 跟 Darren 確認第一個試點、私人隔離及鎖屏偏好後再接帳號、授權與部署。關頁鎖屏驗收送達、取消、換帳號、斷網恢復。Core AI 一般提醒仍走原生路由，未更改治理規則，待確認授權與避免重複排程後再接 ChatGPT、GPE、Brain Dump、行事曆及待辦。

## 共用指令

POST /reminders，JSON，範例為不同請求。

    {"action":"set","id":"event-1","rev":1,"source":"calendar","title":"Review API","at":"2030-01-01T21:00:00+08:00"}
    {"action":"get","id":"event-1"}
    {"action":"list","limit":50,"offset":0}
    {"action":"cancel","id":"event-1","rev":2,"source":"calendar"}

同帳號內 id 穩定唯一。重送沿用 rev，改期送完整 set 並遞增 rev。取消保留版本防止舊事件復活。409 先重讀。due 為 UTC 毫秒。client.mjs 的 prepareReminder 接受結構化資料，語音中間結果傳 final:false，時間模糊傳 ambiguous:true。由上游解析使用者時區與夏令時間，缺少偏移或日期無效先澄清。reminderClient(post) 由呼叫端提供已驗證的 POST 函式。只在核對結果為 pending 時告知已排程。失敗不另排原生任務。

## 可靠度與成本

tick 每批最多 20 筆，兩條並行處理路徑，每筆最多同時送四台。drain 每次最多四批，30 秒後不開始下一批，進行中的工作仍可能延長。預設每次目錄或推播等待 5 秒、逾期 1 小時停止補送。待確認服務需求後調整 timeoutMs、maxLateMs。重試間隔 1、2、4、8 分鐘。404/410 記 gone，其他永久拒絕不補送。目錄清理與保留期限由服務端決定。
投遞表按帳號、ID、版本及端點雜湊保留最近結果與次數。accepted 僅代表服務受理。其他終態含 partial、no_device、expired、failed、cancelled。已有外部副作用後若寫庫失敗，重送仍可能重複。Topic 和 tag 降低重複顯示風險。送出中的請求無法撤回。

## 準確度與效率驗收

Node 24 在此目錄執行 npm ci --ignore-scripts，再執行 npm test。Miniflare 僅用於本機測試。涵蓋 SQLite、D1、改期、併發、跨庫隔離、裝置去重、取消、逾時、失效、混語標題、VAPID 簽章與模擬 HTTP。40 筆同時到期 × 2 個端點，舊版每分鐘只取一批時第二批模擬等待 60 秒。改用 drain 後單次本機樣本寫入 1.31 秒，模擬投遞 3.03 秒，80 個唯一組合全部受理。非正式容量或手機延遲保證。
依 Core AI E2E-STD-001，明確指令走確定性流程，語意與時區歧義由入口處理。尚未測語音、AI 或真機。接入時比較中英混語與更正指令的原意保留、澄清次數、使用者操作數、排程確認延遲、到期至真機顯示時間、漏發重複與成本。
設計參考 [BullMQ 重試冪等性](https://docs.bullmq.io/patterns/idempotent-jobs)、[pg-boss](https://github.com/timgit/pg-boss) 的退避及 [web-push](https://github.com/web-push-libs/web-push) 的 TTL 和 Topic。沿用 D1 與既有 Web Crypto，避免新增 Redis、PostgreSQL 或 Node 執行期依賴。
