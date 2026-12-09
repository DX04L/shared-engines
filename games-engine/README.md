# Games Engine｜遊戲引擎專區
共用遊戲模組集中於此，現有 [Arcade v1](../engines/arcade/README.md) 及 [SuperGame](../engines/arcade/supergame.v1.js) 既有路徑保留相容；新消費端固定版本 vendor。不得 runtime 載入私人 repo，不含站台 Firebase 設定或玩家資料。
- core.v1.js：固定步進用 simulation helpers、registry
- shooter.v1.js：射擊三款；physics.v1.js：擋板、向量、賽車；grid.v1.js：迷宮、過河、挖掘、立體方塊；platform.v1.js：平台／梯子三款；blocks.v1.js：七種落下方塊
- viewport.v1.js：Original 固定世界、High Res/SuperGame 擴展世界及 DPR；局中只調畫面、不重新生成關卡，尺寸於新局採用。依遊戲及世界尺寸分榜。
- catalog.v1.js：14 款遊戲資料。皆為自行製作的街機風格改編，非原廠 ROM 或完整原版複刻；複雜原版機制後續可迭代。
契約：registry[engine].create(id,w,h,seed), step(state,dt,input), draw(ctx,state)，input 有 held actions、pressed（單次觸發）、target（可選）。引擎不管理 DOM、生命週期或儲存；宿主負責。
測試與實機驗收分開。既有遊戲及資料不覆蓋。
