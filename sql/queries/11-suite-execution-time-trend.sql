-- Query 11: Test Suite Execution Time Trend
--
-- Business question: Are our test runs getting slower over time?
--                    Do we need to optimize or split suites?
--
-- SQL features: CTE, DATE_TRUNC, SUM, rolling average window function

WITH params AS (
    SELECT
        4 AS rolling_window_weeks  -- number of weeks to average for trend smoothing
),
weekly_duration AS (
    SELECT
        DATE_TRUNC('week', r.started_at)::date AS week_start,
        ts.name AS suite_name,
        COUNT(DISTINCT r.id) AS num_runs,
        ROUND(AVG(EXTRACT(EPOCH FROM (r.finished_at - r.started_at)) / 60), 1)
            AS avg_run_minutes,
        ROUND(SUM(tr.duration_ms) / 1000.0 / 60.0, 1) AS total_test_minutes
    FROM test_results tr
    JOIN test_cases tc ON tc.id = tr.test_case_id
    JOIN test_suites ts ON ts.id = tc.suite_id
    JOIN test_runs r ON r.id = tr.run_id
    WHERE tr.status != 'skipped'
    GROUP BY 1, 2
)
SELECT
    week_start,
    suite_name,
    num_runs,
    avg_run_minutes,
    total_test_minutes,
    ROUND(AVG(avg_run_minutes) OVER (
        PARTITION BY suite_name
        ORDER BY week_start
        ROWS BETWEEN ((SELECT rolling_window_weeks FROM params) - 1) PRECEDING AND CURRENT ROW
    ), 1) AS rolling_4wk_avg_min
FROM weekly_duration
ORDER BY suite_name, week_start;
