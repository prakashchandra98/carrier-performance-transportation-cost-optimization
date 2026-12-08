/*
PROJECT: Carrier Performance & Transportation Cost Optimization

DATABASE: carrier_performance_project

TOOLS:
- MySQL Workbench
- Python (Pandas, NumPy)
- Power BI

DATASET:
- 20,000 simulated transportation shipments
- 6 carriers
- 12 transportation lanes
- 107 carrier-lane-service eligibility combinations

BUSINESS OBJECTIVE:
Analyze carrier delivery performance and transportation
costs, identify optimization opportunities, and estimate
the impact of reallocating shipments to better-performing
eligible carriers.

AUTHOR: Portfolio Project
*/

USE carrier_performance_project;

/* ==========================================
   SECTION 1: DATA QUALITY VALIDATION
   ========================================== */

-- 1. Check total shipment records
SELECT
    COUNT(*) AS total_shipments,
    COUNT(DISTINCT shipment_id) AS unique_shipments
FROM shipments;


-- 2. Check duplicate shipment IDs
SELECT
    shipment_id,
    COUNT(*) AS duplicate_count
FROM shipments
GROUP BY shipment_id
HAVING COUNT(*) > 1;


-- 3. Check shipment status distribution
SELECT
    shipment_status,
    COUNT(*) AS shipment_count
FROM shipments
GROUP BY shipment_status
ORDER BY shipment_count DESC;


-- 4. Check missing shipment IDs
SELECT
    COUNT(*) AS missing_shipment_ids
FROM shipments
WHERE shipment_id IS NULL;


-- 5. Validate carrier and lane references
SELECT
    COUNT(*) AS invalid_carrier_or_lane_records
FROM shipments s
LEFT JOIN carriers c
    ON s.carrier_id = c.carrier_id
LEFT JOIN lanes l
    ON s.lane_id = l.lane_id
WHERE c.carrier_id IS NULL
   OR l.lane_id IS NULL;


-- 6. Validate carrier eligibility
SELECT
    COUNT(*) AS ineligible_shipments
FROM shipments s
LEFT JOIN carrier_lane_eligibility e
    ON s.carrier_id = e.carrier_id
   AND s.lane_id = e.lane_id
   AND s.service_level = e.service_level
WHERE e.carrier_id IS NULL;

/* ==========================================
   SECTION 2: OVERALL TRANSPORTATION KPIs
   ========================================== */

-- 1. Overall shipment status and volume

SELECT
    COUNT(*) AS total_shipments,
    SUM(CASE WHEN shipment_status = 'Delivered'
        THEN 1 ELSE 0 END) AS delivered_shipments,
    SUM(CASE WHEN shipment_status = 'In Transit'
        THEN 1 ELSE 0 END) AS in_transit_shipments,
    SUM(CASE WHEN shipment_status = 'Cancelled'
        THEN 1 ELSE 0 END) AS cancelled_shipments
FROM shipments;


-- 2. On-time and late delivery performance

SELECT
    COUNT(*) AS delivered_shipments,
    SUM(on_time_flag) AS on_time_shipments,
    SUM(CASE WHEN on_time_flag = 0
        THEN 1 ELSE 0 END) AS late_shipments,
    ROUND(
        SUM(on_time_flag) * 100.0 / COUNT(*), 2
    ) AS on_time_delivery_pct,
    ROUND(
        (COUNT(*) - SUM(on_time_flag)) * 100.0 / COUNT(*), 2
    ) AS late_delivery_pct
FROM shipments
WHERE shipment_status = 'Delivered';


-- 3. Overall transportation cost

SELECT
    ROUND(SUM(transport_cost_inr), 2) AS total_transport_cost,
    ROUND(AVG(transport_cost_inr), 2) AS avg_cost_per_delivered_shipment
FROM shipments
WHERE shipment_status = 'Delivered';


-- 4. Weighted transportation cost per kg-km

SELECT
    ROUND(
        SUM(transport_cost_inr) / SUM(kg_km), 5
    ) AS weighted_cost_per_kg_km
FROM shipments
WHERE shipment_status = 'Delivered';


-- 5. Damage claim performance

SELECT
    SUM(damage_claim_flag) AS total_damage_claims,
    ROUND(
        SUM(damage_claim_flag) * 100.0 / COUNT(*), 2
    ) AS damage_claim_rate_pct
