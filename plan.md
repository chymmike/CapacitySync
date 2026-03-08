Phase 1: 資料讀取與前處理
讀取資料：從 Supply chain logisitcs problem.xlsx 讀取 7 個子表（或對應的 CSV）。
日期標準化：將 OrderList 的 Order Date 強制轉為 YYYY-MM-DD 格式，並新增一個 Order_Week 欄位（例如 2023-W01 或每週的起始日），統一對齊後續的產能計算。
缺失值處理：檢查 WhCapacities，如果產能欄位有 Null，優先用該類別工廠的歷史平均填補，若無則補 0，並產出一份 Logging 紀錄。
Phase 2: 欄位擴充與關聯 (Join & Feature Engineering)
建立主表：以 OrderList 為基礎進行 Left Join。
納入產能與成本：
Join WhCapacities 獲取每日產能，創建 Weekly_Capacity 欄位（每日產能 * 7）。
Join WhCosts 獲取原廠單位成本，計算 Total_Cost = 訂單數量 * 單位工廠成本。
Join FreightRates 加上運費來估算整體成本。
計算關鍵業務指標 (純數值 FLOAT/INT)：
Utilization_Rate = 該週/該廠的累積訂單數量 / Weekly_Capacity。
Capacity_Gap = Weekly_Capacity - 該週累積訂單數量。
生成標籤 (Flagging)：
Is_Bottleneck (INT): 當 Capacity_Gap < 0 時為 1，否則為 0。
Risk_Level (STRING): 根據 Ship Late Day count 建立條件式（例如 =0 為 Low，1-3 為 Medium，>3 為 High）。
Phase 3: 資料聚合 (Aggregation for Tableau)
為了確保你在 Tableau 跑圖的效能，把原本到 Order 層級的明細表，以 [工廠代碼, 產品類別, 訂單週次 (Order_Week)] 為維度進行 Group By：

Order_Quantity -> SUM()
Weekly_Capacity -> MAX() (產能理論上不變)
Utilization_Rate -> 重新以聚合後的 總需求 / 總產能 計算
Capacity_Gap -> 重新以聚合後的 總產能 - 總需求 計算
Total_Cost -> SUM()
Is_Bottleneck -> MAX() (只要含有 1 就列為 1)
Risk_Level -> 依據當週最嚴重的延遲或是延遲天數的 MAX() 來決定
Ship_Late_Days -> SUM() 或 MAX() (視你要看總體影響還是單筆極端值)
Phase 4: 輸出與驗證
型態檢查：確保所有的 Rate、Gap、Cost 沒有任何百分比、幣值符號，純留數值。
產出寬表：將 DataFrame 導出為 CapacitySync_Final_Analysis.csv。
確認後隨時跟我說，我們就開始寫 Code 實作。