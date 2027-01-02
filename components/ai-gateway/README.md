# ai-gateway（共用「呼叫 AI」閘道）

- ID：`ai-gateway`｜版本 1.0.0-candidate｜狀態：候選。2026-12-07 起 LinFamily 所有 AI 功能都走這裡。
- **為什麼**：以前每個功能各自寫死 Gemini 網址、模型名單與金鑰判斷。現在換供應商、換金鑰、換模型、看用量，只改這一處。
- **開發原則（必讀）**：任何要呼叫 AI 的功能，**一律用 `callAI(env, {...})`**，不要自己 `fetch` 供應商網址，也不要自己判斷 `GEMINI_API_KEY`（用 `isAIConfigured(env)`）。要優化（重試、換模型、快取、用量）都從這裡改，所有站同時受益。
- 用法與參數：見 `ai-gateway.v1.js` 檔頭註解。回傳 `{ok,value,text,model,why,errors,usage}`；`why`：not_configured／provider／quota／key／model／service／timeout／bad_output，前端可直接用來顯示真正的失敗原因。
- 環境變數（可選）：`AI_PROVIDER`（預設 gemini）、`GEMINI_API_KEY`、`AI_MODELS`（逗號分隔，覆蓋各功能的模型名單）、`AI_USAGE`（KV 綁定，有綁就累計每日用量 `u:YYYY-MM-DD:功能名 → {calls,fail,in,out}`）。每次呼叫也會在 log 印一行 `{"ai":功能名,...}`。
- 測試：`node components/ai-gateway/ai-gateway.test.mjs`。消費端另有行為測試（LinFamily `tests/ai-endpoints.test.mjs`）。
- 取用方式：固定 revision vendor 進站台（LinFamily：`functions/_lib/ai-gateway.js`）。
- **已接**：LinFamily 的 learn-coach、learn-ciquan、pinky、reading-ai（含語音轉文字，scripture-explain 與 pinky-assistant 經由它）。
- **還沒接**：`clc-dx04/_worker.js`（DX 的 AI 功能，另一個 repo、另一個部署，要另外搬）。
- **之後**：後台（新增／切換 API、看 token 用量）讀 `AI_USAGE`；見 ideas-incubator linfamily TODO。

## Account access extension v1 (candidate, 2026-12-29)

`account-access.v1.mjs` is a server-only companion to `ai-gateway.v1.js` for BYOK and explicitly authorized shared AI quota. It is not a second provider gateway and does not change existing consumers.

```js
import { callAccountAI } from './account-access.v1.mjs';
const result = await callAccountAI(
  verifiedAccount, // { uid, active, eligible, sharedAi } from trusted server, NOT browser
  { personalEnv, sharedEnv, reserveShared },
  validatedOptions, // ordinary callAI options; model allowlist, limits and task set by host
);
```

- `personalEnv(uid)` loads that uid's server-only decrypted provider environment; return exactly null when absent. An invalid/failed personal credential never silently spends the owner's quota.
- `sharedEnv()` loads the app owner's server-only provider environment. It is called only for active, eligible accounts explicitly granted shared AI.
- `reserveShared(uid)` is supplied by the host; it must atomically enforce both per-account and global request budget (return true/false; throw if unavailable). A failure never calls a shared provider.
- Eligibility is a host-enforced service/terms decision; missing eligibility is denied before credentials are read. This module does not verify tokens, store credentials or manage account state; adapters must handle verified identity, revocation, encrypted vault, key testing and provider restrictions. No live API is enabled by this addition.
- Results include source (personal/shared/none), normalized why, model, text/value and usage, never provider error details or credential objects. No raw provider exceptions are logged by this extension.
- Version `1.0.0-candidate`; intended first consumer Cozy Reader, not yet integrated. Pin BOTH `ai-gateway.v1.js` and `account-access.v1.mjs` from the same immutable revision, preserving relative paths. Use the consumer lock's source paths/revision/blob hashes. App-only credential adapters and API endpoints stay in their owning repos.
- Test: `node components/ai-gateway/account-access.test.mjs` (mock provider; account separation, fail-closed eligibility, shared quota, invalid credential and exception handling). No production account/API or Firestore transaction adapter has been tested.
