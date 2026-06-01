-- Query 01: Build-Over-Build Pass Rate Trend
--
-- Business question: Is the game getting more stable with each build?
--                    What's the pass rate trend over recent builds?
--
-- SQL features: CTE, DATE_TRUNC, FILTER, window function (rolling average)

WITH params AS (
    SELECT
        5 AS rolling_window_size  -- number of builds to average for trend smoothing
),
build_stats AS (
    SELECT
        gb.id AS build_id,
        gb.version,
        gb.build_type,
        gb.built_at::date AS build_date,
        COUNT(*) FILTER (WHERE tr.status = 'passed') AS passed,
        COUNT(*) FILTER (WHERE tr.status = 'failed') AS failed,
        COUNT(*) FILTER (WHERE tr.status = 'crashed') AS crashed,
        COUNT(*) FILTER (WHERE tr.status != 'skipped') AS executed
    FROM test_results tr
    JOIN test_runs r ON r.id = tr.run_id
    JOIN game_builds gb ON gb.id = r.build_id
    GROUP BY gb.id, gb.version, gb.build_type, gb.built_at
)
SELECT
    version,
    build_type,
    build_date,
    passed,
    failed,
    crashed,
    ROUND(100.0 * passed / NULLIF(executed, 0), 2) AS pass_rate_pct,
    ROUND(AVG(100.0 * passed / NULLIF(executed, 0)) OVER (
        ORDER BY build_id
        ROWS BETWEEN ((SELECT rolling_window_size FROM params) - 1) PRECEDING AND CURRENT ROW
    ), 2) AS rolling_build_avg
FROM build_stats
ORDER BY build_id;
