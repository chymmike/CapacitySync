# CapacitySync: Supply Chain Capacity Optimization 🏭📊

**CapacitySync** 是一個 End-to-End 的供應鏈數據分析與產能優化專案。
本專案旨在解決製造業常見的「產能與需求分配不均」問題：透過 Python 進行資料工程與特徵處理，並運用 Tableau 建立互動式視覺化儀表板，精準定位造成交期延遲 (Delay) 與異常運費成本 (Emergency Freight Costs) 的瓶頸節點，最終提出具體的訂單轉移 (Load Balancing) 策略。

## 💡 專案核心目標 (Mission)
*   **整合孤島數據**：將散落的訂單、產能極限、製造成本與運輸費率等資料表進行關聯與清洗。
*   **可視化產能瓶頸**：一眼看出哪間工廠嚴重超載、哪間工廠產能閒置。
*   **鎖定優化目標**：精準抓出「高成本、高延遲」的特定產品與產線，作為第一波轉單或重啟議價的優先名單。
*   **輔助管理層決策**：透過數據證明，透過產能轉移可以降低整體延遲天數，並節省無效的急件開銷。

## 📂 專案架構與檔案說明 (Project Structure)
*   `process_data.py`: 最初的資料清洗與特徵工程腳本。負責讀取原始 Excel 檔，進行 Table Joins 計算 `Utilization Rate` 與 `Capacity Gap`。
*   `generate_mock_data.py`: 為了還原具備「淡旺季波動」的真實商業場景，基於原廠產能特性重新生成的進階分析數據模型。
*   `CapacitySync_Mock_Analysis.csv`: 經過清洗與邏輯強化後，準備餵給 Tableau 的最終乾淨寬表 (Wide Table)。
*   `presentation_script.md`: **[核心產出]** 結合 Tableau 視覺化洞察的「10 分鐘分析師面試簡報腳本」。
*   `prd.md` / `plan.md` / `tableau_plan.md`: 專案早期的需求企劃、開發藍圖與視覺化架構設計。
*   `*.png`: 產能趨勢、工廠熱力圖與成本延遲散佈圖的 Tableau 視覺化截圖。

## 🛠️ 技術堆疊 (Tech Stack)
*   **Data Engineering**: Python (`pandas`, `numpy`)
*   **Data Visualization**: Tableau
*   **Version Control**: Git / GitHub

## 📊 核心視覺化洞察 (Key Findings from Tableau)

1.  **需求與產能的極限衝撞 (Capacity vs. Demand Trend)**
    在旺季 (Q3) 期間，特定主戰場工廠 (PLANT03) 的承接訂單量衝破其物理產能極限高達近 500%。(特別處理了 Data Granularity 確保產能線不因彙整而失真膨脹)。
2.  **精準定位過載節點 (Plant Bottleneck Heatmap)**
    熱力圖顯示 PLANT03 長期處於深紅色的嚴重過載狀態，但同時間 PLANT08 與 PLANT09 仍有高達 40% 的閒置產能 (淺綠色)。這證明了不需要盲目擴廠，只需進行產能轉移 (Load Balancing)。
3.  **第一波止血行動 (Cost vs. Risk Scatter Plot)**
    散佈圖抓出了造成公司 1.6 億總成本與長達 20 天累積延遲的「極端異常產品 (Outliers)」。這些產品 100% 集中在 PLANT03，將成為我們優先轉單的 VIP 名單。

## 🚀 快速啟動 (Quick Start)
如果你想在本地端重現此專案的數據處理過程：

```bash
# 1. 確保已安裝 pandas 與 numpy
pip install pandas numpy openpyxl

# 2. 執行 Mock Data 生成腳本，這會產出完整的半年份測試資料
python generate_mock_data.py

# 3. 開啟 Tableau，匯入產出的 CapacitySync_Mock_Analysis.csv 進行視覺化分析
```

---
*Developed by [Your Name](https://github.com/chymmike)*
