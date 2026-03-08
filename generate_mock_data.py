import pandas as pd
import numpy as np

def generate_mock_data():
    np.random.seed(42)
    
    # 建立 24 週的時間序列 (以每週一為準)
    dates = pd.date_range(start="2023-01-02", periods=24, freq="W-MON").strftime('%Y-%m-%d').tolist()
    
    plants = ['PLANT03', 'PLANT04', 'PLANT08', 'PLANT09', 'PLANT12']
    products = [101, 102, 103, 104, 105, 106, 107, 108, 109, 110]
    
    data = []
    
    # 定義工廠基礎產能與成本特性
    plant_profiles = {
        'PLANT03': {'capacity': 5000000, 'unit_cost_base': 1.5},
        'PLANT04': {'capacity': 3000000, 'unit_cost_base': 2.0},
        'PLANT08': {'capacity': 4000000, 'unit_cost_base': 1.8},
        'PLANT09': {'capacity': 2500000, 'unit_cost_base': 2.2},
        'PLANT12': {'capacity': 3500000, 'unit_cost_base': 1.9},
    }
    
    for w_idx, date in enumerate(dates):
        # 設定季節性：第 10~15 週是超級旺季 (Multiplier > 1)
        if 10 <= w_idx <= 15:
            season_multiplier = np.random.uniform(2.5, 4.5)
        elif 8 <= w_idx < 10 or 15 < w_idx <= 17:
            season_multiplier = np.random.uniform(1.2, 1.8)
        else:
            season_multiplier = np.random.uniform(0.6, 1.0)
            
        for plant in plants:
            wk_cap = plant_profiles[plant]['capacity']
            for prod in products:
                # 只讓特定產品在特定工廠有高分配
                # PLANT03 承擔了絕大多數的主流產品 (101~105)
                if plant == 'PLANT03' and prod in [101, 102, 103, 104, 105]:
                    base_demand = np.random.randint(600000, 1500000)
                # 其他工廠只承擔少量訂單
                elif plant != 'PLANT03' and prod in [106, 107, 108, 109, 110]:
                    base_demand = np.random.randint(100000, 400000)
                else:
                    base_demand = np.random.randint(10000, 80000)
                
                # 計算實際訂單需求 (加上季節性)
                order_qty = int(base_demand * season_multiplier)
                
                # 製造 Outlier 產品 (101 & 102 在 PLANT03 在旺季極度誇張)
                if plant == 'PLANT03' and prod == 101 and 10 <= w_idx <= 15:
                    order_qty = np.random.randint(8000000, 12000000)
                if plant == 'PLANT03' and prod == 102 and 10 <= w_idx <= 15:
                    order_qty = np.random.randint(5000000, 8000000)
                    
                # 記錄這筆紀錄
                data.append({
                    'Date': date,
                    'Plant_Code': plant,
                    'Product_Category': prod,
                    'Order_Quantity': order_qty,
                    'Weekly_Capacity': wk_cap / len(products) if plant != 'PLANT03' else wk_cap / 5 # 近似分配給有生產的產品線
                })
                
    df = pd.DataFrame(data)
    
    # 修正 Weekly_Capacity 使其成為真正的工廠總產能 (但在 Tableau 中我們會用 sum(Order) / max(cap) 計算)
    # 為符合已有的 Tableau 邏輯，這裡把 Weekly_Capacity 寫死為工廠總產能 (每行一樣)
    for plant, prof in plant_profiles.items():
        df.loc[df['Plant_Code'] == plant, 'Weekly_Capacity'] = prof['capacity']
    
    # 加總成工廠-週-產品層級
    df_agg = df.groupby(['Date', 'Plant_Code', 'Product_Category']).agg({
        'Order_Quantity': 'sum',
        'Weekly_Capacity': 'max'
    }).reset_index()
    
    # 計算衍生指標
    df_agg['Utilization_Rate'] = df_agg['Order_Quantity'] / df_agg['Weekly_Capacity']
    df_agg['Capacity_Gap'] = df_agg['Weekly_Capacity'] - df_agg['Order_Quantity']
    df_agg['Is_Bottleneck'] = (df_agg['Capacity_Gap'] < 0).astype(int)
    
    # 隨機生成單位成本
    df_agg['Unit_Cost'] = df_agg['Plant_Code'].map(lambda x: plant_profiles[x]['unit_cost_base']) * np.random.uniform(0.9, 1.1, len(df_agg))
    
    # 運費與總成本 (爆單的時候急件運費會飆高)
    def calc_cost(row):
        base_cost = row['Order_Quantity'] * row['Unit_Cost']
        if row['Utilization_Rate'] > 1.5:  # 嚴重爆標，急件運費乘數大
            return base_cost * np.random.uniform(1.3, 1.8)
        return base_cost * np.random.uniform(1.0, 1.1)
    
    df_agg['Total_Cost'] = df_agg.apply(calc_cost, axis=1)
    
    # 計算 Delay Days (連動稼動率)
    def calc_delay(row):
        if row['Utilization_Rate'] > 2.0:
            return np.random.randint(4, 7) # 4~6 days (Outlier)
        elif row['Utilization_Rate'] > 1.2:
            return np.random.randint(1, 4) # 1~3 days
        else:
            return 0
            
    df_agg['Delay_Days'] = df_agg.apply(calc_delay, axis=1)
    
    # 特別設定那個「超高成本但零延遲」的 Outlier (比如說 PLANT03 的 105 產品)
    outlier_idx = df_agg[(df_agg['Plant_Code'] == 'PLANT03') & (df_agg['Product_Category'] == 105)].index
    df_agg.loc[outlier_idx, 'Delay_Days'] = 0
    df_agg.loc[outlier_idx, 'Total_Cost'] = df_agg.loc[outlier_idx, 'Total_Cost'] * 1.5 
    
    # 風險等級
    def get_risk(x):
        if x <= 0: return 'Low'
        elif x <= 3: return 'Medium'
        return 'High'
        
    df_agg['Risk_Level'] = df_agg['Delay_Days'].apply(get_risk)
    
    # 四捨五入清理數值
    df_agg['Unit_Cost'] = df_agg['Unit_Cost'].round(2)
    df_agg['Total_Cost'] = df_agg['Total_Cost'].round(2)
    df_agg['Utilization_Rate'] = df_agg['Utilization_Rate'].round(4)
    df_agg['Capacity_Gap'] = df_agg['Capacity_Gap'].round(2)
    
    output_path = '/Users/chainvestigate/Project/CapacitySync/CapacitySync_Mock_Analysis.csv'
    df_agg.to_csv(output_path, index=False)
    print(f"Mock Data Generated: {output_path}")

if __name__ == '__main__':
    generate_mock_data()
