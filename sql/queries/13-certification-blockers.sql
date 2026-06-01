-- Query 13: Certification Blocker Summary
--
-- Business question: Which compliance tests are failing? These block
--                    submission to Sony, Microsoft, Nintendo, and app stores.
--
-- SQL features: CTE, FILTER, platform-specific aggregation

WITH compliance_results AS (
    SELECT
        tc.title,
        tc.priority,
        p.name AS platform,
        tr.status,
        gb.version,
        tr.error_message
    FROM test_results tr
    JOIN test_cases tc ON tc.id = tr.test_case_id
    JOIN test_suites ts ON ts.id = tc.suite_id
    JOIN test_runs r ON r.id = tr.run_id
    JOIN game_builds gb ON gb.id = r.build_id
    JOIN hardware_configs hc ON hc.id = r.config_id
    JOIN platforms p ON p.id = hc.platform_id
    WHERE ts.suite_type = 'compliance'
      AND tr.status != 'skipped'
)
SELECT
    title,
    priority,
    platform,
    COUNT(*) AS total_runs,
    COUNT(*) FILTER (WHERE status = 'passed') AS passed,
    COUNT(*) FILTER (WHERE status = 'failed') AS failed,
    ROUND(100.0 * COUNT(*) FILTER (WHERE status = 'passed')
          / NULLIF(COUNT(*), 0), 1) AS pass_rate_pct,
    CASE
        WHEN priority = 'P0' AND COUNT(*) FILTER (WHERE status = 'failed') > 0
        THEN 'SUBMISSION BLOCKER'
        WHEN COUNT(*) FILTER (WHERE status = 'failed') > 0
        THEN 'MUST FIX'
        ELSE 'PASSING'
    END AS cert_status
FROM compliance_results
GROUP BY title, priority, platform
ORDER BY
    CASE WHEN priority = 'P0' THEN 0 ELSE 1 END,
    pass_rate_pct ASC;