FROM shipments
WHERE shipment_status = 'Delivered';

/* ==========================================
   SECTION 3: CARRIER PERFORMANCE SCORECARD
   ========================================== */

SELECT
    s.carrier_id,
    c.carrier_name,

    COUNT(*) AS delivered_shipments,

    SUM(s.on_time_flag) AS on_time_shipments,

    SUM(CASE
        WHEN s.on_time_flag = 0 THEN 1
        ELSE 0
    END) AS late_shipments,

    ROUND(
        SUM(s.on_time_flag) * 100.0 / COUNT(*), 2
    ) AS OTD_pct,

    ROUND(
        SUM(s.transport_cost_inr), 2
    ) AS total_transport_cost,

    ROUND(
        AVG(s.transport_cost_inr), 2
    ) AS avg_cost_per_shipment,

    ROUND(
        SUM(s.transport_cost_inr) / SUM(s.kg_km), 5
    ) AS weighted_cost_per_kg_km

FROM shipments s

INNER JOIN carriers c
    ON s.carrier_id = c.carrier_id

WHERE s.shipment_status = 'Delivered'

GROUP BY
    s.carrier_id,
    c.carrier_name

ORDER BY OTD_pct DESC;

/* ==========================================
   SECTION 4: MONTHLY PERFORMANCE ANALYSIS
   ========================================== */

SELECT
    DATE_FORMAT(shipment_date, '%Y-%m') AS shipment_month,

    COUNT(*) AS total_shipments,

    SUM(CASE
        WHEN shipment_status = 'Delivered' THEN 1
        ELSE 0
    END) AS delivered_shipments,

    SUM(CASE
        WHEN shipment_status = 'Cancelled' THEN 1
        ELSE 0
    END) AS cancelled_shipments,

    SUM(CASE
        WHEN shipment_status = 'In Transit' THEN 1
        ELSE 0
    END) AS in_transit_shipments,

    SUM(CASE
        WHEN shipment_status = 'Delivered'
        THEN on_time_flag
        ELSE 0
    END) AS on_time_shipments,

    ROUND(
        SUM(CASE
            WHEN shipment_status = 'Delivered'
            THEN on_time_flag
            ELSE 0
        END) * 100.0 /
        NULLIF(SUM(CASE
            WHEN shipment_status = 'Delivered' THEN 1
            ELSE 0
        END), 0), 2
    ) AS OTD_pct,

    ROUND(
        SUM(CASE
            WHEN shipment_status = 'Delivered'
            THEN transport_cost_inr
            ELSE 0
        END), 2
    ) AS total_transport_cost,

    ROUND(
        SUM(CASE
            WHEN shipment_status = 'Delivered'
            THEN transport_cost_inr
            ELSE 0
        END) /
        NULLIF(SUM(CASE
            WHEN shipment_status = 'Delivered'
            THEN kg_km
            ELSE 0
        END), 0), 5
    ) AS weighted_cost_per_kg_km

FROM shipments

GROUP BY DATE_FORMAT(shipment_date, '%Y-%m')

ORDER BY shipment_month;

/* ==========================================
   SECTION 5: LANE AND SERVICE PERFORMANCE
   ========================================== */

SELECT
    s.lane_id,
    s.service_level,
    s.carrier_id,
    c.carrier_name,

    COUNT(*) AS delivered_shipments,
    SUM(s.on_time_flag) AS on_time_shipments,

    ROUND(
        SUM(s.on_time_flag) * 100.0 / COUNT(*), 2
    ) AS OTD_pct,

    ROUND(
        SUM(s.transport_cost_inr) / SUM(s.kg_km), 5
    ) AS weighted_cost_per_kg_km,

    ROUND(
        AVG(CASE
            WHEN s.on_time_flag = 0 THEN s.delay_days
        END), 2
    ) AS avg_delay_days

FROM shipments s

INNER JOIN carriers c
    ON s.carrier_id = c.carrier_id

WHERE s.shipment_status = 'Delivered'

GROUP BY
    s.lane_id,
    s.service_level,
    s.carrier_id,
    c.carrier_name

HAVING COUNT(*) >= 30

ORDER BY
    s.lane_id,
    s.service_level,
    OTD_pct DESC;
    
    /* ==========================================
   SECTION 6A: CARRIER ELIGIBILITY VALIDATION
   ========================================== */

