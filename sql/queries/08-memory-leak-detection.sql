-- Query 08: Memory Usage Trend (Leak Detection)
--
-- Business question: Is memory usage growing across builds for any scene?
--                    This would indicate a memory leak.
--
-- SQL features: Window function (LAG) for trend detection, CASE, COALESCE

WITH params AS (
    SELECT
        500 AS significant_growth_mb,  -- memory growth above this in 5 builds = flagged
        5   AS min_builds_for_history, -- skip builds without enough LAG history
        30  AS max_results             -- limit output rows
),
memory_by_build AS (
    SELECT
        gb.id AS build_id,
        gb.version,
        pb.scene_name,
        hc.gpu_tier,
        ROUND(AVG(pb.memory_mb), 0) AS avg_memory_mb,
        MAX(pb.memory_mb) AS peak_memory_mb
    FROM perf_benchmarks pb
    JOIN test_runs r ON r.id = pb.run_id
    JOIN game_builds gb ON gb.id = r.build_id
    JOIN hardware_configs hc ON hc.id = r.config_id
    GROUP BY gb.id, gb.version, pb.scene_name, hc.gpu_tier
),
with_trend AS (
    SELECT
        *,
        LAG(avg_memory_mb, 1) OVER w AS prev_1_mb,
        LAG(avg_memory_mb, 3) OVER w AS prev_3_mb,
        LAG(avg_memory_mb, 5) OVER w AS prev_5_mb,
        ROW_NUMBER() OVER w AS build_seq
    FROM memory_by_build
    WINDOW w AS (PARTITION BY scene_name, gpu_tier ORDER BY build_id)
)
SELECT
    version,
    scene_name,
    gpu_tier,
    avg_memory_mb,
    peak_memory_mb,
    avg_memory_mb - COALESCE(prev_1_mb, avg_memory_mb) AS delta_1_build,
    avg_memory_mb - COALESCE(prev_5_mb, avg_memory_mb) AS delta_5_builds,
    CASE
        WHEN avg_memory_mb > COALESCE(prev_1_mb, avg_memory_mb)
         AND COALESCE(prev_1_mb, 0) > COALESCE(prev_3_mb, 0)
         AND COALESCE(prev_3_mb, 0) > COALESCE(prev_5_mb, 0)
        THEN 'POSSIBLE LEAK'
        WHEN avg_memory_mb - COALESCE(prev_5_mb, avg_memory_mb)
             > (SELECT significant_growth_mb FROM params)
        THEN 'SIGNIFICANT GROWTH'
        ELSE 'STABLE'
    END AS assessment
FROM with_trend
WHERE build_seq > (SELECT min_builds_for_history FROM params)
ORDER BY (avg_memory_mb - COALESCE(prev_5_mb, avg_memory_mb)) DESC
LIMIT (SELECT max_results FROM params);
