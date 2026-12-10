# Games Engine｜遊戲引擎專區
共用遊戲模組集中於此，現有 [Arcade v1](../engines/arcade/README.md) 及 [SuperGame](../engines/arcade/supergame.v1.js) 既有路徑保留相容；新消費端固定版本 vendor。不得 runtime 載入私人 repo，不含站台 Firebase 設定或玩家資料。
- core.v1.js：固定步進用 simulation helpers、registry
- shooter.v1.js：射擊三款；physics.v1.js：擋板、向量、賽車；grid.v1.js：迷宮、過河、挖掘、立體方塊；platform.v1.js：平台／梯子三款；blocks.v1.js：七種落下方塊
- viewport.v1.js：Original 固定世界、High Res/SuperGame 擴展世界及 DPR；局中只調畫面、不重新生成關卡，尺寸於新局採用。依遊戲及世界尺寸分榜。
- catalog.v1.js：14 款遊戲資料。皆為自行製作的街機風格改編，非原廠 ROM 或完整原版複刻；複雜原版機制後續可迭代。
契約：registry[engine].create(id,w,h,seed), step(state,dt,input), draw(ctx,state)，input 有 held actions、pressed（單次觸發）、target（可選）。引擎不管理 DOM、生命週期或儲存；宿主負責。
測試與實機驗收分開。既有遊戲及資料不覆蓋。

- `kong.v1.js`：獨立還原 1981 大金剛首個木桶關卡，紅色斜鋼架、梯子、滾桶、頂端救援、像素角色；SuperGame 擴充樓層。`input.v1.js`：共用鍵盤、虛擬實體按鍵、多點觸控及 SuperGame 直接手勢。
- Original 應優先對照原版關卡、視覺比例和獨特機制，不以同類型遊戲取代；未完成的原版機制須列明，不稱原版 ROM。

- `scoreboard.v1.js`、`firebase-adapter.v1.js`、`supergame.v1.js` 由原 `engines/arcade` 固定版帶入專區；舊路徑為相容快照，未刪除。新增原版玩法參考：Space Invaders 堡壘／飛碟、Galaga 捕獲與雙機、Frogger 五個終點、Mario POW、BurgerTime 食材下落、Pole Position 彎道與計時。皆是簡化的 clean-room 重製，不是完整原廠關卡。

- `runtime.v1.js` 與 `arcade-ui.v1.css`：共用完整遊戲生命週期、暫停、恢復、Game Over、Classic/High Res、掌機 D-pad、RWD 控制器及排行榜。`engine.test.cjs`：14 款 × 2 模式 × 3 尺寸模擬；與實機及原作 fidelity 分開驗收。

- 原作差異補強：`pacman.v1.js` 經典 28×31 迷宮、240 豆／4 大力丸、鬼屋、穿越通道、追逐／散開／水果；`mario.v1.js` 原版式無梯子單屏平台、管道、從下撞翻敵人、POW，避免共用平台邏輯造成錯誤玩法；大金剛補錘子，射擊類固定原版編隊，BurgerTime 改為爬梯與胡椒。

## 驗收證據
- LF 第一版 14 × 2 modes × 3 viewport Chromium 與離線、部署 smoke 已通過；原作強化版本的 simulation 與 production 已通過，瀏覽器回歸依 LF Actions 實際結果。
- 確定性路徑檢查：Pac-Man 244/244 豆／大力丸可達；Donkey Kong 無障礙走完六段梯子並救援進入第 2 關。原作相似度、真機及雲端資料仍須另驗，不把 smoke 視為完整原版。
- LF 目前 pin: `8dd27fdfe40b667025c255a2db27de1b60c6d3a7`；source 索引後續更新不代表 consumer 自動升版。

## Adaptive v2 (2026-12-10)
UI names: Original / Adaptive only. Internal mode=super remains backward compatible for URL and score keys. World sizing uses one common scale to preserve stage aspect ratio; no independent width/height caps. Desktop keyboard-only layout, mobile touch controls, Adaptive swipe/drag/tap and opt-in device orientation. Scoreboard is overlay in both orientations. Original retains pixel style but movement is interpolated and fixed-step. Pac-Man Adaptive uses connected randomized maze corridors with loops, food, power pellets, fruits and more enemies. Other game families extend their native world structure, including platform floors, brick fields, shooting formations, roads and block grids; Q*bert Adaptive uses a connected field of isometric tiles. Existing rounds preserve state on resize; new rounds use current stage dimensions. Real sensor availability/permission and device behavior require real-device verification. No old scores removed.

When orientation/fullscreen changes during a round by a material aspect ratio, pause and offer an explicit new full-area round. Continue preserves the existing round (may temporarily letterbox). Ready screen and next round regenerate immediately without a page reload or exiting fullscreen; no silent progress loss. Desktop keeps only keyboard controls; Original touch shell remains available.

Adaptive Pac-Man uses approximately 25 logical pixels per maze tile (rather than 17) to retain readable characters and corridors, and caches the static wall path when Path2D is available. World area still expands to the current aspect ratio.
