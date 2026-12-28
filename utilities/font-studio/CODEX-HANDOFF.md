# Font Studio — Codex 開發交接與 Purpose Reset
2026-12-14｜Owner 已確認方向｜研究階段｜本文件優先於舊版開發計畫

> **2026-12-15 Owner 決議：PARKED。** 本交接只供歷史追溯，不可依下方舊指令自動開發、修復、發布或執行 AI。下一次 Owner 明確重啟時，先讀 [Ideas Incubator / Font Studio](https://github.com/DX04L/ideas-incubator/blob/main/apps/font-studio/TODO.md)，討論 Hybrid + FontDiffuser 方案 A/B/C，重新批准選型。保留所有研究、分支與測試；LF 下架 PR #219 已合併；正式部署另行驗證。

## 1. Purpose（最高準則）

使用者提供一份或多份圖片／影像文件（手寫、書法、古籍或印刷字樣），系統拆解其中可用的筆畫，理解並盡可能保留原稿的筆鋒、粗細、曲率、起收筆、自然變化與整體風格，將這些筆畫套用至結構相似且授權適當的中文字形骨架，重新組裝出新的、可安裝的字型。

即使無法完全還原原稿，也必須讓人一眼看出生成字體正在模仿哪一種原稿風格。寧可有適度不一致，也不能退化成毫無個性的普通楷體。辨識文字不是目的，筆畫學習才是核心；OCR 可輔助，不得成為強制前置條件。自動化是達成品質及效率的手段，不是排除 AI 的目標。需要 AI 的理解、推論、重繪與審核，就透過既有 AI API Engine 執行。

Purpose 優先於既有架構、程式碼、測試數量及沉沒成本。允許推翻無效實作，保留有用資產與回復點。不得以缺字率低、測試綠燈或生成字數多，取代風格驗收。參照 Core AI 的 governance/methods/CORE.METHOD.PURPOSE-FIRST.000021.md。

## 2. 正本與接續起點

- 核心正本：DX04L/shared-engines，utilities/font-studio/README.md、本文件（CODEX-HANDOFF.md）。基線 main：2b1c2506ca925d37bfc6ea481d4747594fef1478（本次文件提交前）。
- LF adapter：DX04L/LinFamily，font-studio/README.md、index.html、studio.js、engine.js、source-proof-worker.js、source-proof/。基線 main：3c9563fd757fcfaa38ddc43f356bf76001c2fa9e（PR #212 合併）。
- 使用入口：https://linfamily.pages.dev/font-studio/ 。先讀兩個 repo 最新 main，不要 checkout 過期 PR 作為正本；比對新提交並保留其他工作者的改動。
- Core AI：DX04L/core-AI 的 governance/methods/CORE.METHOD.PURPOSE-FIRST.000021.md、development/guidelines/16-change-release.md、17-development-workflow.md。
- 舊 COMPLETION-HANDOFF.md 及 README 歷史段落僅供追溯；本文件的新 Purpose、優先順序與研究發布決議優先。不得另建 Font Studio repo。

## 3. 目前真實進度及使用者驗收

Classic Preview 4：可走既有 TTF 輸出流程，仍以成對字樣、基礎字型、半徑比例、局部變形及品質防護為主。正常化至 160px、方向中位數與平滑、回退強度 1/.75/.5/.25/0，使某些原稿特色流失；0 代表沿用基礎字形。使用者明確否定其 Bland/Boring 效果。保留為比較與回退路徑，不能當作新架構。

Source-first 試樣（目前 LF main 為 v0.3）：不依賴 OCR，以原稿獨立橫／豎筆畫重組一二三十工王六字；不輸出 TTF，也不寫入共用字型庫。PR #207 引入引擎切換；PR #211 引入 v0.2 四倍灰階插值、768px 輸出及篩選；PR #212 引入 v0.3 中心線與粗細分離、短尺度抖動平滑及輪廓重繪。README 記錄 v0.3 15/15 項本機合成測試通過，JS 語法通過；不是實際 AI 推論或真實原稿的風格驗收。

使用者已實際看過 v0.1、v0.2 網頁試樣：前者像素顆粒嚴重且誤將部分連接字塊當豎筆；後者外觀改善但仍有不自然抖動、樣本不足、筆畫過度工整及自然粗細變化不足。尚無 v0.3 使用者驗收證據，亦未核實其線上部署 SHA。原始手稿未在本次工作環境取得，僅有 UI 截圖；不能宣稱已驗證原稿解析度或重建準確度。

已完成的研究包括 ink/colour、thin evidence、page scale、stroke geometry/body、geometry profile、connected geometry、stroke patch 等；過去數據見 README。這些是研究元件，不代表已完成語意筆畫拆解、AI 風格學習、完整 Source-first TTF 或真正超解析度。

## 4. 保留、重構、放棄

保留或重新驗證：照片輸入、原圖保存、可選 OCR、墨跡/格線分離、局部灰階取樣、輪廓與中心線工具、結構/拓撲及覆蓋檢查、授權字庫、FontTools 編譯、字體名稱、下載/試寫、既有 LF 登入和共用字型庫、版本與回滾機制。既有研究模組只在能證明服務 Purpose 時重用。

重構：source_proof.py、source_resolution.py、source_redraw.py 可作比較基線，但不應限制新引擎只能做獨立橫豎筆或固定六字。建立真正 Source Stroke Library 與 structure-only placement。不要將原稿像素直接拉長拼貼，也不要全筆畫統一粗細或每個位置反覆套同一模板。

停止作為主路徑：強制 OCR/逐字校正、以基礎字型的筆畫輪廓或粗細為權威、單靠全局剪切與半徑倍率、為了過品質防護而退回普通楷體、只做合成測試卻不交付可目視成果。不得無條件刪除所有安全檢查或舊程式；先隔離、比較、再移除已證實無用部分。

## 5. 新架構：Hybrid AI Source-first

1. Source intake / Image Enhancement：保留原圖與來源座標；自動檢查字塊有效像素、模糊、背景、方向，對局部做增強與必要超解析度。高解析度輸入不必強制放大整頁；插值不等於恢復真細節。AI 推測的細節需標記，不得假稱原稿證據。
2. AI Stroke & Style Learning：多模態 AI 觀察整體風格與局部高解析裁圖，判斷墨跡、筆畫種類、連筆/交叉、起收筆、粗細變化及哪些抖動屬瑕疵。程式提取真實輪廓；AI 輔助拆解與重繪缺口。不必知道每個原稿字的 Unicode；標記觀察、推論、不確定，靜態影像不能確知筆順或筆壓。
3. Source Stroke Library + Style Profile：保存來源定位、筆畫種類、中心線與左右非對稱輪廓、筆鋒、源尺度及長短/粗細關係、自然變體、信心、AI/演算法版本。避免平均化；可重用、可修正、可追溯。先設計最小可驗證資料格式；不是要求現在建立完整大型平台。
4. Skeleton Engine：選用授權合適且結構相近的參考字形或語意 stroke guides；只提供字形結構、部件配置、筆畫位置、相接關係。不可把參考字型的筆畫粗細、筆鋒或外輪廓帶入新風格。針對書體與結構評估既有 guides/字庫，不預設永遠使用楷體。
5. Automated Reconstruction：AI 完成筆畫庫後，由程式快速批次套用至骨架；保留原稿的粗細、筆鋒、自然變化及適當字形留白。使用來源衍生輪廓/曲線，依結構做有界變形，而非基礎筆畫乘倍率。修正失敗時標記未完成，不得默默換成基礎字體。
6. AI Review + Refinement：先以程式檢查所有字形的缺筆、輪廓、結構、裁切及 cmap，再將生成字樣分批交由 AI 逐格審查原稿風格、筆畫及可讀性。實測批次大小及漏判率，保留未審與不確定項目。AI 回傳可定位到字/筆畫族的修改建議，由程式重新生成，再複審。共通問題修正筆畫庫並重生受影響字；個別問題才逐字微調。限制迴圈次數、用量與錯誤重試。不能用 AI 自評代替使用者目視驗收。
7. Font Compiler：先小字集 TTF proof，確認可安裝/試寫與風格，再擴至教育部 4,808、13,000 字。記錄實際覆蓋、未審、失敗及替代字形；不把系統 fallback 認作成功生成。

建議保存四類資產：Source Library、Stroke Library、Style Profile、Generated Font；沿用現有權限與 local-first 策略。現階段共用庫契約只同步 TTF，不自行將原圖、筆畫資料或報告改成雲端共用；另有持久化需求時先按現有治理設計。

## 6. AI API 接入：優先重用既有 Gateway

已查閱 DX04L/shared-engines/components/ai-gateway/README.md、ai-gateway.v1.js 與 LF/functions/_lib/AI-GATEWAY-SOURCE.md。現有 callAI(env, options)、isAIConfigured(env)、模型配置、timeout、accept 驗證、why 失敗碼、AI_USAGE 記錄皆應重用。LF vendor 位於 functions/_lib/ai-gateway.js，來源正本在 Shared Engines。現有 provider adapter 只實作 Gemini；parts 目前只將 audio 映射 inlineData，其餘映射 text，沒有圖片 inlineData 支援。這是確定的程式碼缺口，不是現成視覺 API。已配置金鑰、模型的視覺能力及實際可用額度尚未確認。

Codex 的 P0：
- 查現有 LF AI endpoint 的 server-side 驗證、授權、payload 限制及測試；沿用架構，新增 Font Studio 專用 task/endpoint，不在前端放金鑰或直接 fetch 供應商。
- 在正本 Gateway 加入向後相容、明確的 image MIME/base64 parts 支援及大小/格式限制；用 mock 驗證文字、音訊不退化、圖片序列化及錯誤處理，再同步鎖定 revision 到 LF。共享 Gateway 影響已開放 App，必須通過適用回歸測試才合併。
- 用現有已授權 provider/model 執行小規模視覺能力驗證：原圖或裁圖 + JSON 結構化回應。設計 style-analysis、stroke-analysis、style-review 的最小 schema；accept 驗證座標、範圍、筆畫種類、證據及合法修正指令；模型結果不可直接當可執行程式。
- 原圖傳送外部 AI 前明確告知並取得適當同意，預設本機；採最小裁圖、避免記錄內容/金鑰、限額及錯誤清楚回報。不得自行啟用付費超額或更換未知資料處理條款的供應商。
- 視覺理解與直接影像生成/超解析度是不同能力；現有 Gateway 回傳文字，先驗證模型能否提供有效結構化輪廓/筆畫描述，再評估是否需要額外影像模型。不可將 JSON 生成能力宣稱為真 AI 重繪。
- 目前不新建 API 管控中樞、不全面串接其他供應商、不重做金鑰管理。未來多 API 中樞、供應商切換與用量管理另案；保留 adapter 擴充介面即可。

## 7. 實作次序與驗收

P0-A：實際接通現有 Gateway 的影像能力；建立一個可重現的 AI 筆畫/風格分析 proof，包含原稿 crop、AI 判斷、證據/推論標示及版本。若金鑰/額度/授權缺失，清楚列 BLOCKED，不把 mock 當 AI 成功。
P0-B：以多種原稿（細筆、粗毛筆、較不規則手寫、低解析掃描）建立少量多類筆畫及自然變體；直接展示原稿、裁圖、筆畫重繪及對照。原稿品質不夠時提示裁圖或補充資料，不強造筆畫。
P1：以 structure-only guides 產生小批字（約 20–30 字起，含不同結構與未見字，數量不是硬門檻），提供同一原稿、Classic、Hybrid 的對比與 AI 審核修正。先可視成果、後大字庫。逐步接小批 TTF、約 100 字、4,808、13,000。
P2：改進效率、快取、可追溯的 checkpoint 與可重用筆畫庫；依測得的瓶頸再做，不先擴大基礎設施。

最終驗收：一眼辨得出模仿來源、粗細/筆鋒/曲率有原稿特色、清楚不鋸齒且無不必要抖動、自然變化而非複製或統一粗細、未見字能延續風格、結構可辨識、有效輪廓、實際 TTF 可安裝與試寫。使用者驗收成果，不要求他逐字教 AI 或審底層算法；AI 自行做技術檢查。合成測試、獨立 holdout、實際原稿及瀏覽器驗收分開紀錄。未完成不標完成。

## 8. 發布規則與交付

Font Studio 尚未開放，Owner 已授權研究 preview 可直接提交/合併 main；有新可試用成果就整合到原入口，保留 Classic 與 Hybrid/Source-first 切換，不必等全部產品驗收。保持會員授權、不改其他 App、不擅自放寬 Firebase 或 API 權限；有分支保護則走 PR 合併，不 force push、不繞門禁。共用 Gateway 或已開放的 Hymn 等系統適用嚴格回歸門檻。研究允許未完成，但必須明確標示，不能假稱部署或品質已通過。

Codex 每輪完成：更新 canonical README 的「目前進度」和 LF README 的 adapter 版本/來源 SHA，列出實際測試、未驗證、已合併、部署與使用者驗收狀態、下一步及回退點。README 必須是下一個 AI 可直接續作的入口，不依靠聊天記憶。保持最新結果在前、歷史在後。先讀 main，再工作；不用因之前的研究量而勉強保留無用方案。
