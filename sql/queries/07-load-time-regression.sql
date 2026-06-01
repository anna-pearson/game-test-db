-- Query 07: Load Time Regression by Scene
--
-- Business question: Are load times getting worse? Which scenes have regressed
--                    the most between the last two weekly builds?
--
-- SQL features: PERCENTILE_CONT, LAG, build-over-build comparison

WITH scene_load_by_build AS (
    SELECT
        gb.id AS build_id,
        gb.version,
        pb.scene_name,
        ROUND(AVG(pb.load_time_sec)::numeric, 2) AS avg_load_sec,
        ROUND(PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY pb.load_time_sec)::numeric, 2)
            AS p95_load_sec,
        COUNT(*) AS sample_count
    FROM perf_benchmarks pb
    JOIN test_runs r ON r.id = pb.run_id
    JOIN game_builds gb ON gb.id = r.build_id
    WHERE gb.build_type IN ('weekly', 'release_candidate')
    GROUP BY gb.id, gb.version, pb.scene_name
),
with_prev AS (
    SELECT
        *,
        LAG(avg_load_sec) OVER (PARTITION BY scene_name ORDER BY build_id) AS prev_load_sec,
        LAG(version) OVER (PARTITION BY scene_name ORDER BY build_id) AS prev_version
    FROM scene_load_by_build
)
SELECT
    version,
    prev_version,
    scene_name,
    prev_load_sec,
    avg_load_sec,
    ROUND(avg_load_sec - prev_load_sec, 2) AS delta_sec,
    ROUND(100.0 * (avg_load_sec - prev_load_sec) / NULLIF(prev_load_sec, 0), 1)
        AS pct_change,
    p95_load_sec
FROM with_prev
WHERE prev_load_sec IS NOT NULL
ORDER BY delta_sec DESC;
