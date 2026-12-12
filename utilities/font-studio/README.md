# Font Studio v0.4 — 繁體中文技術驗證版

私人預覽、字表授權、驗收與目前限制見 [PREVIEW.md](PREVIEW.md)。下方保留原型使用與歷史紀錄。
狀態：High Priority / Pilot，尚未正式部署。目標：一張手寫照片輸入，自動比對骨架、抽取筆畫風格、生成含未見字的可安裝 TTF。先繁體中文，多語言保留擴充。

## 使用
Python 3.10+，使用明確授權允許修改及衍生的字體，未內附任何字體。
```sh
python -m pip install -r requirements.txt
python local_app.py --base "C:/path/to/your-licensed-font.ttf" --base "C:/path/to/another-licensed-font.otf"
```
開啟 http://127.0.0.1:8765 。上傳水平排列、背景乾淨、字距明顯的照片。可手動確認文字；留白需另裝 Tesseract chi_tra 模型及 PATH。TTC 指定 path.ttc::3（face index 須確認）。僅本機 loopback，勿公開部署。
```sh
python font_studio.py photo.png --text 永木林森天地 --base base1.ttf --base base2.otf --out Pilot.ttf
python -m unittest -v test_pilot
```

## 已知限制與驗收
目前只做輪廓細化、中心線距離、方向性粗細比例轉移，尚非語意筆畫拆解或個人筆跡學習。原始樣本向量化，其餘字由基礎骨架推算。候選字庫覆蓋優先、再比較骨架距離。字數不符拒絕猜測。未接入 Gemini、方寸、Shared OCR 或 AI Gateway，未驗證真實手寫與 Windows/macOS 安裝。原型紀錄：使用 Noto CJK 合成樣本六字、兩候選骨架測試：104 字（98 個未見字），指定字集零缺字，TTFont 重新讀取及 Pillow 渲染通過。測試環境需有對應 Noto TTC 或設定 FONT_STUDIO_TEST_SANS、FONT_STUDIO_TEST_SERIF；預設 face index 3。

## 下一階段
1. 比較方寸 FANGCUN / GlyphWiki KAGE / Make Me a Hanzi，固定版本及授權；重用成熟工具。
2. 筆順約束對齊、筆鋒曲率、壓力代理特徵、結構與連筆；靜態照片不能確定真實筆壓或筆順。
3. 真實筆跡 holdout 測試，先品質再擴充 4,808/約 13,000 字；報告缺字、風格未轉換與輪廓錯誤。
4. Local First；Google Shared API 僅在有需要、免費額度及使用者同意時用於低信心辨識；不逐字呼叫，不放金鑰。
5. 本目錄為唯一維護正本；不建立獨立 Font Studio repo 或 Firebase 專案。LF Apps、DX、YA、SR、Hymn、eBook 等站台按需使用版本鎖定的共用模組；入口與權限由各站 adapter 負責。現有 Shared OCR 與 AI Gateway 優先重用，尚未整合。不得改動既有站台，任何 UI 修改先提案。

研究參考：https://github.com/beastt1992/fangcuntw 、https://github.com/skishore/makemeahanzi 、https://glyphwiki.org/ 、https://github.com/fonttools/fonttools 。各來源授權須分別審核。

## 維護與來源
穩定 ID：`font-studio`；版本 `0.4.0-candidate`。2026-12-12 依使用者指示直接將維護正本定位在 Shared Engines utilities。來源 DX04L/ideas-incubator@676eea3c8030f61bd825d651bb2028c4a88dc01f（核心、依賴及測試檔位元組一致）。本機 UI adapter 由原型補入並加強 Host 驗證，尚需重新驗收。公開庫僅放程式與合成測試，不放使用者照片、字體檔、金鑰或生成結果。舊來源僅為歷史快照。瀏覽器純靜態版本尚待研究，不宣稱已部署。

## v0.2 2026-12-12
新增 `stroke_style.py`：四個不分書寫方向的局部筆畫角度、端點／中段半徑、樣本支持數及低支持回退；以新 profile 生成未見字，保留原報告 width_ratio 欄位。不是筆順、真實筆壓或語意筆畫辨識。局部測試 `python -m unittest -v test_stroke_style test_pilot`：4/4 通過；104 字、98 未見、零缺字。`python stress_test.py --base /usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc --count 1000`：1,000 字（994 未見），零缺字、零空輪廓、TTF 567,660 bytes，約 7.34 秒。4,808 字測試在執行環境時間限制內未完成，不列為通過；均為基礎字體合成樣本，非教育部正式字表、非真實手寫驗收。真實照片筆跡相似度、完整字庫、網站部署與 OCR/AI 串接仍待驗收。

## v0.3
新增保守全局斜度估測，配對骨架以中位誤差比較候選 shear，至少三字且改善超過門檻才套用；不聲稱筆順、語意筆畫或個人字形完全還原。本機合成測試 5/5 通過（104 字、98 未見、零缺字）；4,808 字批次仍逾時，未通過。需補真實手寫及大字庫驗收。

## 2026-12-12 後續 CI 與 v0.4
v0.3 CI #48909993498 通過 5/5 及抽樣 4,808／13,000 字（零缺字、零空輪廓），非正式字表。v0.4 增加選配 `--guard-topology`、低信心 OCR 拒絕與字距安全分組、`--all-cjk`（所選基礎字體 BMP CJK U+3400–U+9FFF）及 local_app 的 `--target-file` 選項。低信心不盲目生成。11 項本機合成測試通過；14 字 subset 模式完整。新 CI/HTTP 驗收看最新 run。真實手寫風格、正式字表及部署仍未完成。完整開發與集中驗收規格：[COMPLETION-HANDOFF.md](COMPLETION-HANDOFF.md)。
