-- NORTHSTAR CARGO | DuckDB analytical layer
-- All data is fictional and synthetic.

CREATE OR REPLACE VIEW events AS
SELECT * FROM read_csv_auto('data/synthetic_events.csv', header=true);

CREATE OR REPLACE VIEW quotes AS
SELECT * FROM read_csv_auto('data/synthetic_quotes.csv', header=true);

CREATE OR REPLACE VIEW shipments AS
SELECT * FROM read_csv_auto('data/synthetic_shipments.csv', header=true);

-- 1. Digital event performance
COPY (
    SELECT
        event_name,
        COUNT(*) AS total_events,
        COUNT(DISTINCT user_id) AS unique_users,
        COUNT(DISTINCT session_id) AS sessions
    FROM events
    GROUP BY event_name
    ORDER BY total_events DESC
) TO 'outputs/sql_event_performance.csv' (HEADER, DELIMITER ',');

-- 2. Sequential quote funnel
COPY (
    WITH session_events AS (
        SELECT
            session_id,
            MIN(event_timestamp) FILTER (
                WHERE event_name = 'quote_start'
            ) AS quote_start_time,
            MIN(event_timestamp) FILTER (
                WHERE event_name = 'quote_step_complete'
                  AND TRY_CAST(step_number AS INTEGER) = 1
            ) AS step1_time,
            MIN(event_timestamp) FILTER (
                WHERE event_name = 'quote_step_complete'
                  AND TRY_CAST(step_number AS INTEGER) = 2
            ) AS step2_time,
            MIN(event_timestamp) FILTER (
                WHERE event_name = 'quote_submit'
            ) AS submit_time
        FROM events
        GROUP BY session_id
    ),
    funnel AS (
        SELECT
            COUNT(*) FILTER (
                WHERE quote_start_time IS NOT NULL
            ) AS quote_starts,
            COUNT(*) FILTER (
                WHERE quote_start_time IS NOT NULL
                  AND step1_time > quote_start_time
            ) AS step1_completed,
            COUNT(*) FILTER (
                WHERE quote_start_time IS NOT NULL
                  AND step1_time > quote_start_time
                  AND step2_time > step1_time
            ) AS step2_completed,
            COUNT(*) FILTER (
                WHERE quote_start_time IS NOT NULL
                  AND step1_time > quote_start_time
                  AND step2_time > step1_time
                  AND submit_time > step2_time
            ) AS quote_submissions
        FROM session_events
    )
    SELECT
        quote_starts,
        step1_completed,
        step2_completed,
        quote_submissions,
        ROUND(100.0 * step1_completed / NULLIF(quote_starts, 0), 2)
            AS start_to_step1_pct,
        ROUND(100.0 * step2_completed / NULLIF(step1_completed, 0), 2)
            AS step1_to_step2_pct,
        ROUND(100.0 * quote_submissions / NULLIF(step2_completed, 0), 2)
            AS step2_to_submit_pct,
        ROUND(100.0 * quote_submissions / NULLIF(quote_starts, 0), 2)
            AS overall_conversion_pct
    FROM funnel
) TO 'outputs/sql_quote_funnel.csv' (HEADER, DELIMITER ',');

-- 3. Commercial KPIs
COPY (
    SELECT
        COUNT(*) AS total_quotes,
        COUNT(*) FILTER (WHERE quote_status = 'accepted') AS accepted_quotes,
        COUNT(*) FILTER (WHERE quote_status = 'declined') AS declined_quotes,
        ROUND(
            100.0 * COUNT(*) FILTER (WHERE quote_status = 'accepted')
            / NULLIF(COUNT(*), 0), 2
        ) AS acceptance_rate_pct,
        ROUND(SUM(quoted_revenue_eur), 2) AS total_quoted_value_eur,
        ROUND(
            SUM(quoted_revenue_eur) FILTER (WHERE quote_status = 'accepted'),
            2
        ) AS accepted_quoted_value_eur,
        ROUND(AVG(quoted_revenue_eur), 2) AS average_quote_value_eur
    FROM quotes
) TO 'outputs/sql_commercial_kpis.csv' (HEADER, DELIMITER ',');

