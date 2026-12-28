# PHOTO-INPUT-001｜Photo Input 共用元件

狀態：1.0.0-candidate（2026-12-13，已實作，實機驗收待完成）。規則正本：[Core AI 10-ui-reference.md](https://github.com/DX04L/core-AI/blob/main/development/guidelines/10-ui-reference.md)。

## 元件責任
統一照片／相機入口，提供多選、拖放、剪貼簿圖片、預覽、移除、拍照後必有可確認/取消的 Crop；一般照片可選裁切。所有來源統一回傳有序照片集合，保留原始檔及裁切版本。宿主負責用途、資料上傳、OCR、權限、數量限制及保存，元件不自動連外。不把候選視為正式版。

## 開發與遷移計畫
- 先檢查既有上傳元件、原生 file input / capture / paste / drag-and-drop / Canvas，以及成熟可及性裁切元件；比較授權、EXIF、記憶體、HEIC 支援及行動相容性。優先原生能力，保留不支援時的選檔回退。
- 先獨立 fixture、測試輸入正規化、排序、取消、裁切輸出、資源釋放和錯誤；再測 Chromium/Firefox/WebKit、Android Chrome/Brave PWA、iOS 相簿與相機；不可將模擬事件視為實機相機驗收。
- 第一導入候選：LF Font Studio v0.4。2026-12-13 唯讀確認 main 的 font-studio/index.html 使用分開的 file/camera input，沒有 multiple；studio.js 只取 files[0]。多圖如何合併 OCR／字形樣本需先確認產品資料契約，保留現有單張流程與本機隱私。尚未變更正式站。
- 後續盤點 Quick Drop、教育考卷、其他 LF/DX/YA/SR 的照片入口。各宿主依 CHANGE-STD-001 列清單、取得必要 UI 授權、測試、鎖定版本及保留回退。現階段不搬移現有程式、不變更資料或權限。

## 登錄
ID: photo-input；分類 components；版本：1.0.0-candidate；依賴候選：Browser DOM、File/Blob、Canvas、剪貼簿事件、系統相機；測試：見下方證據；正式 consumers：LF Font Studio 候選。

## v1 實作與驗收
`photo-input.v1.js` 使用原生檔案/剪貼簿/拖放/Canvas；四邊滑桿可預覽裁切，拍照自動開啟裁切。使用 `mountPhotoInput(root,{onChange,onError})`，回傳 `setDisabled/getItems/isEditing/destroy`；宿主決定目前樣本如何使用。

2026-12-13 built-in JS runtime: exact shared/LF blob parity, syntax, crop geometry/type validation, and simulated DOM multi-select, source menu, drop/paste, text field protection, thumbnail selection, camera auto-crop, apply/cancel, disabled guard, removal and resource cleanup passed. Real browser, camera hardware, PWA, full OCR/font generation and production deployment not verified; GitHub checkout blocked by container DNS. GitHub Actions not relied on.

Font Studio 現在可同時保留多張樣本，逐張選擇生成；引擎仍是一張樣本一次，不自動合併不同照片。尚未驗證多張合併 OCR 或字形品質。
