# Font Studio v0.4 私人預覽與驗收

延續 15f920e，基準 main 為 366747e。保留原本 CLI、loopback 工具和全 BMP CJK 選項。私人預覽需要有身分驗證的上游，僅一個 Gunicorn worker，多執行緒輪詢。不要直接對外公開。

## 重現

Ubuntu 24.04、Python 3.12、fonts-noto-cjk、Tesseract、Chromium 或 Chrome。從本目錄執行，另開終端跑測試時也要設定相同的環境變數。

```sh
python -m pip install -r requirements-preview.txt
export TESSDATA_PREFIX="$(mktemp -d)"
export HANZI_DATA="$TESSDATA_PREFIX/package"
sh prepare-data.sh "$TESSDATA_PREFIX"
python -m gunicorn --no-control-socket -b 127.0.0.1:3000 --threads 4 preview:app
# 另開終端
python -m unittest discover -v
python browser_check.py
SCOPE=extended python browser_check.py
python check_release.py
```

選圖後在瀏覽器縮圖、灰階、二值化並去除照片中繼資料。明確送出後，黑白圖與文字進入私人預覽，會在記憶體中處理。生成過程的字型和報告使用暫存目錄，完成後清除。前端取得字型後刪除工作，失聯工作 20 分鐘後自動清除。取消為合作式，分字、擬合或寫檔中會等目前步驟結束。一次一個運算工作。沒有資料庫或外部推論。Shared OCR 尚屬候選，沒有已確認可用的免費 Gemini 配額與同意，使用 chi_tra 與人工訂正。請勿送出機密文字。

## 資料與授權

- 教育部終身教育司，1982-09-01《[常用國字標準字體表](https://ws.moe.edu.tw/001/Upload/6/relfile/6490/38921/d190213c-7af8-45bf-b70e-48b4469aad72.pdf)》。取[維基文庫固定轉錄](https://zh.wikisource.org/w/index.php?oldid=2444039)，來源標記為臺灣公有領域。依流水號 00001 至 04808 排序，核對每列 Unicode 與字元、去重數及 SHA-256（見 test_preview）。未逐頁校對原 PDF。擴充組先保留全表，再依 U+4E00 起補到 13,000，無頻率排序。另加樣本字、可列印 ASCII、空格和 repertoire.EXTRA。報告的 target_count 僅算中文，coverage 包括英數及標點，moe_covered 為常用字分子。
- Noto Sans / Serif CJK TC face 3，SIL OFL 1.1。字型內保留來源版權、授權及網址，使用新字型名稱。使用者須有權使用及按 OFL 散布加入的字形。標點英數從原始外框轉二次曲線，保留原 advance 與左側留白，不做手寫轉移。
- Make Me a Hanzi 經 hanzi-writer-data 2.0.1，Arphic Public License。只在運算環境載入中線作空間參照，不打包字庫或輸出原始中線。tessdata_fast 4.1.0，Apache 2.0。兩者下載雜湊見 prepare-data.sh。
- 真人手寫衍生字型採游清松 [清松手寫體 1](https://github.com/jasonhandwriting/JasonHandwriting/tree/e488583c07077850aa4a2a6280baa20374cccde2)，SIL OFL。JasonHandwriting1.ttf SHA-256 de76a15b1e2c1a7050d061485e28195f5b682d45e37499cf730c2b8554c44cf3。僅作評測，沒有收錄字型或生成的樣本。

## 品質證據與界線

以春夏秋金山石日月擬合，手動提供正確文字。未見字 32 個，與擬合字不重疊。歸一化到 160px，逐字取墨跡 IoU 平均、雙向骨架平均距離（像素，越低越好）與 Tesseract chi_tra 單字辨識數。這批資料用於開發比較，不能推論一般使用者筆跡品質。

|方法|IoU|距離|辨對 / 32|
|---|---:|---:|---:|
|最接近的 Noto Sans|0.2831|5.926|20|
|v0.3|0.2891|5.817|20|
|v0.4 原拓撲保護|0.2876|5.822|19|
|骨架對齊|0.2886|5.860|19|
|骨架及逐筆中線|0.2893|5.835|19|

輸入辨識 5/8，另一組春夏秋冬山川日月 4/8，建議手動核對。未見字 IoU 改善微小，骨架距離和機器可讀性未全面超過 v0.3。不宣稱能復刻個人筆跡。重現時從 repo 根目錄分別 git archive 366747e:utilities/font-studio 與 15f920e:utilities/font-studio，解壓至兩個暫存目錄，再於此目錄執行以下命令。

```sh
OMP_THREAD_LIMIT=1 python handwriting_eval.py /path/JasonHandwriting1.ttf /tmp/366747e /tmp/15f920e
```

配對端點、一般骨架與交叉點。參照中線按弧長取樣，估計相同方向與轉折群組的彎曲及端點偏移。缺資料時沿用幾何模型。每次留出一個相異字（最多十個），平均與中位骨架誤差改善均大於 0.02 像素才啟用變形。交叉處平均局部向量，保留連通與孔洞檢查，未支援任意跨字連筆、可靠部件語意或筆順筆壓推定。style_full_count 表示完整強度，並不保證每字都能對應中線。guide_applied 列出有局部中線偏移且未全退回的字。

仍需獨立真人照片、不同手機相機、Windows 和 macOS 安裝及未見字盲評。未切換任何正式站。
