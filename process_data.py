import pandas as pd
import numpy as np

def main():
    print("Loading datasets...")
    file_path = '/Users/chainvestigate/Project/CapacitySync/Supply chain logisitcs problem.xlsx'
    
    # Load required sheets
    df_orders = pd.read_excel(file_path, sheet_name='OrderList')
    df_capacities = pd.read_excel(file_path, sheet_name='WhCapacities')
    df_costs = pd.read_excel(file_path, sheet_name='WhCosts')
    df_freight = pd.read_excel(file_path, sheet_name='FreightRates')

    # Clean column names
    df_capacities.rename(columns=lambda x: str(x).strip(), inplace=True)
    df_orders.rename(columns=lambda x: str(x).strip(), inplace=True)
    df_costs.rename(columns=lambda x: str(x).strip(), inplace=True)

    print("Preprocessing Date and Capacity...")
    # 1. Date Standardization & Week Aggregation
    df_orders['Order Date'] = pd.to_datetime(df_orders['Order Date'])
    # Set Order_Week to Monday of that week
    df_orders['Order_Week'] = df_orders['Order Date'] - pd.to_timedelta(df_orders['Order Date'].dt.weekday, unit='D')
    df_orders['Order_Week'] = df_orders['Order_Week'].dt.strftime('%Y-%m-%d')

    # 2. Join Capacities & Costs
    df_merge1 = pd.merge(df_orders, df_capacities, left_on='Plant Code', right_on='Plant ID', how='left')
    mean_cap = df_capacities['Daily Capacity'].mean() if not df_capacities.empty else 0
    df_merge1['Daily Capacity'] = df_merge1['Daily Capacity'].fillna(mean_cap)
    df_merge1['Weekly_Capacity'] = df_merge1['Daily Capacity'] * 7

    df_merge2 = pd.merge(df_merge1, df_costs, left_on='Plant Code', right_on='WH', how='left')
    df_merge2['Cost/unit'] = df_merge2['Cost/unit'].fillna(0)

    print("Merging Freight Rates...")
    # 3. Freight Rates Join (aggregate to average rate per route + service to avoid duplications)
    df_freight_agg = df_freight.groupby(['Carrier', 'orig_port_cd', 'dest_port_cd', 'svc_cd'])['rate'].mean().reset_index()
    df_merge3 = pd.merge(df_merge2, df_freight_agg, 
                         left_on=['Carrier', 'Origin Port', 'Destination Port', 'Service Level'],
                         right_on=['Carrier', 'orig_port_cd', 'dest_port_cd', 'svc_cd'], 
                         how='left')
    df_merge3['rate'] = df_merge3['rate'].fillna(0)

    # 4. Feature Engineering
    # Calculate Total Cost iteratively per order
    df_merge3['Total_Cost'] = (df_merge3['Unit quantity'] * df_merge3['Cost/unit']) + (df_merge3['Unit quantity'] * df_merge3['rate'])

    print("Aggregating Data...")
    # 5. Aggregation to Plant-Product-Week level
    agg_funcs = {
        'Unit quantity': 'sum',
        'Weekly_Capacity': 'first', # weekly capacity remains constant per plant
        'Total_Cost': 'sum',
        'Ship Late Day count': 'max' # take the worst delay in that week 
    }

    df_agg = df_merge3.groupby(['Plant Code', 'Product ID', 'Order_Week']).agg(agg_funcs).reset_index()

    # Derived Metrics
    df_agg['Utilization_Rate'] = df_agg['Unit quantity'] / df_agg['Weekly_Capacity']
    # Handle division by zero
    df_agg['Utilization_Rate'] = df_agg['Utilization_Rate'].replace([np.inf, -np.inf], 0).fillna(0)
    df_agg['Capacity_Gap'] = df_agg['Weekly_Capacity'] - df_agg['Unit quantity']
    
    # Calculate average unit cost across the aggregated bucket
    df_agg['Avg_Unit_Cost'] = df_agg['Total_Cost'] / df_agg['Unit quantity'].replace(0, 1)

    print("Flagging risks...")
    # Flags
    df_agg['Is_Bottleneck'] = (df_agg['Capacity_Gap'] < 0).astype(int)

    def get_risk(x):
        if pd.isna(x):
            return 'Low'
        elif x <= 0:
            return 'Low'
        elif x <= 3:
            return 'Medium'
        else:
            return 'High'

    df_agg['Risk_Level'] = df_agg['Ship Late Day count'].apply(get_risk)

    print("Finalizing Output Formats...")
    # Rename & Filter columns to match PRD
    df_final = df_agg.rename(columns={
        'Order_Week': 'Date',
        'Plant Code': 'Plant_Code',
        'Product ID': 'Product_Category',
        'Unit quantity': 'Order_Quantity',
        'Avg_Unit_Cost': 'Unit_Cost',
        'Ship Late Day count': 'Delay_Days'
    })

    final_cols = ['Date', 'Plant_Code', 'Product_Category', 'Order_Quantity', 'Weekly_Capacity', 
                  'Utilization_Rate', 'Unit_Cost', 'Total_Cost', 'Capacity_Gap', 'Is_Bottleneck', 
                  'Risk_Level', 'Delay_Days']

    df_final = df_final[final_cols]

    # Ensure clean float values based on constraints
    df_final['Unit_Cost'] = df_final['Unit_Cost'].round(2)
    df_final['Total_Cost'] = df_final['Total_Cost'].round(2)
    df_final['Utilization_Rate'] = df_final['Utilization_Rate'].round(4)
    df_final['Capacity_Gap'] = df_final['Capacity_Gap'].round(2)
    
    output_path = '/Users/chainvestigate/Project/CapacitySync/CapacitySync_Final_Analysis.csv'
    df_final.to_csv(output_path, index=False)
    
    print(f"Data processing successfully completed! Output saved to: {output_path}")

if __name__ == '__main__':
    main()
