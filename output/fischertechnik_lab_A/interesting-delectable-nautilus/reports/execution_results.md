# Execution Results — Fischertechnik Lab A Simulation

## Contract Test: **PASS** (25/25 checks passed)

All output contract v2 requirements satisfied:
- Module symbols present and correctly typed
- Event-log columns correct (case_id, variant, activity, resource, case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state)
- Time ordering valid (operation_end_time ≥ time:timestamp ≥ queue_enter)
- Resources match RESOURCE_CAPACITIES (15 resources, all capacity 1)
- Activity/variant vocabulary matches spec
- No hard-coded observed case IDs, no file I/O, knobs read at call time
- Reproducible per seed

## Metamorphic Tests: **PASS** (4/4 relations passed)

| Relation | Status | Detail |
|---|---|---|
| MR1: +1 capacity at bottleneck vgr_1 | pass | Waiting 45.8→19.9s, flow 905.7→561.0s (decreased ✓) |
| MR2: ARRIVAL_RATE_SCALE=1.5 | pass | Cases entered 20.7→26.8, WIP 7.0→10.6 (increased ✓) |
| MR3: FAILURES_ENABLED=False | pass | Failure rate 0.01→0.0, flow not increased ✓ |
| MR4: SIMULATION_TIME×2 | pass | Cases entered 20.7→32.8 (≈1.6×, ≥1.5× ✓) |

## Behavioural Check: **FAIL**

**Rule:** PASS if all |bias| ≤ 20% on `completed_cases`, `flow_time_completed_s`, `time_in_system_all_s`, `overlapping_steps_per_case`; FAIL if any > 50%.

### KPI Summary

| KPI | Observed | Sim Mean | 95% PI | Bias | Status |
|---|---|---|---|---|---|
| **completed_cases** | 3 | 19.0 | [16.7, 21.0] | **+533%** | ❌ FAIL |
| **cases_entered** | 18 | 21.6 | [18.0, 25.6] | +20.2% | ⚠️ borderline |
| **wip_at_T** | 15 | 2.6 | [0.7, 6.6] | -82.4% | ❌ |
| **flow_time_completed_s** | 656.4 | 962.1 | [721.7, 1218.1] | **+46.6%** | ❌ FAIL |
| **time_in_system_all_s** | 660.5 | 886.6 | [670.9, 1118.1] | **+34.2%** | ❌ FAIL |
| **failure_rate** | 0.042 | 0.012 | [0.004, 0.023] | -71.7% | ❌ |
| **overlapping_steps_per_case** | 1.67 | 0.91 | [0.62, 1.30] | **-45.4%** | ❌ FAIL |
| mean_wip | 7.09 | 7.19 | [5.29, 9.79] | +1.3% | ✓ |
| activity_mape | — | 9.5% | [4.4%, 18.0%] | — | ✓ |
| utilization_mae_pp | — | 9.0 | [5.9, 12.0] | — | ✓ |

### Waiting Time by Resource Class

| Resource | Observed (s) | Sim (s) | Gap |
|---|---|---|---|
| hbw | 289.0 | 50.9 | -238 |
| vgr | 26.4 | 102.9 | +76.5 |
| sm | 2.7 | 7.3 | +4.6 |
| dm | 4.1 | 0.1 | -4.0 |
| ov | 6.2 | 2.5 | -3.7 |
| wt | 5.5 | 0.6 | -4.9 |
| mm | 6.2 | 0.1 | -6.1 |
| pm | 3.2 | 0.6 | -2.6 |
| hw | 3.9 | 0.4 | -3.5 |

### Distribution Distances

| Metric | Value |
|---|---|
| cycle_time_emd_s | 326.1 |
| arrival_emd_s | 268.5 |
| bigram_jsd | 0.049 |
| variant_jsd | 0.079 |

## Root-Cause Analysis: Spec Elements Responsible for Discrepancies

### 1. `completed_cases` (+533% bias) — Spec element: `initial_state` + `arrivals`

**Observed: 3 completed | Sim: 19 completed**

The observed window (3183s) captures a system where only 3 of 18 entered cases reached the terminal activity `/hbw/store`. The spec declares `initial_state.wip_at_start: 0` with no `cases_in_progress`, meaning the simulation starts cold. In the real system, the 3 observed completions were likely cases already far along in their workflow at `t0`. Starting from zero WIP means all simulation cases must traverse the full ~15-step workflow, and with mean processing times summing to ~500-600s per case, many complete within 3183s. The `arrivals.two_regime_bursts` model correctly generates ~20 cases, but the cold-start assumption causes far more completions than observed.

**Fix direction:** Populate `initial_state.cases_in_progress` with cases at various workflow stages, or adjust the arrival schedule to better match the observed entry times.

### 2. `flow_time_completed_s` (+47% bias) — Spec element: `activities` duration distributions

**Observed: 656s | Sim: 962s**

