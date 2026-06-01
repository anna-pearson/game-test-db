# Game Test Automation Database

A PostgreSQL database modeling automated test execution for a AAA action game across 6 platforms, 23 hardware configurations, and 120 game builds. Includes 112,000+ test results, performance benchmarks (FPS, memory, load times), crash reports, and 15 analytical SQL queries that answer questions a game QA engineer would ask during development.

## Entity-Relationship Diagram

```mermaid
erDiagram
    platforms {
        int id PK
        varchar name UK
        varchar vendor
        int target_fps
    }

    hardware_configs {
        int id PK
        int platform_id FK
        varchar config_name UK
        varchar gpu
        varchar cpu
        int ram_gb
        varchar os
        varchar gpu_tier
    }

    game_builds {
        int id PK
        varchar version UK
        varchar branch
        varchar build_type
        int changelist_size
        timestamp built_at
    }

    test_suites {
        int id PK
        varchar name UK
        varchar suite_type
    }

    test_cases {
        int id PK
        int suite_id FK
        varchar title
        varchar area
        varchar priority
        boolean is_active
        timestamp created_at
    }

    test_runs {
        int id PK
        int build_id FK
        int config_id FK
        varchar run_type
        timestamp started_at
        timestamp finished_at
        varchar overall_status
        int total_tests
    }

    test_results {
        int id PK
        int run_id FK
        int test_case_id FK
        varchar status
        int duration_ms
        int retry_count
        text error_message
        varchar skip_reason
        timestamp executed_at
    }

    perf_benchmarks {
        int id PK
        int run_id FK
        varchar scene_name
        numeric avg_fps
        numeric p1_fps
        numeric p5_fps
        numeric frame_time_ms
        numeric gpu_usage_pct
        numeric cpu_usage_pct
        int memory_mb
        numeric load_time_sec
        timestamp measured_at
    }

    crash_reports {
        int id PK
        int build_id FK
        int config_id FK
        varchar crash_type
        varchar module
        text stack_summary
        numeric repro_rate
        timestamp occurred_at
    }

    known_issues {
        int id PK
        varchar issue_key UK
        varchar title
        varchar severity
        varchar priority
        varchar status
        varchar area
        varchar platform
        int first_seen_build FK
        timestamp created_at
        timestamp resolved_at
    }

    known_issue_links {
        int id PK
        int issue_id FK
        int crash_id FK
        int test_result_id FK
    }

    platforms ||--o{ hardware_configs : "has"
    hardware_configs ||--o{ test_runs : "tested on"
    game_builds ||--o{ test_runs : "tested in"
    test_suites ||--o{ test_cases : contains
    test_cases ||--o{ test_results : produces
    test_runs ||--o{ test_results : includes
    test_runs ||--o{ perf_benchmarks : measures
    game_builds ||--o{ crash_reports : "reported for"
    hardware_configs ||--o{ crash_reports : "occurred on"
    game_builds ||--o{ known_issues : "first seen in"
    known_issues ||--o{ known_issue_links : linked
    crash_reports ||--o{ known_issue_links : linked
    test_results ||--o{ known_issue_links : linked
```

## Quick Start

```bash
# Start PostgreSQL
docker compose up -d

# Connect
psql -h localhost -p 5433 -U qa_engineer -d game_tests
# Password: gametest123

# Run a query
psql -h localhost -p 5433 -U qa_engineer -d game_tests -f sql/queries/01-build-pass-rate-trend.sql
```

## Schema Overview

| Table | Rows | Description |
|-------|------|-------------|
| `platforms` | 6 | Target platforms (PS5, Xbox Series X, PC, Switch, iOS, Android) |
| `hardware_configs` | 23 | GPU/CPU/RAM combos for PC; fixed configs for consoles and mobile |
| `game_builds` | 120 | Daily CI, nightly, and weekly builds over 6 months |
| `test_suites` | 8 | Smoke, functional, regression, performance, compliance, integration, soak, compatibility |
| `test_cases` | 153 | Individual tests across 8 game areas (Combat, Rendering, Physics, etc.) |
| `test_runs` | 1,013 | One run = one build tested on one hardware config |
| `test_results` | 112,843 | Per-test outcomes: passed, failed, skipped, crashed, flaky |
| `perf_benchmarks` | 5,466 | FPS, frame time, GPU/CPU usage, memory, load times per scene |
| `crash_reports` | 300 | GPU hangs, OOM, null refs, shader compile failures, etc. |
| `known_issues` | 50 | Tracked bugs with severity, platform, affected builds |
| `known_issue_links` | 132 | Many-to-many linking crashes and test failures to known issues |

