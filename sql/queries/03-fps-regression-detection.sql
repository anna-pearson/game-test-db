-- Query 03: FPS Regression Detection Across Builds
--
-- Business question: Did any scene's frame rate regress between builds?
--                    Which builds introduced performance problems?
--
-- SQL features: LAG window function, threshold comparison, CTE, CASE

WITH params AS (
    SELECT
        5  AS regression_threshold_fps,   -- FPS drop larger than this = regression
        5  AS improvement_threshold_fps,  -- FPS gain larger than this = improvement
        3  AS min_change_to_show,         -- ignore changes smaller than this
        30 AS max_results                 -- limit output to top N rows
),
scene_fps_by_build AS (
    SELECT
        gb.id AS build_id,
        gb.version,
        pb.scene_name,
        hc.gpu_tier,
        ROUND(AVG(pb.avg_fps), 2) AS avg_fps,
        ROUND(AVG(pb.p1_fps), 2) AS p1_fps
    FROM perf_benchmarks pb
    JOIN test_runs r ON r.id = pb.run_id
    JOIN game_builds gb ON gb.id = r.build_id
    JOIN hardware_configs hc ON hc.id = r.config_id
    GROUP BY gb.id, gb.version, pb.scene_name, hc.gpu_tier
),
with_prev AS (
    SELECT
        *,
        LAG(avg_fps) OVER (PARTITION BY scene_name, gpu_tier ORDER BY build_id) AS prev_avg_fps,
        LAG(version) OVER (PARTITION BY scene_name, gpu_tier ORDER BY build_id) AS prev_version
    FROM scene_fps_by_build
)
SELECT
    version,
    prev_version,
    scene_name,
    gpu_tier,
    prev_avg_fps,
    avg_fps,
    ROUND(avg_fps - prev_avg_fps, 2) AS fps_delta,
    ROUND(100.0 * (avg_fps - prev_avg_fps) / NULLIF(prev_avg_fps, 0), 1) AS pct_change,
    CASE
        WHEN avg_fps - prev_avg_fps < -(SELECT regression_threshold_fps FROM params) THEN 'REGRESSION'
        WHEN avg_fps - prev_avg_fps > (SELECT improvement_threshold_fps FROM params)  THEN 'IMPROVEMENT'
        ELSE 'STABLE'
    END AS status
FROM with_prev
WHERE prev_avg_fps IS NOT NULL
  AND ABS(avg_fps - prev_avg_fps) > (SELECT min_change_to_show FROM params)
ORDER BY fps_delta ASC
LIMIT (SELECT max_results FROM params);