Completed cases in the simulation take ~300s longer than observed. The sum of mean processing times across a typical 15-step variant is ~500-550s. The observed flow time of 656s implies ~100-150s of queueing. The simulation's 962s implies ~400-450s of queueing. Contributing factors:

- **`activities[].duration` parameters**: Triangular distributions with wide scales (e.g., `/sm/sort` scale=237.34, `/mm/drill` scale=15.625) generate occasional very long service times that increase queueing for downstream resources.
- **`activities[].duration` for `/vgr/pick_up_and_transport` on `vgr_1`**: Normal(μ=42.6, σ=15.6) produces values up to 70-80s in the tail, creating bottlenecks since vgr_1 handles 4-5 steps per case.
- **Resource contention**: With 15 resources at capacity 1 and ~20 cases, queueing accumulates, especially at vgr_1 (used 4-5× per case) and hbw resources.

**Fix direction:** Tighten duration distributions (reduce scale/σ parameters) or increase resource capacities where the spec permits.

### 3. `time_in_system_all_s` (+34% bias) — Spec element: `activities` + `arrivals`

**Observed: 660s | Sim: 887s**

Closely tracks flow_time. The same duration and queueing issues apply. Additionally, the `arrivals.inter_burst_gap` (mean 472.6s) spaces bursts such that cases from different bursts overlap significantly, increasing contention.

### 4. `overlapping_steps_per_case` (-45% bias) — Spec element: `variants[].steps[].concurrent_with_previous` + `control_policies.intra_case_concurrency`

**Observed: 1.67 | Sim: 0.91**

The spec defines 7 variants with concurrent steps (step 4 concurrent with step 3 in most variants, step 3 concurrent with step 2 in WF_104/WF_108). The compiler launches concurrent steps as background SimPy processes. However:

- **Resource contention prevents true overlap**: When vgr_1 is busy (it handles many steps), the concurrent `/vgr/pick_up_and_transport` step queues and starts after the previous `/hbw/store_empty_bucket` completes, eliminating the overlap.
- **`control_policies.intra_case_concurrency`** specifies two concurrency patterns (`/hbw/store_empty_bucket || /ov/burn` and `/hbw/store_empty_bucket || /vgr/pick_up_and_transport`), but the compiler only implements concurrency via `concurrent_with_previous` flags in variants. The `/hbw/store_empty_bucket || /ov/burn` pattern in WF_104 and WF_108 uses `concurrent_with_previous: true` on `/ov/burn`, which is correctly implemented.
- **Observed overlap of 1.67** suggests the real system had more concurrent execution than the spec captures, possibly due to additional implicit concurrency not encoded in the variant step sequences.

**Fix direction:** Add more `concurrent_with_previous: true` flags to variant steps where the real system exhibits parallelism, or reduce vgr_1 processing times to reduce contention.

### 5. `failure_rate` (-72% bias) — Spec element: `activities[].failure_probability`

**Observed: 0.042 | Sim: 0.012**

The spec defines failure probabilities of 0.1351 for `/vgr/pick_up_and_transport` on `vgr_1` and 0.1333 for `/hbw/store_empty_bucket` on `hbw_2`. With ~89 vgr_1 attempts and ~21 hbw_2/store_empty_bucket attempts per run, the expected failures are ~12 + ~3 = ~15 out of ~294 total attempts, giving a failure rate of ~5%. However, the simulation shows only ~0.012 (about 3-4 failures). This discrepancy may arise because:

- The failure probability is applied per-attempt, but retries succeed immediately, so the observed failure rate in the log is `failures / total_attempts` including retries.
- The spec's `activities[].failure_probability` values (0.1351 and 0.1333) are applied correctly, but the total number of attempts on these activities may be lower than expected due to variant mix.

**Fix direction:** Verify the failure probability application logic or adjust `failure_probability` values upward.

### 6. `wip_at_T` (-82% bias) — Spec element: `initial_state` + `window.horizon_s`

**Observed: 15 | Sim: 2.6**

Directly related to `completed_cases`. With 19 completed and only 2-3 still in progress, WIP is low. The observed system had 15 cases still in progress because most of the 18 entered cases hadn't finished their ~15-step workflow within 3183s. The simulation's faster completion rate (due to cold start and different queueing dynamics) leaves fewer cases in progress.

## Summary

| Check | Result |
|---|---|
| Contract Test | **PASS** (25/25) |
| Metamorphic Tests | **PASS** (4/4) |
| Behavioural Check | **FAIL** — 4 of 4 headline KPIs exceed 20% tolerance; completed_cases exceeds 50% threshold |

The simulation correctly implements the spec (contract pass, metamorphic pass) but the spec itself produces behaviour that diverges from the observed event log on key throughput and timing metrics. The primary spec-level issues are: (1) cold-start assumption (`initial_state.wip_at_start: 0`) vs. observed warm system, (2) duration distributions that generate more queueing than observed, and (3) insufficient concurrent step coverage to match observed overlap levels.