## Analytical Queries

Each query lives in `sql/queries/` with a header comment explaining the business question and SQL features used. All threshold values are defined in named `params` CTEs — no magic numbers.

| # | File | Business Question | SQL Features |
|---|------|-------------------|-------------|
| 01 | `01-build-pass-rate-trend.sql` | Is our pass rate improving or declining across builds? | CTE, DATE_TRUNC, window function (rolling avg) |
| 02 | `02-platform-failure-rates.sql` | Which platforms have the most test failures? | Conditional aggregation, FILTER, CASE |
| 03 | `03-fps-regression-detection.sql` | Did any scene's frame rate regress between builds? | LAG window function, threshold comparison |
| 04 | `04-hardware-failure-rates.sql` | Which hardware configs cause the most failures? | JOIN across 3 tables, GROUP BY, HAVING |
| 05 | `05-test-area-breakdown.sql` | Which game systems (combat, audio, etc.) break most? | CTE, RANK, conditional aggregation |
| 06 | `06-crash-rate-trend.sql` | Are crashes increasing or decreasing over time? | DATE_TRUNC, FILTER, window function |
| 07 | `07-load-time-regression.sql` | Are load times getting worse in recent builds? | PERCENTILE_CONT, LAG, build comparison |
| 08 | `08-memory-leak-detection.sql` | Is memory usage growing across builds for any scene? | Window function (LAG), trend detection |
| 09 | `09-gpu-rendering-failures.sql` | Which GPUs have the most rendering-related failures? | ARRAY_AGG, GROUP BY, multi-table JOIN |
| 10 | `10-known-issue-resolution-time.sql` | How long does it take to fix bugs by severity? | AVG + EXTRACT, CASE ordering |
| 11 | `11-suite-execution-time-trend.sql` | Are our test runs getting slower over time? | CTE, DATE_TRUNC, SUM, rolling average |
| 12 | `12-flaky-test-detection.sql` | Which tests are unreliable and need quarantine? | Conditional aggregation, HAVING, CASE |
| 13 | `13-certification-blockers.sql` | What compliance failures block platform certification? | CTE, FILTER, platform-specific aggregation |
| 14 | `14-build-quality-score.sql` | What is each build's overall quality grade? | CTE, weighted scoring, NTILE |
| 15 | `15-nightly-vs-weekly-comparison.sql` | Do nightly and weekly runs find different issues? | CTE, CASE, comparative aggregation |

## Seed Data

Generated by `scripts/generate_seed.py` with realistic game industry patterns:

- **Game concept:** Third-person action game (think God of War / Horizon scale)
- **6 platforms** with different FPS targets (PS5/Xbox: 60, PC: varies by GPU tier, Switch: 30, mobile: 30)
- **23 hardware configs** spanning ultra-tier PC (RTX 4090) down to mobile (Apple A16)
- **Performance benchmarks** per scene (Main Menu, Hub World, Combat Arena, Boss Fight, Open World, Cutscene) with GPU-tier-appropriate baselines
- **Platform-specific test skipping** (PS5 compliance tests skip on Xbox, etc.)
- **Flaky test candidates** modeled on real instability patterns (frame timing, network sync, streaming)
- **Mid-development regression** simulated around build 60 for performance scenes

### Regenerating Seed Data

```bash
pip install -r scripts/requirements.txt
python scripts/generate_seed.py
# Restart PostgreSQL to reload
docker compose down -v && docker compose up -d
```

## Built With

- PostgreSQL 16
- Python 3
- Docker
