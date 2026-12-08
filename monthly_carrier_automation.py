
import os
import shutil
from pathlib import Path
from datetime import datetime

import pandas as pd
import numpy as np

# --------------------------------------------------
# 1. Project folders
# --------------------------------------------------

project_path = Path("/content/drive/MyDrive/Project_5_Carrier_Performance")

incoming_path = project_path / "data/incoming"
processed_path = project_path / "data/processed"
archive_path = project_path / "data/archive"
reports_path = project_path / "reports/monthly"
raw_path = project_path / "data/raw"
scripts_path = project_path / "scripts"

for folder in [incoming_path, processed_path, archive_path,
               reports_path]:
    folder.mkdir(parents=True, exist_ok=True)

master_file = processed_path / "processed_shipments.csv"

if not master_file.exists():
    raise FileNotFoundError("Historical shipment dataset not found.")

print("MONTHLY CARRIER AUTOMATION STARTED")

# --------------------------------------------------
# 2. Load historical data
# --------------------------------------------------

historical = pd.read_csv(master_file)

if historical["shipment_id"].isna().any():
    raise ValueError("Historical data contains missing shipment IDs.")

required_columns = historical.columns.tolist()

# --------------------------------------------------
# 3. Read and validate incoming files
# --------------------------------------------------

incoming_files = sorted(
    incoming_path.glob("*.csv"),
    key=lambda file: file.stat().st_mtime
)

new_dataframes = []

for file_path in incoming_files:

    new_data = pd.read_csv(file_path)

    missing_columns = [
        col for col in required_columns
        if col not in new_data.columns
    ]

    if missing_columns:
        raise ValueError(
            f"{file_path.name} is missing columns: {missing_columns}"
        )

    new_data = new_data[required_columns].copy()

    if new_data["shipment_id"].isna().any():
        raise ValueError(
            f"{file_path.name} contains missing shipment IDs."
        )

    new_data["shipment_date"] = pd.to_datetime(
        new_data["shipment_date"], errors="coerce"
    )

    if new_data["shipment_date"].isna().any():
        raise ValueError(
            f"{file_path.name} contains invalid shipment dates."
        )

    # Latest record within a file takes priority
    new_data = new_data.drop_duplicates(
        subset="shipment_id", keep="last"
    )

    new_dataframes.append(new_data)

    print("Validated:", file_path.name)

# --------------------------------------------------
# 4. Consolidate historical and incoming data
# --------------------------------------------------

historical["shipment_date"] = pd.to_datetime(
    historical["shipment_date"], errors="coerce"
)

if historical["shipment_date"].isna().any():
    raise ValueError("Historical data contains invalid shipment dates.")

if new_dataframes:
    combined = pd.concat(
        [historical] + new_dataframes,
        ignore_index=True
    )
else:
    combined = historical.copy()

# Incoming records appear after historical records.
# Therefore, the latest incoming record wins.
combined = combined.drop_duplicates(
    subset="shipment_id", keep="last"
).copy()

combined["shipment_date"] = pd.to_datetime(
    combined["shipment_date"]
)

# --------------------------------------------------
# 5. Prepare numeric fields
# --------------------------------------------------

for col in [
    "on_time_flag",
    "damage_claim_flag",
    "transport_cost_inr",
    "kg_km"
]:
    combined[col] = pd.to_numeric(
        combined[col], errors="coerce"
    )

if combined[
    ["on_time_flag", "damage_claim_flag",
     "transport_cost_inr", "kg_km"]
].isna().any().any():
    raise ValueError("Invalid numeric values found in shipment data.")

combined["_month"] = (
    combined["shipment_date"].dt.to_period("M").astype(str)
)

# --------------------------------------------------
# 6. Monthly performance report
# --------------------------------------------------

monthly_volume = (
    combined.groupby("_month")
    .agg(
        total_shipments=("shipment_id", "nunique"),
        delivered_shipments=(
            "shipment_status",
            lambda x: (x == "Delivered").sum()
        ),
        cancelled_shipments=(
            "shipment_status",
            lambda x: (x == "Cancelled").sum()
        ),
        in_transit_shipments=(
            "shipment_status",
            lambda x: (x == "In Transit").sum()
        )
    )
)

delivered = combined[
    combined["shipment_status"] == "Delivered"
].copy()

monthly_performance = (
    delivered.groupby("_month")
    .agg(
        on_time_shipments=("on_time_flag", "sum"),
        total_cost=("transport_cost_inr", "sum"),
        total_kg_km=("kg_km", "sum"),
        damage_claims=("damage_claim_flag", "sum")
    )
)

monthly_report = monthly_volume.join(
    monthly_performance, how="left"
).fillna(0)

