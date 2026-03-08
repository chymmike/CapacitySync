專案需求文件 (PRD)：CapacitySync 供應鏈產能優化分析
1. 專案背景與目標
專案名稱：CapacitySync: End-to-End Supply Chain Capacity Planning & Optimization

核心目標：利用 Kaggle 供應鏈物流數據，整合訂單需求、工廠產能與營運成本，識別生產瓶頸，並提供數據驅動的調度優化建議。

終端產出：一份由 Python 處理完成的「分析寬表 (Flat Table)」，用於 Tableau 視覺化 Presentation。

2. 數據資產 (Input Data)
專案包含以下七張原始資料表： @supply_chain_logistics_problem.xlsx

OrderList.csv: 歷史訂單紀錄（包含日期、產品、數量、工廠代碼、交期狀態）。

WhCapacities.csv: 各工廠的每日產能上限。

WhCosts.csv: 各工廠的單位生產/操作成本。

FreightRates.csv: 貨運費率與運輸方式。

ProductsPerPlant.csv: 產品與工廠的生產對應關係。

PlantPorts.csv: 工廠對應的出口港口。

VmiCustomers.csv: VMI 客戶管理清單。

3. 數據處理需求 (Data Engineering Task)
請 Agent 使用 Python 執行以下數據轉換邏輯：

A. 數據整合 (Data Integration)
以 OrderList 為主表，關聯 WhCapacities 與 WhCosts。

日期標準化：將 Order Date 轉換為週（Week）層級，以便進行週產能對比。

B. 關鍵指標計算 (Feature Engineering)
需求工時計算：假設單位生產時間，計算各工廠每週總需求量。

產能稼動率 (Utilization Rate)：計算 週總訂單需求量 / (每日產能 * 7)。

產能缺口 (Capacity Gap)：計算 產能 - 需求。若為負值，標記為「瓶頸站點 (Bottleneck)」。

成本估算：計算 訂單數量 * WhCosts 以及預估運費成本。

交期風險標記：根據 Ship Late Day count 判定該訂單是否為高風險訂單。

C. 輸出格式
輸出一個單一的 CSV 檔案：CapacitySync_Final_Analysis.csv。

欄位需包含：日期、工廠代碼、產品類別、訂單數量、產能上限、稼動率、單位成本、是否瓶頸、延遲天數。

4. 業務分析場景 (Analytics Scenarios)
分析結果需支持以下三個 Tableau 故事線：

瓶頸診斷：哪些工廠長期處於超負荷狀態？

成本與效率權衡：低成本工廠是否因為產能不足導致嚴重延遲？

優化模擬：如果將訂單從 100% 負荷的工廠調轉至 60% 負荷的鄰近工廠，總成本與交期的變化。

5. 技術約束
代碼需具備良好的註釋，解釋計算邏輯。

處理 Null 值：若產能資料缺失，以該類別平均值或 0 填充並記錄。

使用 Pandas 庫進行資料處理。


Agent，請特別注意，最終產出的 CapacitySync_Final_Analysis.csv 必須符合 Tableau 的分析習慣，請執行以下格式化要求：

維度一致性：確保 Order Date 是標準的 YYYY-MM-DD 格式。

指標數值化：所有的 Utilization Rate、Gap 和 Cost 必須是純數值型態（Float/Int），不要包含百分比符號或字串。

標籤化 (Flagging)：請幫我建立一個 Is_Bottleneck 欄位（布林值或 0/1），以及 Risk_Level（Low/Medium/High），這能讓我在 Tableau 中直接用顏色區分風險。

資料粒度：產出的 CSV 每一行應代表『某工廠-某週-某產品』的彙總數據，這樣我在 Tableau 跑圖時效能才會最快。