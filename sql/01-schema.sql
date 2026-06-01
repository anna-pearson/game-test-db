-- Game Test Automation Database
-- Schema: 11 tables modeling automated test execution for a AAA action game
-- across multiple platforms, hardware configurations, and game builds.

-- 1. Target platforms
CREATE TABLE platforms (
    id      SERIAL PRIMARY KEY,
    name    VARCHAR(50) NOT NULL UNIQUE,
    vendor  VARCHAR(50) NOT NULL,
    target_fps INT NOT NULL
);

-- 2. Hardware configurations (fixed for consoles, varied for PC)
CREATE TABLE hardware_configs (
    id          SERIAL PRIMARY KEY,
    platform_id INT NOT NULL REFERENCES platforms(id),
    config_name VARCHAR(100) NOT NULL UNIQUE,
    gpu         VARCHAR(100),
    cpu         VARCHAR(100),
    ram_gb      INT NOT NULL,
    os          VARCHAR(100),
    gpu_tier    VARCHAR(20) NOT NULL,
    CONSTRAINT chk_gpu_tier CHECK (gpu_tier IN ('low', 'mid', 'high', 'ultra', 'console', 'mobile'))
);

-- 3. Game builds
CREATE TABLE game_builds (
    id              SERIAL PRIMARY KEY,
    version         VARCHAR(30) NOT NULL UNIQUE,
    branch          VARCHAR(100) NOT NULL DEFAULT 'main',
    build_type      VARCHAR(20) NOT NULL,
    changelist_size INT NOT NULL,
    built_at        TIMESTAMP NOT NULL,
    CONSTRAINT chk_build_type CHECK (build_type IN ('ci', 'nightly', 'weekly', 'release_candidate'))
);

-- 4. Test suites
CREATE TABLE test_suites (
    id          SERIAL PRIMARY KEY,
    name        VARCHAR(100) NOT NULL UNIQUE,
    suite_type  VARCHAR(30) NOT NULL,
    CONSTRAINT chk_suite_type CHECK (suite_type IN (
        'functional', 'performance', 'compliance', 'smoke', 'regression',
        'integration', 'soak', 'compatibility'
    ))
);

-- 5. Individual test cases
CREATE TABLE test_cases (
    id          SERIAL PRIMARY KEY,
    suite_id    INT NOT NULL REFERENCES test_suites(id),
    title       VARCHAR(500) NOT NULL,
    area        VARCHAR(50) NOT NULL,
    priority    VARCHAR(10) NOT NULL DEFAULT 'P2',
    is_active   BOOLEAN NOT NULL DEFAULT TRUE,
    created_at  TIMESTAMP NOT NULL DEFAULT NOW(),
    CONSTRAINT chk_area CHECK (area IN (
        'Combat', 'UI/UX', 'Audio', 'Rendering', 'Physics',
        'AI/Pathfinding', 'Network', 'Save/Load'
    )),
    CONSTRAINT chk_tc_priority CHECK (priority IN ('P0', 'P1', 'P2', 'P3'))
);

-- 6. Test runs (a run = one build tested on one platform config)
CREATE TABLE test_runs (
    id              SERIAL PRIMARY KEY,
    build_id        INT NOT NULL REFERENCES game_builds(id),
    config_id       INT NOT NULL REFERENCES hardware_configs(id),
    run_type        VARCHAR(20) NOT NULL,
    started_at      TIMESTAMP NOT NULL,
    finished_at     TIMESTAMP NOT NULL,
    overall_status  VARCHAR(20) NOT NULL,
    total_tests     INT NOT NULL,
    CONSTRAINT chk_run_type CHECK (run_type IN ('ci', 'nightly', 'weekly', 'manual')),
    CONSTRAINT chk_run_status CHECK (overall_status IN ('passed', 'failed', 'crashed'))
);

-- 7. Per-test execution results (central fact table)
CREATE TABLE test_results (
    id              SERIAL PRIMARY KEY,
    run_id          INT NOT NULL REFERENCES test_runs(id),
    test_case_id    INT NOT NULL REFERENCES test_cases(id),
    status          VARCHAR(20) NOT NULL,
    duration_ms     INT NOT NULL,
    retry_count     INT NOT NULL DEFAULT 0,
    error_message   TEXT,
    skip_reason     VARCHAR(300),
    executed_at     TIMESTAMP NOT NULL,
    CONSTRAINT chk_result_status CHECK (status IN ('passed', 'failed', 'skipped', 'crashed', 'flaky'))
);

