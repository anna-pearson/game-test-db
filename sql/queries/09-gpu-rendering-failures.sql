-- Query 09: GPU-Specific Rendering Failures
--
-- Business question: Which GPUs cause the most rendering test failures?
--                    Do we need GPU-specific fixes or driver workarounds?
--
-- SQL features: ARRAY_AGG, GROUP BY, multi-table JOIN, FILTER

SELECT
    hc.gpu,
    hc.gpu_tier,
    p.name AS platform,
    COUNT(*) FILTER (WHERE tr.status != 'skipped') AS total_executed,
    COUNT(*) FILTER (WHERE tr.status = 'failed') AS failed,
    COUNT(*) FILTER (WHERE tr.status = 'crashed') AS crashed,
    ROUND(100.0 * COUNT(*) FILTER (WHERE tr.status IN ('failed', 'crashed'))
          / NULLIF(COUNT(*) FILTER (WHERE tr.status != 'skipped'), 0), 2
    ) AS failure_rate_pct,
    ARRAY_AGG(DISTINCT tc.title ORDER BY tc.title)
        FILTER (WHERE tr.status IN ('failed', 'crashed'))
        AS failing_tests
FROM test_results tr
JOIN test_cases tc ON tc.id = tr.test_case_id
JOIN test_runs r ON r.id = tr.run_id
JOIN hardware_configs hc ON hc.id = r.config_id
JOIN platforms p ON p.id = hc.platform_id
WHERE tc.area = 'Rendering'
GROUP BY hc.gpu, hc.gpu_tier, p.name
HAVING COUNT(*) FILTER (WHERE tr.status IN ('failed', 'crashed')) > 0
ORDER BY failure_rate_pct DESC;
