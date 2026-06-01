-- Query 02: Platform-Specific Failure Rates
--
-- Business question: Which platforms are least stable?
--                    Are there platform-specific bugs we're missing?
--
-- SQL features: Conditional aggregation, FILTER, CASE, multi-table JOIN

WITH params AS (
    SELECT
        10 AS high_fail_rate_pct  -- failure rate above this % is flagged as HIGH FAIL RATE
)
SELECT
    p.name AS platform,
    hc.gpu_tier,
    COUNT(*) FILTER (WHERE tr.status != 'skipped') AS total_executed,
    COUNT(*) FILTER (WHERE tr.status = 'passed') AS passed,
    COUNT(*) FILTER (WHERE tr.status = 'failed') AS failed,
    COUNT(*) FILTER (WHERE tr.status = 'crashed') AS crashed,
    COUNT(*) FILTER (WHERE tr.status = 'flaky') AS flaky,
    ROUND(100.0 * COUNT(*) FILTER (WHERE tr.status = 'passed')
          / NULLIF(COUNT(*) FILTER (WHERE tr.status != 'skipped'), 0), 2
    ) AS pass_rate_pct,
    ROUND(100.0 * COUNT(*) FILTER (WHERE tr.status = 'crashed')
          / NULLIF(COUNT(*) FILTER (WHERE tr.status != 'skipped'), 0), 2
    ) AS crash_rate_pct,
    CASE
        WHEN COUNT(*) FILTER (WHERE tr.status = 'crashed') > 0 THEN 'HAS CRASHES'
        WHEN 100.0 * COUNT(*) FILTER (WHERE tr.status = 'failed')
             / NULLIF(COUNT(*) FILTER (WHERE tr.status != 'skipped'), 0)
             > (SELECT high_fail_rate_pct FROM params) THEN 'HIGH FAIL RATE'
        ELSE 'STABLE'
    END AS health
FROM test_results tr
JOIN test_runs r ON r.id = tr.run_id
JOIN hardware_configs hc ON hc.id = r.config_id
JOIN platforms p ON p.id = hc.platform_id
GROUP BY p.name, hc.gpu_tier
ORDER BY pass_rate_pct ASC;
