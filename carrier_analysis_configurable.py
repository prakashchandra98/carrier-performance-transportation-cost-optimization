""" 
Project 5: Carrier Performance & Transportation Cost Optimization
Reusable Python automation script
"""

import pandas as pd
import numpy as np
import os
import sys
from datetime import datetime

print("Carrier Analysis Automation Started")


# -----------------------------------------
# 1. LOAD INPUT DATA
# -----------------------------------------

project_path = "/content/drive/MyDrive/Project_5_Carrier_Performance/"

raw_path = project_path + "data/raw/"

input_filename = sys.argv[1] if len(sys.argv) > 1 else "shipments.csv"
shipments = pd.read_csv(raw_path + input_filename)
carriers = pd.read_csv(raw_path + "carriers.csv")
lanes = pd.read_csv(raw_path + "lanes.csv")
eligibility = pd.read_csv(raw_path + "carrier_lane_eligibility.csv")

print("Input files loaded successfully")

print("Shipments:", shipments.shape)
print("Carriers:", carriers.shape)
print("Lanes:", lanes.shape)
print("Eligibility:", eligibility.shape)



# -----------------------------------------
# 2. DATA QUALITY VALIDATION
# -----------------------------------------

required_columns = [
    "shipment_id",
    "shipment_date",
    "carrier_id",
    "lane_id",
    "transport_cost_inr",
    "shipment_status",
    "on_time_flag"
]

missing_columns = [
    col for col in required_columns
    if col not in shipments.columns
]

if missing_columns:
    raise ValueError(f"Missing required columns: {missing_columns}")

if shipments["shipment_id"].isna().any():
    raise ValueError("Missing shipment IDs detected")

if shipments["shipment_id"].duplicated().any():
    raise ValueError("Duplicate shipment IDs detected")

print("Data quality validation passed!")

# Save processed shipment data
processed_path = project_path + "data/processed/"
os.makedirs(processed_path, exist_ok=True)

input_base_name = os.path.splitext(os.path.basename(input_filename))[0]
processed_file = processed_path + "processed_" + input_base_name + ".csv"
shipments.to_csv(processed_file, index=False)

print("Processed shipment data saved successfully!")
print(processed_file)

print("Total shipment records:", len(shipments))
print("Unique shipment IDs:", shipments["shipment_id"].nunique())



# -----------------------------------------
# 3. TRANSPORTATION KPI CALCULATIONS
# -----------------------------------------

delivered = shipments[
    shipments["shipment_status"] == "Delivered"
].copy()

total_shipments = len(shipments)
delivered_shipments = len(delivered)

on_time_shipments = delivered["on_time_flag"].sum()
late_shipments = delivered_shipments - on_time_shipments

otd_pct = (
    on_time_shipments / delivered_shipments * 100
)

total_transport_cost = delivered["transport_cost_inr"].sum()

avg_cost_per_shipment = (
    total_transport_cost / delivered_shipments
)

weighted_cost_per_kg_km = (
    total_transport_cost / delivered["kg_km"].sum()
)

damage_claims = delivered["damage_claim_flag"].sum()

damage_claim_rate = (
    damage_claims / delivered_shipments * 100
)

print("\\nTRANSPORTATION KPI SUMMARY")
print("----------------------------")
print("Total shipments:", total_shipments)
print("Delivered shipments:", delivered_shipments)
print("On-time shipments:", on_time_shipments)
print("Late shipments:", late_shipments)
print(f"OTD: {otd_pct:.2f}%")
print(f"Total transport cost: ₹{total_transport_cost:,.2f}")
print(f"Average cost per shipment: ₹{avg_cost_per_shipment:,.2f}")
print(f"Weighted cost per kg-km: {weighted_cost_per_kg_km:.5f}")
print("Damage claims:", damage_claims)
print(f"Damage claim rate: {damage_claim_rate:.2f}%")



# -----------------------------------------
# 4. CARRIER PERFORMANCE REPORT
# -----------------------------------------

carrier_performance = (
    delivered.groupby("carrier_id")
    .agg(
        delivered_shipments=("shipment_id", "count"),
        on_time_shipments=("on_time_flag", "sum"),
        total_cost=("transport_cost_inr", "sum"),
        total_kg_km=("kg_km", "sum")
    )
    .reset_index()
)