monthly_report["late_shipments"] = (
    monthly_report["delivered_shipments"]
    - monthly_report["on_time_shipments"]
)

monthly_report["OTD_pct"] = (
    monthly_report["on_time_shipments"]
    / monthly_report["delivered_shipments"].replace(0, np.nan)
) * 100

monthly_report["avg_cost_per_delivered_shipment"] = (
    monthly_report["total_cost"]
    / monthly_report["delivered_shipments"].replace(0, np.nan)
)

monthly_report["weighted_cost_per_kg_km"] = (
    monthly_report["total_cost"]
    / monthly_report["total_kg_km"].replace(0, np.nan)
)

monthly_report = monthly_report.reset_index()

# --------------------------------------------------
# 7. Carrier performance report
# --------------------------------------------------

carrier_report = (
    delivered.groupby("carrier_id")
    .agg(
        delivered_shipments=("shipment_id", "nunique"),
        on_time_shipments=("on_time_flag", "sum"),
        total_cost=("transport_cost_inr", "sum"),
        total_kg_km=("kg_km", "sum"),
        damage_claims=("damage_claim_flag", "sum")
    )
    .reset_index()
)

carrier_report["OTD_pct"] = (
    carrier_report["on_time_shipments"]
    / carrier_report["delivered_shipments"]
) * 100

carrier_report["avg_cost_per_shipment"] = (
    carrier_report["total_cost"]
    / carrier_report["delivered_shipments"]
)

carrier_report["weighted_cost_per_kg_km"] = (
    carrier_report["total_cost"]
    / carrier_report["total_kg_km"]
)

# Add carrier names when available
carriers_file = raw_path / "carriers.csv"

if carriers_file.exists():
    carriers = pd.read_csv(carriers_file)
    name_columns = [
        col for col in carriers.columns
        if col.lower() in ["carrier_name", "name"]
    ]

    if name_columns and "carrier_id" in carriers.columns:
        carrier_report = carrier_report.merge(
            carriers[["carrier_id", name_columns[0]]],
            on="carrier_id",
            how="left"
        )

# --------------------------------------------------
# 8. Generate Excel reports
# --------------------------------------------------

monthly_report_file = (
    reports_path / "monthly_transportation_performance.xlsx"
)

exceptions_report_file = (
    reports_path / "monthly_transportation_exceptions.xlsx"
)

late_shipments = delivered[
    delivered["on_time_flag"] == 0
].copy()

damage_claims = combined[
    combined["damage_claim_flag"] == 1
].copy()

cancelled = combined[
    combined["shipment_status"] == "Cancelled"
].copy()

in_transit = combined[
    combined["shipment_status"] == "In Transit"
].copy()

with pd.ExcelWriter(
    monthly_report_file, engine="openpyxl"
) as writer:

    monthly_report.to_excel(
        writer, sheet_name="Monthly Performance", index=False
    )

    carrier_report.to_excel(
        writer, sheet_name="Carrier Performance", index=False
    )

with pd.ExcelWriter(
    exceptions_report_file, engine="openpyxl"
) as writer:

    late_shipments.to_excel(
        writer, sheet_name="Late Shipments", index=False
    )

    damage_claims.to_excel(
        writer, sheet_name="Damage Claims", index=False
    )

    cancelled.to_excel(
        writer, sheet_name="Cancelled", index=False
    )

    in_transit.to_excel(
        writer, sheet_name="In Transit", index=False
    )

# --------------------------------------------------
# 9. Save updated historical dataset
# --------------------------------------------------

combined.drop(columns=["_month"], inplace=True)

temporary_master = processed_path / "processed_shipments_temp.csv"

combined.to_csv(temporary_master, index=False)

os.replace(temporary_master, master_file)

# --------------------------------------------------
# 10. Archive files after successful processing
# --------------------------------------------------

archive_timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

for file_path in incoming_files:

    destination = archive_path / file_path.name

    if destination.exists():
        destination = archive_path / (
            f"{file_path.stem}_{archive_timestamp}{file_path.suffix}"
        )

    shutil.move(str(file_path), str(destination))

# --------------------------------------------------
# 11. Final execution summary
# --------------------------------------------------

print("\nMONTHLY AUTOMATION COMPLETED SUCCESSFULLY")

print("Incoming files processed:", len(incoming_files))
print("Historical shipment records:", len(combined))
print("Unique shipment IDs:", combined["shipment_id"].nunique())

print("\nMonthly report:", monthly_report_file)
print("Exception report:", exceptions_report_file)
print("Updated historical data:", master_file)
print("Archived files:", len(incoming_files))