-- 8. Performance benchmarks (per scene, per build, per config)
CREATE TABLE perf_benchmarks (
    id              SERIAL PRIMARY KEY,
    run_id          INT NOT NULL REFERENCES test_runs(id),
    scene_name      VARCHAR(100) NOT NULL,
    avg_fps         NUMERIC(6,2) NOT NULL,
    p1_fps          NUMERIC(6,2) NOT NULL,
    p5_fps          NUMERIC(6,2) NOT NULL,
    frame_time_ms   NUMERIC(6,2) NOT NULL,
    gpu_usage_pct   NUMERIC(5,2),
    cpu_usage_pct   NUMERIC(5,2),
    memory_mb       INT NOT NULL,
    load_time_sec   NUMERIC(6,2) NOT NULL,
    measured_at     TIMESTAMP NOT NULL
);

-- 9. Crash reports
CREATE TABLE crash_reports (
    id              SERIAL PRIMARY KEY,
    build_id        INT NOT NULL REFERENCES game_builds(id),
    config_id       INT NOT NULL REFERENCES hardware_configs(id),
    crash_type      VARCHAR(50) NOT NULL,
    module          VARCHAR(100),
    stack_summary   TEXT NOT NULL,
    repro_rate      NUMERIC(3,2),
    occurred_at     TIMESTAMP NOT NULL,
    CONSTRAINT chk_crash_type CHECK (crash_type IN (
        'gpu_hang', 'out_of_memory', 'null_reference', 'shader_compile',
        'physics_overflow', 'audio_buffer', 'network_timeout', 'assertion_failure'
    ))
);

-- 10. Known issues (tracked bugs)
CREATE TABLE known_issues (
    id          SERIAL PRIMARY KEY,
    issue_key   VARCHAR(20) NOT NULL UNIQUE,
    title       VARCHAR(500) NOT NULL,
    severity    VARCHAR(20) NOT NULL,
    priority    VARCHAR(10) NOT NULL,
    status      VARCHAR(30) NOT NULL,
    area        VARCHAR(50) NOT NULL,
    platform    VARCHAR(50),
    first_seen_build INT REFERENCES game_builds(id),
    created_at  TIMESTAMP NOT NULL,
    resolved_at TIMESTAMP,
    CONSTRAINT chk_ki_severity CHECK (severity IN ('blocker', 'critical', 'major', 'minor', 'trivial')),
    CONSTRAINT chk_ki_priority CHECK (priority IN ('P0', 'P1', 'P2', 'P3')),
    CONSTRAINT chk_ki_status CHECK (status IN (
        'open', 'in_progress', 'fixed', 'verified', 'closed', 'wont_fix', 'cannot_reproduce'
    ))
);

-- 11. Links between known issues and crashes/test failures
CREATE TABLE known_issue_links (
    id              SERIAL PRIMARY KEY,
    issue_id        INT NOT NULL REFERENCES known_issues(id),
    crash_id        INT REFERENCES crash_reports(id),
    test_result_id  INT REFERENCES test_results(id),
    CONSTRAINT chk_link_target CHECK (
        (crash_id IS NOT NULL AND test_result_id IS NULL) OR
        (crash_id IS NULL AND test_result_id IS NOT NULL)
    )
);

-- Indexes
CREATE INDEX idx_test_results_run_id ON test_results(run_id);
CREATE INDEX idx_test_results_test_case_id ON test_results(test_case_id);
CREATE INDEX idx_test_results_status ON test_results(status);
CREATE INDEX idx_test_results_executed_at ON test_results(executed_at);
CREATE INDEX idx_test_runs_build_id ON test_runs(build_id);
CREATE INDEX idx_test_runs_config_id ON test_runs(config_id);
CREATE INDEX idx_perf_benchmarks_run_id ON perf_benchmarks(run_id);
CREATE INDEX idx_perf_benchmarks_scene ON perf_benchmarks(scene_name);
CREATE INDEX idx_crash_reports_build_id ON crash_reports(build_id);
CREATE INDEX idx_crash_reports_config_id ON crash_reports(config_id);
CREATE INDEX idx_known_issues_status ON known_issues(status);
CREATE INDEX idx_known_issue_links_issue ON known_issue_links(issue_id);
CREATE INDEX idx_game_builds_built_at ON game_builds(built_at);