SELECT
    COUNT(*) AS total_shipments,

    SUM(CASE
        WHEN e.carrier_id IS NULL THEN 1
        ELSE 0
    END) AS ineligible_shipments

FROM shipments s

LEFT JOIN carrier_lane_eligibility e
    ON s.carrier_id = e.carrier_id
   AND s.lane_id = e.lane_id
   AND s.service_level = e.service_level;
   
   
   /* ==========================================
   SECTION 6B: MONTHLY CAPACITY VALIDATION
   ========================================== */

SELECT
    s.carrier_id,
    s.lane_id,
    s.service_level,

    DATE_FORMAT(s.shipment_date, '%Y-%m') AS shipment_month,

    COUNT(*) AS monthly_shipments,
    e.capacity_per_month,

    e.capacity_per_month - COUNT(*) AS remaining_capacity

FROM shipments s

INNER JOIN carrier_lane_eligibility e
    ON s.carrier_id = e.carrier_id
   AND s.lane_id = e.lane_id
   AND s.service_level = e.service_level

GROUP BY
    s.carrier_id,
    s.lane_id,
    s.service_level,
    DATE_FORMAT(s.shipment_date, '%Y-%m'),
    e.capacity_per_month

ORDER BY
    s.carrier_id,
    s.lane_id,
    s.service_level,
    shipment_month;
    
    /* ==========================================
   SECTION 7: CARRIER OPTIMIZATION MAPPING
   ========================================== */

WITH carrier_lane_performance AS (

    SELECT
        s.lane_id,
        s.service_level,
        s.carrier_id,

        COUNT(*) AS delivered_shipments,

        ROUND(
            SUM(s.on_time_flag) * 100.0 / COUNT(*), 2
        ) AS OTD_pct,

        SUM(s.transport_cost_inr) AS total_cost,
        SUM(s.kg_km) AS total_kg_km,

        SUM(s.transport_cost_inr) / SUM(s.kg_km)
            AS cost_per_kg_km

    FROM shipments s

    WHERE s.shipment_status = 'Delivered'

    GROUP BY
        s.lane_id,
        s.service_level,
        s.carrier_id

    HAVING COUNT(*) >= 30
),

source_carriers AS (

    SELECT *
    FROM carrier_lane_performance
    WHERE OTD_pct < 95

),

recipient_carriers AS (

    SELECT *
    FROM carrier_lane_performance
    WHERE OTD_pct >= 95

),

eligible_matches AS (

    SELECT
        src.lane_id,
        src.service_level,

        src.carrier_id AS source_carrier_id,
        src.delivered_shipments AS source_shipments,
        src.OTD_pct AS source_OTD,
        src.cost_per_kg_km AS source_cost_per_kg_km,

        rec.carrier_id AS recipient_carrier_id,
        rec.delivered_shipments AS recipient_shipments,
        rec.OTD_pct AS recipient_OTD,
        rec.cost_per_kg_km AS recipient_cost_per_kg_km,

        ROW_NUMBER() OVER (
            PARTITION BY
                src.lane_id,
                src.service_level,
                src.carrier_id

            ORDER BY
                rec.cost_per_kg_km ASC,
                rec.OTD_pct DESC
        ) AS recipient_rank

    FROM source_carriers src

    INNER JOIN recipient_carriers rec
        ON src.lane_id = rec.lane_id
       AND src.service_level = rec.service_level

    INNER JOIN carrier_lane_eligibility e
        ON rec.carrier_id = e.carrier_id
       AND rec.lane_id = e.lane_id
       AND rec.service_level = e.service_level
)

SELECT
    lane_id,
    service_level,

    source_carrier_id,
    source_shipments,
    source_OTD,
    ROUND(source_cost_per_kg_km, 5) AS source_cost_per_kg_km,

    recipient_carrier_id,
    recipient_shipments,
    recipient_OTD,
    ROUND(recipient_cost_per_kg_km, 5) AS recipient_cost_per_kg_km,

    ROUND(
        source_cost_per_kg_km - recipient_cost_per_kg_km, 5
    ) AS cost_difference_per_kg_km

FROM eligible_matches

WHERE recipient_rank = 1

ORDER BY
    lane_id,
    service_level,
    source_carrier_id;
    
    /* ==========================================
   SECTION 8: OPTIMIZATION SCENARIO IMPACT
   ========================================== */

