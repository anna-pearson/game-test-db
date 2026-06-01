-- Query 12: Flaky Test Detection Across Platforms
--
-- Business question: Which tests pass sometimes and fail other times?
--                    These need to be fixed or quarantined.
--
-- SQL features: Conditional aggregation, HAVING, instability percentage, CASE

WITH params AS (
    SELECT
        0.15 AS quarantine_threshold,  -- instability ratio above this = quarantine
        0.05 AS investigate_threshold, -- instability ratio above this = investigate
        20   AS max_results            -- limit output rows
)
SELECT
    tc.title,
    tc.area,
    ts.name AS suite,
    COUNT(*) FILTER (WHERE tr.status != 'skipped') AS total_executions,
    COUNT(*) FILTER (WHERE tr.status = 'passed') AS passed,
    COUNT(*) FILTER (WHERE tr.status = 'failed') AS failed,
    COUNT(*) FILTER (WHERE tr.status = 'flaky') AS flaky,
    COUNT(*) FILTER (WHERE tr.status = 'crashed') AS crashed,
    ROUND(100.0 * COUNT(*) FILTER (WHERE tr.status IN ('failed', 'flaky', 'crashed'))
          / NULLIF(COUNT(*) FILTER (WHERE tr.status != 'skipped'), 0), 2
    ) AS instability_pct,
    CASE
        WHEN COUNT(*) FILTER (WHERE tr.status IN ('failed', 'flaky', 'crashed'))::float
             / NULLIF(COUNT(*) FILTER (WHERE tr.status != 'skipped'), 0)
             > (SELECT quarantine_threshold FROM params)
        THEN 'QUARANTINE'
        WHEN COUNT(*) FILTER (WHERE tr.status IN ('failed', 'flaky', 'crashed'))::float
             / NULLIF(COUNT(*) FILTER (WHERE tr.status != 'skipped'), 0)
             > (SELECT investigate_threshold FROM params)
        THEN 'INVESTIGATE'
        ELSE 'MONITOR'
    END AS action
FROM test_results tr
JOIN test_cases tc ON tc.id = tr.test_case_id
JOIN test_suites ts ON ts.id = tc.suite_id
WHERE tr.status != 'skipped'
GROUP BY tc.id, tc.title, tc.area, ts.name
HAVING COUNT(*) FILTER (WHERE tr.status IN ('failed', 'flaky', 'crashed')) > 0
ORDER BY instability_pct DESC
LIMIT (SELECT max_results FROM params);