-- 4. Commercial performance by route
COPY (
    SELECT
        origin_country,
        destination_country,
        COUNT(*) AS quotes,
        COUNT(*) FILTER (WHERE quote_status = 'accepted') AS accepted_quotes,
        ROUND(SUM(quoted_revenue_eur), 2) AS quoted_value_eur,
        ROUND(
            100.0 * COUNT(*) FILTER (WHERE quote_status = 'accepted')
            / NULLIF(COUNT(*), 0), 2
        ) AS acceptance_rate_pct
    FROM quotes
    GROUP BY origin_country, destination_country
    ORDER BY quoted_value_eur DESC
) TO 'outputs/sql_commercial_by_route.csv' (HEADER, DELIMITER ',');

-- 5. Operational KPIs
COPY (
    SELECT
        COUNT(*) AS total_shipments,
        COUNT(*) FILTER (WHERE on_time = true) AS on_time_shipments,
        COUNT(*) FILTER (WHERE on_time = false) AS delayed_shipments,
        ROUND(100.0 * AVG(CAST(on_time AS INTEGER)), 2)
            AS on_time_delivery_pct,
        ROUND(AVG(actual_transit_hours), 2) AS avg_actual_transit_hours,
        ROUND(AVG(planned_transit_hours), 2) AS avg_planned_transit_hours,
        ROUND(SUM(revenue_eur), 2) AS shipment_revenue_eur
    FROM shipments
) TO 'outputs/sql_operational_kpis.csv' (HEADER, DELIMITER ',');

-- 6. Delays by cause
COPY (
    SELECT
        delay_reason,
        COUNT(*) AS delayed_shipments,
        ROUND(
            100.0 * COUNT(*) /
            NULLIF((SELECT COUNT(*) FROM shipments WHERE on_time = false), 0),
            2
        ) AS share_of_delays_pct
    FROM shipments
    WHERE on_time = false
    GROUP BY delay_reason
    ORDER BY delayed_shipments DESC
) TO 'outputs/sql_delay_reasons.csv' (HEADER, DELIMITER ',');

-- 7. Operational performance by route
COPY (
    SELECT
        origin_country,
        destination_country,
        COUNT(*) AS shipments,
        ROUND(100.0 * AVG(CAST(on_time AS INTEGER)), 2)
            AS on_time_delivery_pct,
        ROUND(AVG(actual_transit_hours), 2)
            AS avg_actual_transit_hours,
        ROUND(SUM(revenue_eur), 2) AS shipment_revenue_eur
    FROM shipments
    GROUP BY origin_country, destination_country
    ORDER BY on_time_delivery_pct ASC
) TO 'outputs/sql_operational_by_route.csv' (HEADER, DELIMITER ',');

-- 8. Referential integrity checks
COPY (
    SELECT 'duplicate_quote_ids' AS check_name,
           COUNT(*) - COUNT(DISTINCT quote_id) AS issue_count
    FROM quotes
    UNION ALL
    SELECT 'duplicate_shipment_ids',
           COUNT(*) - COUNT(DISTINCT shipment_id)
    FROM shipments
    UNION ALL
    SELECT 'shipments_without_quote',
           COUNT(*)
    FROM shipments s
    LEFT JOIN quotes q ON s.quote_id = q.quote_id
    WHERE q.quote_id IS NULL
    UNION ALL
    SELECT 'shipments_linked_to_unaccepted_quote',
           COUNT(*)
    FROM shipments s
    JOIN quotes q ON s.quote_id = q.quote_id
    WHERE q.quote_status <> 'accepted'
) TO 'outputs/sql_data_quality.csv' (HEADER, DELIMITER ',');
