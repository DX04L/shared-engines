# Health Records｜健康紀錄共用格式

血壓與體重的欄位、數值範圍、驗證和「同一次量測」的判斷。Vital-X 與 Nexus Identity 共用，避免兩邊各寫一份而無法同步。同步規則見 core-AI `SYNC-STD-001`。

- 穩定 ID：`health-records`，v1.0.0 candidate。單一檔案 `health-records.v1.mjs`，無依賴，可用於瀏覽器、Cloudflare Workers 和 Node。
- 不含：畫面、資料庫、網路、真實資料、醫療判讀。數值範圍只用來擋掉明顯輸入錯誤。

## 使用方式
使用端保存**完全相同的副本**，旁邊放 `health-records.SOURCE.json`，記錄來源 commit 和檔案的 git blob 編號，並用測試核對。不要直接修改副本，也不要在執行時向本 repo 抓檔案。

## 修改順序
1. 在這裡修改。欄位有增減或意義改變時，`FORMAT` 加 1；測試會檢查有沒有漏改。
2. 所有使用端都更新副本並上線。同步兩端的 `FORMAT` 不同時，會先停止同步，不會寫壞資料。
3. 兩端都上線後，才開始寫入新欄位。

用藥與看診開始同步時，也加在這裡。

## 測試
`node --test engines/health-records/test.mjs`
