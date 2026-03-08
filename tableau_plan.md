# 第一步：Tableau 視覺化實作 (動手做圖)

將 `CapacitySync_Final_Analysis.csv` 匯入 Tableau，建立以下三個關鍵視圖：

### 1. 產能與需求對比圖 (Capacity vs. Demand Trend)
- **做法**：
  - 橫軸 (Columns)：Date (轉為 Week)
  - 縱軸 (Rows)：Order_Quantity 和 Weekly_Capacity (使用「雙軸圖」Dual Axis)
- **亮點**：將 Order_Quantity 設為長條圖，Weekly_Capacity 設為線圖。當條形超過線條時，就是缺口。
- **面試說詞**：「這張圖能一眼看出哪幾週我們的需求超出了工廠負荷。」

### 2. 工廠產能熱力圖 (Plant Bottleneck Heatmap)
- **做法**：
  - 縱軸 (Rows)：Plant_Code
  - 橫軸 (Columns)：Date (Week)
  - 顏色 (Color)：Utilization_Rate (建議設為「紅-藍漸層」，$1.0$ 以上設為深紅)
- **亮點**：一眼抓出特定工廠（如 PLANT03）是否長期處於過載狀態。

### 3. 成本與延遲分析 (Cost vs. Risk Scatter Plot)
- **做法**：
  - 橫軸 (X)：Total_Cost
  - 縱軸 (Y)：Delay_Days
  - 詳細資料 (Detail)：Product_Category
- **亮點**：找出那些「成本很高但又頻繁延遲」的產品類別，這就是優化的切入點。

---

# 第二步：進階互動功能 (展現專業技術)

在 Tableau 裡加入一個「參數 (Parameter)」，這會讓面試官覺得你對業務很有預見性：
- **參數名稱**：Extra_Capacity_Buffer (例如 0% ~ 30%)
- **計算欄位**：`Adjusted_Gap = [Weekly_Capacity] * (1 + [Extra_Capacity_Buffer]) - [Order_Quantity]`
- **Demo 效果**：在面試現場拉動滑桿，展示：「如果我們增加 15% 的加班工時，這些原本紅色的瓶頸工廠會有多少變回綠色安全區？」

---

# 第三步：Presentation 敘事架構 (作品集簡報)

建議你用 5~8 頁 PPT 或直接用 Tableau Story 呈現：

- **專案目標 (Mission)**：平衡各工廠產能，降低交期風險與成本。
- **數據工程 (Technical Stack)**：介紹你在 Antigravity 中使用 Python 完成了：
  - 多表關聯 (Order + Capacity + Cost)。
  - 特徵工程 (計算 $Utilization = \frac{Order}{Capacity}$)。
  - 風險分級 (High/Medium/Low)。
- **核心發現 (Key Insights)**：
  - 例如：「PLANT03 在 6 月份 Utilization 達到 200%，這解釋了為什麼該時段延遲天數激增。」
  - 例如：「高單價產品集中在特定低效能工廠。」
- **改善建議 (Actionable Advice)**：建議將部分訂單從過載的 PLANT03 轉移至有剩餘產能的工廠。
- **量化價值**：預計可降低 20% 的總延遲天數。