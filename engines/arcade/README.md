# Arcade Engine v1.0.0 candidate (ARCADE-ENGINE-001)
Source: LF `games/arcade-shared.js/css` at 161f3343578d69b81cd0d6b793551760c944b1b0. Standard: [GAME-STD-001](https://github.com/DX04L/core-AI/blob/main/development/guidelines/15-games.md).
- `arcade.v1.js`: browser viewport / fullscreen, named local TOP 10, optional cloud adapter, offline pending scores, score dialog and sidebar.
- `arcade.v1.css`: responsive layout with game-specific CSS hooks; classic maze keeps square cells, brick-breaker uses full stage. Host owns actual game physics, state, markup, icons, PWA scope.
- `firebase-adapter.v1.js`: optional adapter; host passes public Firebase config, appName, collectionName(id), optional SDK loader. Engine is local-only without an adapter. No site config or user data in this repository.
## Contract
Load CSS/JS locally from a pinned revision. Browser global ArcadeEngine.init({id,canvas,resize(w,h,dpr,ctx),onPause,onResume,isPlaying,storagePrefix,cloudAdapter?}) returns {finish(score),fit(),dialogOpen()}. Host supplies IDs stage, fullscreen, board-toggle, board-close, board-list, board-status, score-dialog, score-form, record-score, player-name, skip-score. See LF games/pac-man and brick-breaker for markup. Init once per game page. Cloud adapter read(id,limit) returns rows; subscribe(id,limit,onRows,onError) returns unsubscribe; writeBest(id,{name,score}) must keep the best. Score data is client-submitted, not anti-cheat verified.
Storage keys preserve original LF data when storagePrefix='lf-arcade-'. Separate collections are host-defined; do not merge scores across modes. Existing LF cloud key is UID + lowercase name; local presentation deduplicates by display name, and cloud top-ten is limited before deduplication. Unique global display names / server-side ranking are not guaranteed.
## Tests and acceptance
Run node --test engines/arcade/arcade.test.cjs. Source syntax and mock adapter checks are not real-device or live Firebase verification. Consumer pilot must check portrait/landscape, fullscreen, offline and game state preservation. No runtime requests to private Shared Engines. Existing LF games and data remain authoritative until consumer verification.
## Optional SuperGame
`supergame.v1.js`: opt-in mode URL, fixed-scale world sizing, connected procedural maze, platform floor geometry, runner camera and local separated score utility. Host chooses when a geometry change takes effect; fixed mazes/platforms lock geometry for a run/level to preserve state. Runner can expand camera on resize. No classic score writes from expanded modes until a separate cloud ruleset is authorized. Run `node --test engines/arcade/supergame.test.cjs`.

## 2026-12-10 專區整合
新 Retro Arcade 共用引擎正本集中在 [games-engine](../../games-engine/README.md)；本路徑保留為舊 LF／pilot 相容快照，不再新增分散的遊戲引擎。不得刪除既有 pin 或搬動 consumer 路徑，待逐站驗收。