WITH carrier_lane_performance AS (

    SELECT
        s.lane_id,
        s.service_level,
        s.carrier_id,

        COUNT(*) AS delivered_shipments,

        SUM(s.on_time_flag) * 100.0 / COUNT(*) AS OTD_pct,

        SUM(s.transport_cost_inr) / SUM(s.kg_km)
            AS cost_per_kg_km

    FROM shipments s

    WHERE s.shipment_status = 'Delivered'

    GROUP BY
        s.lane_id,
        s.service_level,
        s.carrier_id

    HAVING COUNT(*) >= 30
),

source_carriers AS (

    SELECT *
    FROM carrier_lane_performance
    WHERE OTD_pct < 95
),

recipient_carriers AS (

    SELECT *
    FROM carrier_lane_performance
    WHERE OTD_pct >= 95
),

eligible_matches AS (

    SELECT
        src.lane_id,
        src.service_level,

        src.carrier_id AS source_carrier_id,
        src.delivered_shipments AS source_shipments,
        src.OTD_pct AS source_OTD,
        src.cost_per_kg_km AS source_cost_per_kg_km,

        rec.carrier_id AS recipient_carrier_id,
        rec.OTD_pct AS recipient_OTD,
        rec.cost_per_kg_km AS recipient_cost_per_kg_km,

        ROW_NUMBER() OVER (
            PARTITION BY
                src.lane_id,
                src.service_level,
                src.carrier_id

            ORDER BY
                rec.cost_per_kg_km ASC,
                rec.OTD_pct DESC
        ) AS recipient_rank

    FROM source_carriers src

    INNER JOIN recipient_carriers rec
        ON src.lane_id = rec.lane_id
       AND src.service_level = rec.service_level

    INNER JOIN carrier_lane_eligibility e
        ON rec.carrier_id = e.carrier_id
       AND rec.lane_id = e.lane_id
       AND rec.service_level = e.service_level
),

best_matches AS (

    SELECT *
    FROM eligible_matches
    WHERE recipient_rank = 1
),

monthly_source AS (

    SELECT
        s.lane_id,
        s.service_level,
        s.carrier_id AS source_carrier_id,

        DATE_FORMAT(s.shipment_date, '%Y-%m') AS shipment_month,

        COUNT(*) AS monthly_source_shipments,

        SUM(s.kg_km) AS monthly_source_kg_km,

        SUM(s.transport_cost_inr) AS monthly_source_cost

    FROM shipments s

    WHERE s.shipment_status = 'Delivered'

    GROUP BY
        s.lane_id,
        s.service_level,
        s.carrier_id,
        DATE_FORMAT(s.shipment_date, '%Y-%m')
),

transfers AS (

    SELECT
        ms.*,

        bm.recipient_carrier_id,
        bm.source_OTD,
        bm.recipient_OTD,
        bm.source_cost_per_kg_km,
        bm.recipient_cost_per_kg_km,

        FLOOR(ms.monthly_source_shipments * 0.20)
            AS proposed_transfers

    FROM monthly_source ms

    INNER JOIN best_matches bm
        ON ms.lane_id = bm.lane_id
       AND ms.service_level = bm.service_level
       AND ms.source_carrier_id = bm.source_carrier_id
),

scenario AS (

    SELECT
        *,

        monthly_source_kg_km *
        proposed_transfers / monthly_source_shipments
            AS transferred_kg_km

    FROM transfers
)

SELECT
    SUM(proposed_transfers) AS proposed_transfer_shipments,

    ROUND(
        SUM(transferred_kg_km * source_cost_per_kg_km), 2
    ) AS estimated_source_cost_inr,

    ROUND(
        SUM(transferred_kg_km * recipient_cost_per_kg_km), 2
    ) AS estimated_recipient_cost_inr,

    ROUND(
        SUM(
            transferred_kg_km *
            (source_cost_per_kg_km - recipient_cost_per_kg_km)
        ), 2
    ) AS projected_cost_savings_inr,

    ROUND(
        SUM(
            transferred_kg_km *
            (source_cost_per_kg_km - recipient_cost_per_kg_km)
        ) * 100.0 /
        NULLIF(
            SUM(transferred_kg_km * source_cost_per_kg_km), 0
        ), 2
    ) AS projected_savings_pct,

    ROUND(
        SUM(
            proposed_transfers *
            (recipient_OTD - source_OTD) / 100
        ), 2
    ) AS expected_additional_on_time_shipments

FROM scenario;