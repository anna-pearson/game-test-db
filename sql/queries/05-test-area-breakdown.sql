-- Query 05: Test Area Breakdown — Which Game Systems Break Most
--
-- Business question: Is Combat more unstable than Rendering? Is AI/Pathfinding
--                    the biggest source of failures? Where should we focus QA effort?
--
-- SQL features: CTE, RANK window function, conditional aggregation

WITH area_stats AS (
    SELECT
        tc.area,
        COUNT(DISTINCT tc.id) AS num_tests,
        COUNT(*) FILTER (WHERE tr.status != 'skipped') AS total_executed,
        COUNT(*) FILTER (WHERE tr.status = 'passed') AS passed,
        COUNT(*) FILTER (WHERE tr.status = 'failed') AS failed,
        COUNT(*) FILTER (WHERE tr.status = 'crashed') AS crashed,
        COUNT(*) FILTER (WHERE tr.status = 'flaky') AS flaky
    FROM test_results tr
    JOIN test_cases tc ON tc.id = tr.test_case_id
    GROUP BY tc.area
)
SELECT
    area,
    num_tests,
    total_executed,
    failed + crashed AS total_failures,
    ROUND(100.0 * (failed + crashed) / NULLIF(total_executed, 0), 2) AS failure_rate_pct,
    flaky,
    ROUND(100.0 * flaky / NULLIF(total_executed, 0), 2) AS flaky_rate_pct,
    RANK() OVER (ORDER BY (failed + crashed)::float / NULLIF(total_executed, 0) DESC)
        AS instability_rank
FROM area_stats
ORDER BY instability_rank;
