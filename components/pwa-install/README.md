# pwa-install（共用「安裝成桌面／主畫面 App」按鈕）

- ID：`pwa-install`｜版本 1.0.0-candidate｜狀態：候選，待實機驗收（先接快樂小學堂）。
- 來源：整理自 LF `index.html`（`lfInstallBtn`）與 DX `index.html`（`installAppBtn`、`triggerPwaInstall`）的現行做法，行為不變。
- 做什麼：接住 `beforeinstallprompt`；按下直接跳原生安裝；裝完或從 App 開啟就隱藏按鈕；不能直接裝（iPhone、Brave、LINE／FB／IG 內建瀏覽器、提示失敗）跳說明視窗，依裝置寫步驟。
- 用法：`<script src="pwa-install.v1.js"></script>` 放 `<head>`，再 `ClcPwaInstall.mount({ into: '#右上角容器', appName: '站名', storageKey: '站名前綴_installed' })`；也可傳 `button` 用現成按鈕。
- 站台自備：manifest、有 fetch 處理的 service worker、圖示。本檔不碰登入、不連網、無相依。
- 取用方式：固定 revision vendor 進站台（不用 runtime CDN）。消費端：快樂小學堂（LinFamily `shared/pwa/`）。
- 待辦：LF、DX、YA、SR 現在各寫一份，改到時換成這個。
