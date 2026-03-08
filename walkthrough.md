CapacitySync Data Pipeline Implementation
Overview
I have developed and tested the data preprocessing pipeline 
process_data.py
 according to the CapacitySync PRD. The script successfully ingests the 7 source datasets, performs the necessary merges and feature engineering, and exports the requested Tableau-ready CSV.

Implementation Details
Date Standardization: Order Date was grouped by week (represented by the Monday of each week).
Joining Logics:
Left joined WhCapacities matching Plant ID with Plant Code. Missing capacities were filled with the average.
Left joined WhCosts matching WH with Plant Code.
Left joined FreightRates after taking an average rate per route and service to ensure no row duplication.
Calculations:
Weekly_Capacity = Daily Capacity * 7
Utilization_Rate = Order_Quantity / Weekly_Capacity (Ensured Float, no formatting/infinity errors)
Capacity_Gap = Weekly_Capacity - Order_Quantity
Total_Cost = Quantity * Unit Cost + Quantity * Freight Rate
Unit_Cost = Average cost per unit at aggregated level
Aggregation:
Grouped all data to the [Date, Plant_Code, Product_Category] granularity.
Flags:
Is_Bottleneck: 1 if capacity gap is negative, else 0.
Risk_Level: High (>3 days delay), Medium (1-3 days), Low (<=0 days).
Validation Results
Executed successfully using pandas.
The output CapacitySync_Final_Analysis.csv has 780 rows.
No null values found across any of the 12 resulting columns.
All target numeric columns (Utilization_Rate, Unit_Cost, Total_Cost, Capacity_Gap) are pure float64 or int64 without any currency or percentage strings, making them perfectly ready for Tableau.
Artifacts Produced
implementation_plan.md
 - The drafted logic execution
process_data.py
 - The python script logic
CapacitySync_Final_Analysis.csv - The tabular dataset ready for Tableau visualization