-- Query 10: Known Issue Resolution Time by Severity
--
-- Business question: How long does it take to fix bugs by severity?
--                    Are blockers being prioritized?
--
-- SQL features: AVG + EXTRACT(epoch), CASE for custom sort, FILTER

SELECT
    severity,
    COUNT(*) AS total_issues,
    COUNT(*) FILTER (WHERE resolved_at IS NOT NULL) AS resolved,
    COUNT(*) FILTER (WHERE status = 'open') AS still_open,
    ROUND(
        AVG(EXTRACT(EPOCH FROM (resolved_at - created_at)) / 3600)
        FILTER (WHERE resolved_at IS NOT NULL),
        1
    ) AS avg_hours_to_resolve,
    ROUND(
        MIN(EXTRACT(EPOCH FROM (resolved_at - created_at)) / 3600)
        FILTER (WHERE resolved_at IS NOT NULL),
        1
    ) AS fastest_hours,
    ROUND(
        MAX(EXTRACT(EPOCH FROM (resolved_at - created_at)) / 3600)
        FILTER (WHERE resolved_at IS NOT NULL),
        1
    ) AS slowest_hours
FROM known_issues
GROUP BY severity
ORDER BY
    CASE severity
        WHEN 'blocker'  THEN 1
        WHEN 'critical' THEN 2
        WHEN 'major'    THEN 3
        WHEN 'minor'    THEN 4
        WHEN 'trivial'  THEN 5
    END;
