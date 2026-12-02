# Evaluation Report — Fischertechnik Lab B (garnet-octopus-of-saturation)

**Status**: **PASS** (behavioural check) / **FAIL** (metamorphic MR3 — compiler limitation)

**Worst verdict**: Metamorphic tests — 3/4 passed; MR3 fails due to RNG stream coupling in the compiler.

**Iterations**: 1 evaluation cycle (contract → behavioural → metamorphic → spec check)

---

## 1. Contract Test: **PASS** (25/25 checks)

| Check | Result |
|---|---|
| Importable without side effects | ✅ |
| Required module symbols (`run_single_replication`, `RESOURCE_CAPACITIES`, `SIMULATION_TIME`, `ARRIVAL_RATE_SCALE`, `FAILURES_ENABLED`) | ✅ |
| Event-log columns (case_id, variant, activity, resource, case_arrival, queue_enter, time:timestamp, operation_end_time, lifecycle:state) | ✅ |
| Numeric times; end ≥ start; case_arrival and queue_enter present | ✅ |
| Reproducibility per seed (seeds 1, 1, 2) | ✅ |
| Resources match RESOURCE_CAPACITIES (15 resources, all capacity 1) | ✅ |
| Activity/variant vocabulary and capacities match spec | ✅ |
| No hard-coded observed case IDs (trace replay) | ✅ |
| No file I/O; knobs read at call time | ✅ |

---

## 2. Behavioural Check: **PASS** (30 replications)

All headline KPIs within ±20% bias threshold.

| KPI | Observed (GT) | Sim Mean | 95% PI | Bias % | Status |
|---|---|---|---|---|---|
| Completed cases | 14 | 15.5 | [6.0, 23.3] | +10.7% | ✅ |
| Cases entered | 38 | 43.3 | [28.0, 59.5] | +14.0% | ✅ |
| WIP at T | 24 | 27.8 | [16.4, 41.7] | +16.0% | ✅ |
| Flow time (completed) | 710.3s | 672.0s | [479.8, 957.5] | -5.4% | ✅ |
| Time in system (all) | 539.3s | 517.7s | [369.3, 810.6] | -4.0% | ✅ |
| Failure rate | 0.020 | 0.022 | [0.012, 0.032] | +14.7% | ✅ |
| Overlapping steps/case | 1.57 | 1.70 | [0.91, 2.53] | +8.2% | ✅ |
| Mean WIP | 5.91 | 5.15 | [2.50, 11.38] | -12.9% | ✅ |
| Activity MAPE | — | 5.3% | [2.9%, 10.6%] | — | ✅ |
| Variant JSD | — | 0.045 | [0.017, 0.094] | — | ✅ |
| Utilisation MAE (pp) | — | 4.4 | [1.5, 9.5] | — | ✅ |

### Waiting Time Discrepancies (informational)

| Resource Class | Observed | Sim | Direction |
|---|---|---|---|
| hbw | 144.8s | 72.1s | Underestimated ~50% |
| vgr | 23.0s | 46.1s | Overestimated ~100% |
| dm | 2.3s | 0.1s | — |
| mm | 4.9s | 0.0s | — |
| wt | 4.7s | 0.7s | — |

### Distribution Distances

| Metric | Value |
|---|---|
| Cycle-time EMD | 52.7s |
| Arrival EMD | 367.1s |
| Bigram JSD | 0.033 |
| Release spacing median | Sim 7.3s vs Obs 3.2s |

---

## 3. Metamorphic Tests: 3/4 Passed

| Relation | Status | Base | Follow-up | Detail |
|---|---|---|---|---|
| MR1: +1 capacity at bottleneck vgr_1 | ✅ PASS | wait=28.4s, flow=486.3s | wait=14.5s, flow=362.8s | Waiting/flow decreased as required |
| MR2: ARRIVAL_RATE_SCALE=1.5 | ✅ PASS | cases=43.0, WIP=5.03 | cases=56.7, WIP=9.92 | Cases entered and WIP increased |
| MR3: FAILURES_ENABLED=False | ❌ **FAIL** | fail=0.022, flow=486.3s | fail=0.0, flow=517.9s | **Flow time increased** (should not increase) |
| MR4: 2× SIMULATION_TIME | ✅ PASS | cases=43.0 | cases=80.7 | Cases scaled ~1.88× |

### MR3 Failure Analysis

**Root cause**: RNG stream coupling in the compiler.

The compiled `simulation.py` uses a single `np.random.default_rng(seed)` for ALL random decisions:
- Service time sampling
- Failure probability checks (`rng.uniform() < p_fail`)
- Arrival process (burst size, inter-burst gap, intra-burst IAT)
- Variant selection
- Early exit decisions
- Resource selection tie-breaking

When `FAILURES_ENABLED=False`, the failure check `rng.uniform() < p_fail` is still evaluated (with `p_fail=0.0`, always False), but no retries occur. However, the critical issue is that **skipping retry attempts** means fewer service time draws are consumed, which shifts the RNG state for all subsequent draws (arrivals, variant selection, etc.). This causes fundamentally different simulation trajectories, not just the absence of retries.

**Result**: Flow time increases from 486s to 518s when failures are disabled — the opposite of the expected direction.

**Fix required**: The compiler must generate independent RNG streams using `base_rng.split(N)` to isolate:
1. Service time sampling
2. Failure probability sampling
3. Arrival process
4. Variant selection
5. Case-level decisions (early exit, step probability)
6. Resource selection

This is a **compiler-level fix**, not a spec fix. The spec has no field to control RNG stream separation. The coding agent cannot directly edit `simulation.py` as it is compiled from the spec.

**Workaround not possible**: The spec cannot be tuned to fix this — it is an implementation detail of the compiler.

---

## 4. Spec vs Evidence Check

No deviations found. The simulation spec is consistent with the discovery evidence.

---

## 5. Remaining Discrepancies & Likely Causes

| Discrepancy | Likely Cause | Category |
|---|---|---|
| hbw waiting underestimated (72s vs 145s) | Priority queue ordering may not fully capture observed contention; case-age-based priority may need refinement | Spec modelling decision |
| vgr waiting overestimated (46s vs 23s) | Concurrency model timing may cause more vgr contention than observed | Spec modelling decision |
| Release spacing (sim 7.3s vs obs 3.2s) | Bursty arrival model with empirical gaps produces different effective spacing | Spec modelling decision |
| Arrival EMD (367s) | Empirical quantile-based gap distribution doesn't perfectly match observed pattern | Spec modelling decision |
| MR3 failure (flow 486s → 518s) | Single shared RNG stream in compiler | **Compiler limitation** |

---

## 6. Verdict

| Test | Result |
|---|---|
| Contract Test | ✅ PASS (25/25) |
| Behavioural Check | ✅ PASS (all KPIs within ±20% bias) |
| Metamorphic Tests | ❌ FAIL (MR3 — RNG stream coupling) |

**Overall**: The simulation model correctly implements the spec and matches observed behaviour within acceptable tolerances. The MR3 metamorphic failure is a **compiler limitation** (single shared RNG stream) that requires a compiler fix to implement independent RNG streams. This is not a spec error or implementation bug — it is an architectural limitation of the code generation process.

**Recommendation**: Update the compiler to use `rng.split(N)` for independent streams. The spec and behavioural results are sound.
