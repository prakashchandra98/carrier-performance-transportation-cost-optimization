
# Carrier Performance & Transportation Cost Optimization

## Project Overview

This project focuses on analysing transportation performance, evaluating carrier efficiency, identifying cost-saving opportunities, and improving On-Time Delivery (OTD) performance.

Using a synthetic dataset of 20,000 shipments across multiple carriers, lanes, and service levels, the project combines SQL, Python, Power BI, and Python automation to build an end-to-end supply chain analytics solution.

The analysis evaluates carrier reliability, transportation costs, monthly trends, lane-level performance, and carrier eligibility. It also develops a data-driven carrier reallocation scenario to estimate potential cost savings and delivery performance improvements.

## Business Problem

Transportation teams need to balance delivery reliability and transportation costs while selecting suitable carriers for different shipping lanes and service levels.

The key business challenges addressed in this project are:

- Identifying underperforming carriers.
- Comparing carrier delivery performance and transportation costs.
- Finding lane-level opportunities to improve carrier allocation.
- Evaluating whether alternative carriers can handle additional shipment volumes.
- Estimating potential cost savings without compromising delivery performance.
- Reducing repetitive manual reporting through automation.

## Project Objectives

1. Measure overall transportation performance.
2. Evaluate carrier-wise and lane-wise OTD performance.
3. Analyse transportation costs across carriers and months.
4. Identify eligible carrier reallocation opportunities.
5. Estimate potential cost savings and OTD improvement.
6. Automate recurring transportation reporting.
7. Build an interactive Power BI dashboard for business insights.


## Dataset Description

The dataset consists of four main tables. The four synthetic CSV datasets required to reproduce this analysis are included in the `data/raw/` directory of this repository.

| Dataset | Description |
|---|---|
| shipments.csv | Shipment-level transportation, delivery, cost, and performance information |
| carriers.csv | Carrier master information |
| lanes.csv | Origin and destination lane details |
| carrier_lane_eligibility.csv | Carrier eligibility and monthly capacity by lane and service level |

### Key Shipment Attributes

- Shipment ID
- Shipment Date
- Origin and Destination
- Lane ID and Carrier ID
- Distance and Shipment Weight
- Transportation Cost (INR)
- Promised and Delivered Dates
- Shipment Status
- Service Level
- Delay Days and On-Time Flag
- Damage Claim Flag
- Cost per KG-KM

## Tools & Technologies

| Tool | Purpose |
|---|---|
| MySQL | Data validation, SQL analysis, joins, aggregations, and optimization scenario analysis |
| Python | Exploratory data analysis, KPI calculations, carrier evaluation, and cost optimization |
| Pandas | Data cleaning, transformation, and analysis |
| Matplotlib | Data visualization |
| Power BI | Interactive dashboards and business reporting |
| DAX | KPI measures and dashboard calculations |
| Excel | Automated performance reports and exception reporting |
| Google Colab | Python development and execution |
| GitHub | Project version control and portfolio presentation |


## Project Methodology

### 1. Data Validation & Preparation – SQL and Python

- Imported shipment and reference datasets.
- Validated record counts, missing values, and duplicate shipment IDs.
- Checked shipment statuses and delivery date consistency.
- Validated carrier, lane, and service-level eligibility.
- Prepared clean datasets for analysis and reporting.

### 2. SQL Analysis – MySQL

Performed business-focused SQL analysis using:

- SELECT, WHERE, GROUP BY, and HAVING
- INNER JOIN and LEFT JOIN
- CASE statements and aggregate functions
- Common Table Expressions (CTEs)
- Subqueries and window functions
- Date-based analysis
- Carrier and lane performance comparisons

### 3. Python Analysis

Used Pandas and Python to:

- Calculate overall transportation KPIs.
- Analyse carrier and monthly performance.
- Compare lane and service-level performance.
- Identify underperforming carrier groups.
- Evaluate eligible alternative carriers.
- Estimate shipment reallocation and cost savings.
- Validate monthly carrier capacity.

### 4. Transportation Cost Optimization

Developed a scenario-based carrier reallocation approach.

The methodology:

- Identified source carrier groups with OTD below the project's 95% target.
- Identified eligible recipient carriers with OTD of at least 95%.
- Compared carriers within the same lane and service level.
- Selected recipients based on lower transportation cost per KG-KM, with higher OTD as a tie-breaker.
- Applied a 20% shipment transfer scenario.
- Validated monthly recipient capacity.
- Estimated transportation cost savings and projected OTD improvement.

### 5. Power BI Dashboard

Developed two interactive report pages:

**Page 1 – Carrier Performance Overview**
- Overall transportation KPIs.
- Monthly OTD trends.
- Carrier-wise delivery performance.
- Average transportation cost by carrier.
- Lane shipment volume.
- Service-level performance.

**Page 2 – Optimization Impact**
- Estimated cost savings.
- Proposed shipment transfers.
- Baseline versus projected OTD.
- Transportation cost comparison.
- Estimated OTD improvement.

### 6. Python Reporting Automation

Developed Python automation scripts to:

- Validate incoming shipment CSV files.
- Check required columns and shipment IDs.
- Append new records to historical shipment data.
- Prevent duplicate shipment records.
- Generate monthly and carrier performance reports.
- Generate exception reports.
- Maintain processing logs and archive incoming files.


## Key Business Findings

### 1. Overall Transportation Performance

