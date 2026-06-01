-- Query 15: Nightly vs Weekly Run Comparison
--
-- Business question: Do nightly runs catch the same issues as weekly full runs?
--                    Are nightly runs worth the infrastructure cost?
--
-- SQL features: CTE, CASE, comparative aggregation across run types

WITH run_type_stats AS (
    SELECT
        r.run_type,
        tc.area,
        COUNT(*) FILTER (WHERE tr.status != 'skipped') AS total_executed,
        COUNT(*) FILTER (WHERE tr.status = 'passed') AS passed,
        COUNT(*) FILTER (WHERE tr.status = 'failed') AS failed,
        COUNT(*) FILTER (WHERE tr.status = 'crashed') AS crashed,
        COUNT(*) FILTER (WHERE tr.status = 'flaky') AS flaky,
        ROUND(AVG(tr.duration_ms), 0) AS avg_duration_ms
    FROM test_results tr
    JOIN test_cases tc ON tc.id = tr.test_case_id
    JOIN test_runs r ON r.id = tr.run_id
    WHERE r.run_type IN ('nightly', 'weekly')
    GROUP BY r.run_type, tc.area
)
SELECT
    area,
    MAX(total_executed) FILTER (WHERE run_type = 'nightly') AS nightly_executed,
    MAX(total_executed) FILTER (WHERE run_type = 'weekly') AS weekly_executed,
    MAX(failed + crashed) FILTER (WHERE run_type = 'nightly') AS nightly_failures,
    MAX(failed + crashed) FILTER (WHERE run_type = 'weekly') AS weekly_failures,
    ROUND(100.0 * MAX(passed) FILTER (WHERE run_type = 'nightly')
          / NULLIF(MAX(total_executed) FILTER (WHERE run_type = 'nightly'), 0), 1)
        AS nightly_pass_rate,
    ROUND(100.0 * MAX(passed) FILTER (WHERE run_type = 'weekly')
          / NULLIF(MAX(total_executed) FILTER (WHERE run_type = 'weekly'), 0), 1)
        AS weekly_pass_rate,
    CASE
        WHEN MAX(failed + crashed) FILTER (WHERE run_type = 'nightly') >=
             MAX(failed + crashed) FILTER (WHERE run_type = 'weekly')
        THEN 'NIGHTLY CATCHES ALL'
        ELSE 'WEEKLY FINDS MORE'
    END AS coverage_comparison
FROM run_type_stats
GROUP BY area
ORDER BY area;