carrier_performance["OTD_pct"] = (
    carrier_performance["on_time_shipments"]
    / carrier_performance["delivered_shipments"] * 100
)

carrier_performance["avg_cost_per_shipment"] = (
    carrier_performance["total_cost"]
    / carrier_performance["delivered_shipments"]
)

carrier_performance["weighted_cost_per_kg_km"] = (
    carrier_performance["total_cost"]
    / carrier_performance["total_kg_km"]
)

carrier_performance = carrier_performance.merge(
    carriers[["carrier_id", "carrier_name"]],
    on="carrier_id",
    how="left"
)

carrier_performance = carrier_performance.sort_values(
    "OTD_pct", ascending=False
)

print("\nCARRIER PERFORMANCE REPORT")
print("----------------------------")

print(carrier_performance[
    [
        "carrier_id",
        "carrier_name",
        "delivered_shipments",
        "OTD_pct",
        "avg_cost_per_shipment",
        "weighted_cost_per_kg_km"
    ]
].to_string(index=False))



# -----------------------------------------
# 5. GENERATE EXCEL REPORT
# -----------------------------------------

reports_path = project_path + "reports/" + input_base_name + "/"
os.makedirs(reports_path, exist_ok=True)

kpi_summary = pd.DataFrame({
    "Metric": [
        "Total Shipments",
        "Delivered Shipments",
        "On-Time Shipments",
        "Late Shipments",
        "OTD (%)",
        "Total Transport Cost (INR)",
        "Average Cost per Shipment (INR)",
        "Weighted Cost per kg-km",
        "Damage Claims",
        "Damage Claim Rate (%)"
    ],
    "Value": [
        total_shipments,
        delivered_shipments,
        on_time_shipments,
        late_shipments,
        round(otd_pct, 2),
        round(total_transport_cost, 2),
        round(avg_cost_per_shipment, 2),
        round(weighted_cost_per_kg_km, 5),
        damage_claims,
        round(damage_claim_rate, 2)
    ]
})

report_file = reports_path + "carrier_performance_report.xlsx"

with pd.ExcelWriter(report_file, engine="openpyxl") as writer:
    kpi_summary.to_excel(
        writer, sheet_name="Overall KPIs", index=False
    )

    carrier_performance.to_excel(
        writer, sheet_name="Carrier Performance", index=False
    )

print("Excel report generated successfully!")
print(report_file)



# -----------------------------------------
# 6. TRANSPORTATION EXCEPTION REPORT
# -----------------------------------------

late_shipments_data = delivered[
    delivered["on_time_flag"] == 0
].copy()

damage_shipments_data = delivered[
    delivered["damage_claim_flag"] == 1
].copy()

cancelled_shipments_data = shipments[
    shipments["shipment_status"] == "Cancelled"
].copy()

in_transit_shipments_data = shipments[
    shipments["shipment_status"] == "In Transit"
].copy()

exception_file = reports_path + "transportation_exceptions.xlsx"

with pd.ExcelWriter(exception_file, engine="openpyxl") as writer:

    late_shipments_data.to_excel(
        writer, sheet_name="Late Shipments", index=False
    )

    damage_shipments_data.to_excel(
        writer, sheet_name="Damage Claims", index=False
    )

    cancelled_shipments_data.to_excel(
        writer, sheet_name="Cancelled", index=False
    )

    in_transit_shipments_data.to_excel(
        writer, sheet_name="In Transit", index=False
    )

print("Transportation exception report generated!")
print("Late shipments:", len(late_shipments_data))
print("Damage claims:", len(damage_shipments_data))
print("Cancelled shipments:", len(cancelled_shipments_data))
print("In-transit shipments:", len(in_transit_shipments_data))



# -----------------------------------------
# 7. AUTOMATION EXECUTION LOG
# -----------------------------------------

from datetime import datetime

log_path = project_path + "reports/automation_log.txt"

with open(log_path, "a") as log_file:

    log_file.write("\n")
    log_file.write("=" * 50 + "\n")
    log_file.write(
        "Execution completed: "
        + datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        + "\n"
    )

    log_file.write(
        f"Total shipments processed: {total_shipments}\n"
    )

    log_file.write(
        f"Delivered shipments: {delivered_shipments}\n"
    )

    log_file.write(
        f"Carrier records generated: {len(carrier_performance)}\n"
    )

print("Automation logging section added!")

