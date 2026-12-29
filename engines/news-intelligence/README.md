# News Intelligence Engine｜共用新聞候選引擎

ID `news-intelligence-engine`｜版本 `1.0.0-candidate`｜狀態 candidate（未接正式排程）

一支 Python 3 標準函式庫程式（`news_engine.py`），零外部套件。讀公開 RSS／Atom，產出「候選」JSON 給 GPT 或編輯查證。**不呼叫 AI、不判斷真偽、不發布新聞。** 每一列都是 `verification: candidate_only`。

第一個使用者：[DX04L/Renee `news-intelligence-engine`](https://github.com/DX04L/Renee/tree/main/news-intelligence-engine) 的三個 profile（台韓日新聞雷達、韓日生活新聞、每週活動雷達）。各產品只放 profile 設定檔與薄薄一層 runner，引擎本身以固定版本複製（vendoring）過去，並用 lock 檔記錄 Git blob SHA。

## 引擎負責 / 產品負責

| 引擎（共用） | 產品 profile（各自） |
| --- | --- |
| 抓取（逾時、2 MB 上限、只收 http/https、不帶帳密） | 來源清單、查詢字、語言、國家 |
| RSS 與 Atom（含 YouTube 頻道 feed）解析 | 時間窗（`maxAgeHours`、Google News `window`） |
| Google News 頁首與搜尋 URL 組裝（自動編碼） | 主題標籤 `tags`、排除提示 `excludeHints` |
| 時間過濾、同一 guid 去重、跨媒體同標題去重（`alsoReportedBy`） | 影片政策 `videoPolicy` |
| 增量比對 `change`: new / updated / unchanged | 驗收門檻 `acceptance` |
| 單一來源失敗不中斷、備援來源只試一次；同一主機請求間隔 `minIntervalSeconds`（只拉開間隔，不重試 429） | 輸出欄位 `columns`、請求間隔與並行數 `maxWorkers` |
| 來源健康 `sourceHealth`、`degraded`、`coverage` | 日期線索天數 `dateHintDays` |
| 影片偵測（只在 feed 或網址能證明時標 `video`，否則 `unknown`） | |
| 標題中的日期線索 `dateHints`（只是線索） | |
| 精簡輸出 `columns/rows`、`runId`、時間戳、fixture 模式 | |

不做：熱度排名、真偽查證、影片內容判斷、專題價值判斷、全文抓取。這些仍由 GPT／編輯負責。關鍵字只產生標籤和提示，**不作為唯一淘汰門檻**；`excludeHints` 與 `videoPolicy: only` 只加 `flags`，不刪資料。

## 使用

```bash
python3 news_engine.py --config profile.json --stdout          # 精簡 JSON 到 stdout，不寫檔
python3 news_engine.py --config profile.json --out full.json --brief-out brief.json --previous full.json
python3 news_engine.py --config profile.json --fixtures DIR --stdout   # 離線：讀 DIR/<sourceId>.xml
python3 news_engine.py --config profile.json --check-config     # 只檢查設定
```

結束碼：`0` 驗收通過；`2` 驗收未過（`acceptance.reasons` 列出缺什麼）；`1` 設定錯誤。fixture 模式輸出帶 `fixtureMode: true`，是測試資料，不是新聞。

## Profile 設定

```json
{
  "profile": "lifestyle",
  "maxAgeHours": 168,
  "utcOffsetHours": 8,
  "countries": ["JP", "KR"],
  "kinds": ["news"],
  "emptyIsDegraded": false,
  "videoPolicy": "prefer",
  "maxWorkers": 2,
  "minIntervalSeconds": 1.5,
  "dateHintDays": 7,
  "tags": {"food": ["グルメ", "맛집"]},
  "excludeHints": {"entertainment": ["アイドル", "아이돌"]},
  "acceptance": {"minNewsPerCountry": {}, "minPerCountry": {"JP": 4}, "minPerTag": {"food": 1}, "minTotal": 8},
  "columns": ["country", "title", "publisher", "publishedAt", "candidateUrl", "tags", "flags", "videoStatus"],
  "sources": [
    {"id": "jp-food", "country": "JP", "language": "ja", "type": "googleNews", "query": "行列 グルメ", "window": "3d", "limit": 10},
    {"id": "jp-ann", "country": "JP", "type": "youtubeChannel", "channelId": "<已核實的頻道 ID>", "media": "video"},
    {"id": "tw-news", "country": "TW", "url": "https://…/rss", "fallback": {"id": "tw-alt", "url": "https://…/rss"}}
  ]
}
```

來源 `type`：`url`（預設）、`googleNews`（`query` 可省略＝頭條；`window` 例 `3d`；`hl/gl/ceid` 可覆寫）、`youtubeChannel`（`channelId`）。頻道 ID 必須先核實，不可猜。

## 測試

```bash
python3 -m unittest -v      # 在本資料夾；全部離線，用合成 XML
```

CI：`.github/workflows/news-intelligence-engine.yml`（PR 觸發，只跑離線單元測試）。實際外網抓取的 smoke 在消費端 repo 執行。

## 相容性

- 輸出 `schemaVersion: 1`。對 Renee v0 collector 的變更：標題會去掉 Google News 附加的「 - 媒體名」；跨媒體同標題只留第一筆並記 `alsoReportedBy`；新增 `engine`、`acceptance`、`tags`、`flags` 欄位。預設 `columns` 與 v0 相同。
- 來源與 `a91bfe3` 版 Renee collector 的解析、備援、增量、健康邏輯等價，由單元測試覆蓋。

## 版本與複製

消費端以固定 commit 複製 `news_engine.py`，並在自己的 `shared-engines-lock.json` 記錄 `revision` 與 Git blob SHA-1；消費端測試會核對兩者一致。更新引擎＝在此改、測、合併後，再到消費端更新複本與 lock。