| KPI | Result |
|---|---:|
| Total Shipments | 20,000 |
| Delivered Shipments | 18,094 |
| On-Time Shipments | 16,567 |
| Late Shipments | 1,527 |
| On-Time Delivery (OTD) | 91.56% |
| Late Delivery Rate | 8.44% |
| Total Transportation Cost | ₹10.86 Crore |
| Average Cost per Delivered Shipment | ₹6,003.13 |
| Damage Claims | 346 |
| Damage Claim Rate | 1.91% |

### 2. Carrier Performance Insights

- ReliableRoad Transport (C02) achieved the highest OTD at 96.52%.
- NorthStar Logistics (C05) delivered a strong balance of cost efficiency and delivery reliability, with 94.16% OTD.
- BudgetFreight India (C03) recorded the lowest cost per KG-KM but also the lowest OTD at 84.15%.
- PrimeMove Carriers (C04) had the highest average transportation cost per delivered shipment at ₹7,712.74.

### 3. Monthly Performance Insights

- August recorded the highest monthly OTD at 92.35%.
- June recorded the lowest monthly OTD at 90.30%.
- September recorded the lowest weighted transportation cost per KG-KM.
- Monthly OTD remained below the project's preferred 95% target throughout the year.

### 4. Optimization Scenario Results

| Metric | Result |
|---|---:|
| Proposed Shipment Transfers | 2,027 |
| Estimated Source Cost | ₹1,24,09,490.22 |
| Estimated Recipient Cost | ₹1,16,41,131.36 |
| Estimated Cost Savings | ₹7,68,358.86 |
| Estimated Cost Reduction | 6.19% |
| Baseline OTD | 91.56% |
| Projected OTD | 92.35% |
| OTD Improvement | 0.79 percentage points |

Additional validation:

- 69 carrier groups were matched with eligible recipient carriers.
- 12 source groups had no eligible recipient.
- No monthly recipient capacity violations were identified.
- Three proposed transfers used annual fallback cost rates because monthly recipient cost data was unavailable.

**Note:** Optimization results are estimates based on historical cost and delivery performance. They do not represent guaranteed future savings or delivery improvements.


## Business Recommendations

Based on the analysis, the following actions are recommended:

1. **Prioritise reliable carriers:** Consider increasing allocation to carriers such as ReliableRoad Transport where lane-level performance and available capacity support the decision.

2. **Balance cost and service:** Evaluate NorthStar Logistics as a potential cost-efficient alternative on suitable lanes and service levels.

3. **Review low-performing carrier groups:** Investigate carriers and lane combinations with consistently low OTD before making allocation changes.

4. **Optimise at lane and service level:** Avoid making carrier allocation decisions using overall carrier averages alone. Compare performance within the same lane and service level.

5. **Monitor capacity before reallocation:** Validate monthly carrier capacity before transferring additional shipment volumes.

6. **Track performance continuously:** Use automated monthly reports and Power BI dashboards to monitor OTD, transportation cost, and exceptions.

## Project Limitations & Assumptions

- The dataset is synthetic and created for portfolio and analytical demonstration.
- The optimization scenario uses historical carrier performance and cost rates.
- Projected savings are estimates and do not represent negotiated or guaranteed savings.
- Three proposed transfers used annual fallback cost rates because monthly recipient cost data was unavailable.
- Historical monthly capacity validation does not guarantee future operational capacity.
- The scenario assumes that historical delivery performance can be used as an indicator for future carrier selection.

## Conclusion

This project demonstrates an end-to-end supply chain analytics approach by combining SQL, Python, Power BI, and reporting automation.

It transforms shipment-level data into actionable insights for carrier performance management, transportation cost optimization, and operational decision-making.

The analysis estimates a potential 6.19% transportation cost reduction while improving projected OTD from 91.56% to 92.35%.

The project highlights how data-driven carrier allocation and automated performance reporting can support better transportation planning and business decisions.


## Project Structure

```text
carrier-performance-transportation-cost-optimization/
│
├── data/
│   └── raw/
│       ├── carrier_lane_eligibility.csv
│       ├── carriers.csv
│       ├── lanes.csv
│       └── shipments.csv
│
├── screenshots/
│   ├── carrier_performance_overview.png
│   └── optimization_impact.png
│
├── README.md
├── carrier_analysis_automation.py
├── carrier_analysis_configurable.py
├── carrier_performance_analysis.pbix
├── carrier_performance_analysis.sql
├── monthly_carrier_automation.py
├── python_carrier_analysis.ipynb
└── run_carrier_automation.py
```

## How to Run the Project

### SQL Analysis
1. Create the `carrier_performance_project` database in MySQL.
2. Import the shipment and reference CSV datasets.
3. Execute the SQL analysis script in MySQL Workbench.

### Python Analysis
1. Open `python_carrier_analysis.ipynb` in Google Colab.
2. Upload or connect the required project datasets.
3. Execute the notebook cells to reproduce the analysis.

### Reporting Automation
1. Place new shipment CSV files in the `data/incoming/` folder.
2. Run the monthly automation script in the configured Python environment.
3. Review the generated monthly reports and exception reports.

### Power BI
1. Open the Power BI report file (`.pbix`).
2. Review the Carrier Performance Overview page.
3. Explore the Optimization Impact page.
4. Use the date slicer to analyse different reporting periods.
   
## Power BI Dashboard Preview

### 1. Carrier Performance Overview

![Carrier Performance Overview](screenshots/carrier_performance_overview.png)

### 2. Optimization Impact

![Optimization Impact](screenshots/optimization_impact.png)
## Author

Supply Chain & Transportation Analytics Portfolio Project

**Tools:** SQL | Python | Power BI | Excel | Data Automation
