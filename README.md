# 繁體中文版

本版僅中文化操作介面，資料庫路徑及英文內部欄位保持不變。圖表優先使用微軟正黑體。CSV 與研究輸出維持英文以利相容。

# Student Smart Finance Analyzer

Python desktop application / Python 桌面記帳與財務分析系統。

## Windows 安裝
建議 Python 3.11 或 3.12。解壓縮後，在此資料夾開啟 PowerShell：

```powershell
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe main.py
```
也可以執行 start.bat（需先安裝 Python）。首次安裝套件需要網路，之後可離線使用。

## 操作
預設為個人空白帳本。按 Switch personal / demo 切換至獨立的合成資料帳本，選擇月份即可展示圖表與分析。Transactions 可新增、編輯、刪除、搜尋；Budgets 設定總額或分類；Forecast 顯示三種預測及回測；Anomalies 顯示待檢查交易；Clustering 比較 K 值；Simulation 輸入預算後比較策略；Saving goals 手動更新目標；Research 儲存分析快照。Export CSV 匯出目前帳本全部交易。

資料存在使用者家目錄 `.student_finance/personal.sqlite` 與 `demo.sqlite`，兩者隔離。備份前先關閉程式。沒有登入、加密或跨裝置同步；請保護本機檔案。

## 分工與檔案
- main.py: PySide6 UI、Matplotlib 圖表及整合
- database.py: SQLite 四張資料表與 CRUD
- analysis.py: 預測、異常偵測、分群、模擬
- demo.py: 固定亂數種子的合成資料
- experiment.py: 可重現實驗，輸出 CSV 與圖表
- test_core.py: 核心測試

## 方法與限制
金額採整數新台幣。預測以日支出為單位，歷史平均使用截止日以前所有日資料，移動平均使用最近七日，線性迴歸預測剩餘每日支出並限制非負。缺少紀錄的日期視為零。回測使用每月前15日與先前資料，排除第一個月及最後一個月；未驗證帳本是否完整。異常偵測使用同類別至少八筆較早日期的資料，Z-score 門檻3、IQR 門檻1.5；零變異時不觸發該方法。標籤僅來自合成資料。K-means 以月份為觀測單位，標準化分類比例及總支出，選擇最高 silhouette 的可行 K；自訂分類不列入比例特徵。預算模擬假設支出可被限制，固定每日、等額分類、自適應剩餘每日三種方式，受限需求不代表真實節省。建議目前為預算使用率及預測超支提示。沒有真實學生資料，不能宣稱對真實族群有效。

## 測試與實驗
```powershell
.venv\Scripts\python.exe -m unittest -v
.venv\Scripts\python.exe experiment.py
```
本交付環境已執行核心測試及合成實驗，但未安裝 PySide6，GUI 僅通過 Python 語法檢查，尚須在 Windows 實際操作驗收。合成資料日期以執行當天為準，因此跨日期執行結果可能不同。影片未進行語音轉錄或內容驗證。

## UI refresh

The new version uses a left navigation rail, summary cards, budget progress,
a donut chart and recent transactions. The interface remains English to match
the proposal. Personal/demo database paths and algorithms are unchanged.
Core tests passed; GUI runtime was not verified because PySide6 could not be
installed in the build environment. Run on Windows using start.bat or main.py.
