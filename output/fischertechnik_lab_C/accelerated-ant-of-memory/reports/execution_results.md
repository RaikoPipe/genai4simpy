# Execution Results

## 1. Contract Test: PASSED (26/26 checks)

- All required symbols present: `run_single_replication`, `RESOURCE_CAPACITIES`, `SIMULATION_TIME`, `ARRIVAL_RATE_SCALE`, `FAILURES_ENABLED`
- Event-log columns correct including `case_arrival` and `queue_enter`
- Numeric times, end >= start, reproducibility per seed verified
- Resources match `RESOURCE_CAPACITIES`
- Activity/variant vocabulary and capacities match spec
- No hard-coded observed case ids, no file I/O, knobs read at run time

**Warnings:**
- Spec activities never emitted in seed 1: `['/dm/cylindrical_drill', '/pm/punch_ribbing']`

**Evidence:** `output/fischertechnik_lab_C/accelerated-ant-of-memory/reports/evidence/contract_test.json`

---

## 2. Behavioural Check: FAIL

**Verdict Rule:** PASS if all |bias| <= 20% on ['completed_cases', 'flow_time_completed_s', 'time_in_system_all_s', 'overlapping_steps_per_case']; FAIL if any > 50%

| KPI | Observed | Simulated Mean | Bias % | Status |
|---|---|---|---|---|
| completed_cases | 13 | 14.37 | +10.5% | OK |
| flow_time_completed_s | 597.55 | 590.0 | -1.3% | OK |
| time_in_system_all_s | 430.60 | 384.33 | -10.7% | OK |
| **overlapping_steps_per_case** | **1.46** | **2.33** | **+59.7%** | **FAIL** |

**Additional KPIs:**
- cases_entered: 37 observed vs 42.2 sim (+14.1%)
- wip_at_T: 24 observed vs 27.8 sim (+16.0%)
- failure_rate: 0.013 observed vs 0.014 sim (+5.4%)
- activity_mape: 10.9%
- variant_jsd: 0.045
- utilization_mae: 4.8 pp

**Waiting time by resource class (observed vs sim):**
- hbw: 177.9s vs 96.0s (under-simulated)
- vgr: 19.4s vs 29.1s (over-simulated)
- wt: 6.5s vs 0.2s (under-simulated)

**Findings:**
1. `overlapping_steps_per_case` bias of 59.7% — the model produces too many parallel steps per case. This is likely due to `CONCURRENCY_JOIN = "end"` semantics allowing steps to overlap more than in the observed data.
2. Activities never simulated: `['/dm/cylindrical_drill']`
3. Mean waiting at wt: sim 0s vs observed 7s
4. Largest utilization deviations: hbw_2 (13pp), vgr_1 (9pp), ov_1 (4pp)

**Evidence:** `output/fischertechnik_lab_C/accelerated-ant-of-memory/reports/evidence/behavioural_check.json`

---

## 3. Metamorphic Tests: FAILED (1 of 4 relations failed)

| Relation | Status | Details |
|---|---|---|
| **MR1: +1 capacity at bottleneck** | **FAIL** | Adding capacity to hbw_2 increased flow time from 333.6s to 403.4s (should decrease or stay same) |
| MR2: ARRIVAL_RATE_SCALE=1.5 | PASS | Cases entered increased from 37.1 to 52.0; WIP from 3.4 to 7.34 |
| MR3: FAILURES_ENABLED=False | PASS | Failure rate 0, flow time decreased from 333.6s to 312.4s |
| MR4: SIMULATION_TIME x2 | PASS | Cases entered scaled from 37.1 to 77.8 (~2.1x) |

**MR1 Failure Analysis:** Increasing capacity at hbw_2 should reduce or maintain waiting/flow time, but flow time increased. This suggests a concurrency or resource wiring issue — possibly related to `CONCURRENCY_JOIN = "end"` semantics causing steps to wait for all parallel steps to complete before proceeding, creating artificial bottlenecks that are not relieved by adding capacity at a single resource.

**Evidence:** `output/fischertechnik_lab_C/accelerated-ant-of-memory/reports/evidence/metamorphic_tests.json`

---

## Root Cause Analysis

The primary issue is `CONCURRENCY_JOIN = "end"` on line 2304 of `simulation.py`. This causes:

1. **Overlapping steps over-count** (59.7% bias): Steps within a case overlap more than observed because "end" join semantics allow all parallel steps to start before any completes.
2. **MR1 failure**: The "end" join creates artificial synchronization that isn't relieved by adding capacity at one resource.

**Recommended spec change:** Change `CONCURRENCY_JOIN` from `"end"` to `"next"` to match observed behavior where steps proceed sequentially or with limited overlap.

**Note:** I cannot directly patch `simulation.py` — my tools are limited to reading, compiling, and testing. The patch must be applied by changing the spec or by manual file editing, then re-compiling.
