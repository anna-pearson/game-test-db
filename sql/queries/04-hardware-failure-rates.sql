-- Query 04: Hardware Configs with Highest Failure Rates
--
-- Business question: Which specific hardware configurations cause the most
--                    test failures? Should we add targeted fixes or drop support?
--
-- SQL features: JOIN across 3 tables, GROUP BY, HAVING, percentage calculation

WITH params AS (
    SELECT
        50 AS min_executions  -- configs with fewer runs are excluded (not enough data)
)
SELECT
    hc.config_name,
    hc.gpu,
    hc.cpu,
    hc.ram_gb,
    hc.os,
    hc.gpu_tier,
    p.name AS platform,
    COUNT(*) FILTER (WHERE tr.status != 'skipped') AS total_executed,
    COUNT(*) FILTER (WHERE tr.status = 'failed') AS failed,
    COUNT(*) FILTER (WHERE tr.status = 'crashed') AS crashed,
    ROUND(100.0 * COUNT(*) FILTER (WHERE tr.status IN ('failed', 'crashed'))
          / NULLIF(COUNT(*) FILTER (WHERE tr.status != 'skipped'), 0), 2
    ) AS failure_rate_pct
FROM test_results tr
JOIN test_runs r ON r.id = tr.run_id
JOIN hardware_configs hc ON hc.id = r.config_id
JOIN platforms p ON p.id = hc.platform_id
GROUP BY hc.id, hc.config_name, hc.gpu, hc.cpu, hc.ram_gb, hc.os, hc.gpu_tier, p.name
HAVING COUNT(*) FILTER (WHERE tr.status != 'skipped') > (SELECT min_executions FROM params)
ORDER BY failure_rate_pct DESC;
