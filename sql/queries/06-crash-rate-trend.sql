-- Query 06: Crash Rate Trend by Platform and Build
--
-- Business question: Are crashes increasing or decreasing?
--                    Which platforms crash most often?
--
-- SQL features: DATE_TRUNC, FILTER, window function, multi-table JOIN

WITH params AS (
    SELECT
        3 AS rolling_window_weeks  -- number of weeks to average for trend smoothing
),
weekly_crashes AS (
    SELECT
        DATE_TRUNC('week', cr.occurred_at)::date AS week_start,
        p.name AS platform,
        cr.crash_type,
        COUNT(*) AS crash_count
    FROM crash_reports cr
    JOIN hardware_configs hc ON hc.id = cr.config_id
    JOIN platforms p ON p.id = hc.platform_id
    GROUP BY 1, 2, 3
),
weekly_totals AS (
    SELECT
        week_start,
        platform,
        SUM(crash_count) AS total_crashes,
        COUNT(DISTINCT crash_type) AS unique_crash_types
    FROM weekly_crashes
    GROUP BY 1, 2
)
SELECT
    week_start,
    platform,
    total_crashes,
    unique_crash_types,
    ROUND(AVG(total_crashes) OVER (
        PARTITION BY platform
        ORDER BY week_start
        ROWS BETWEEN ((SELECT rolling_window_weeks FROM params) - 1) PRECEDING AND CURRENT ROW
    ), 1) AS rolling_avg
FROM weekly_totals
ORDER BY week_start, platform;
