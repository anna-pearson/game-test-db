-- Query 14: Build Quality Score (Composite Metric)
--
-- Business question: Can we assign a single quality score to each build?
--                    Which builds were the best/worst?
--
-- SQL features: CTE, weighted scoring, NTILE for grading
--
-- Scoring formula:
--   quality_score = (pass_rate * weight) + (100 - crash_rate) * weight + (100 - flaky_rate) * weight
--   Weights sum to 1.0. Higher score = better build.

WITH weights AS (
    -- Adjust these to change how much each factor matters.
    -- Must sum to 1.0.
    SELECT
        0.6  AS pass_rate_weight,    -- passing tests matter most
        0.3  AS crash_rate_weight,   -- crashes are worse than flaky
        0.1  AS flaky_rate_weight    -- flaky tests are least severe
),
thresholds AS (
    SELECT
        20   AS min_executions,      -- builds with fewer runs are excluded (not enough data)
        4    AS num_grade_buckets    -- splits builds into this many tiers (4 = A/B/C/D)
),
build_metrics AS (
    SELECT
        gb.id AS build_id,
        gb.version,
        gb.build_type,
        gb.built_at::date AS build_date,
        ROUND(100.0 * COUNT(*) FILTER (WHERE tr.status = 'passed')
              / NULLIF(COUNT(*) FILTER (WHERE tr.status != 'skipped'), 0), 2)
            AS pass_rate,
        ROUND(100.0 * COUNT(*) FILTER (WHERE tr.status = 'crashed')
              / NULLIF(COUNT(*) FILTER (WHERE tr.status != 'skipped'), 0), 2)
            AS crash_rate,
        ROUND(100.0 * COUNT(*) FILTER (WHERE tr.status = 'flaky')
              / NULLIF(COUNT(*) FILTER (WHERE tr.status != 'skipped'), 0), 2)
            AS flaky_rate,
        COUNT(*) FILTER (WHERE tr.status != 'skipped') AS total_executed
    FROM test_results tr
    JOIN test_runs r ON r.id = tr.run_id
    JOIN game_builds gb ON gb.id = r.build_id
    GROUP BY gb.id, gb.version, gb.build_type, gb.built_at
),
scored AS (
    SELECT
        bm.*,
        ROUND(
            bm.pass_rate * w.pass_rate_weight
            + (100 - COALESCE(bm.crash_rate, 0)) * w.crash_rate_weight
            + (100 - COALESCE(bm.flaky_rate, 0)) * w.flaky_rate_weight,
            2
        ) AS quality_score
    FROM build_metrics bm
    CROSS JOIN weights w
    CROSS JOIN thresholds t
    WHERE bm.total_executed > t.min_executions
)
SELECT
    version,
    build_type,
    build_date,
    pass_rate,
    crash_rate,
    flaky_rate,
    quality_score,
    NTILE((SELECT num_grade_buckets FROM thresholds))
        OVER (ORDER BY quality_score DESC) AS quality_quartile,
    CASE NTILE((SELECT num_grade_buckets FROM thresholds))
             OVER (ORDER BY quality_score DESC)
        WHEN 1 THEN 'A — RELEASE READY'
        WHEN 2 THEN 'B — GOOD'
        WHEN 3 THEN 'C — NEEDS WORK'
        WHEN 4 THEN 'D — UNSTABLE'
    END AS grade
FROM scored
ORDER BY build_id;
