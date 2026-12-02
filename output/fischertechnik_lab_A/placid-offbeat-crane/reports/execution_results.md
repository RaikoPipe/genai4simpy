# Execution Results

## Status: COMPILER BUGS PREVENT CORRECT SIMULATION

Two compiler bugs in the generated `simulation.py` cause significant KPI discrepancies. These bugs are in the compiler template, not in the spec, and cannot be fixed by spec changes.

---

## Bug 1: Activity×Resource Dict Keyed by Name Only (Line 2079)

**Location:** `simulation.py` lines 2079-2080

**Current (buggy) code:**
```python
acts = {a["name"]: a for a in SPEC["activities"]}
dur = {n: make_sampler(a["duration"], rng) for n, a in acts.items()}
```

**Problem:** The spec has multiple activities with the same name but different resources:
- `/vgr/pick_up_and_transport` on `vgr_1`: norm distribution, `failure_probability=0.1351`
- `/vgr/pick_up_and_transport` on `vgr_2`: empirical_quantiles, `failure_probability=0.0`
- `/ov/burn` on `ov_1` vs `ov_2` (different distributions)
- `/mm/mill` on `mm_1` vs `mm_2` (different distributions)
- `/mm/deburr` on `mm_1` vs `mm_2` (different distributions)
- `/mm/drill` on `mm_1` vs `mm_2` (different distributions)
- `/sm/sort` on `sm_1` vs `sm_2` (different distributions)
- `/sm/transport` on `sm_1` vs `sm_2` (different distributions)
- `/wt/pick_up_and_transport` on `wt_1` vs `wt_2` (different distributions)

The dict keyed by name keeps only the **last** entry, losing:
- `vgr_1`'s 13.5% failure rate (replaced by `vgr_2`'s 0%)
- `vgr_1`'s norm duration distribution (replaced by `vgr_2`'s empirical_quantiles)
- All other resource-specific distributions for duplicate-named activities

**Required fix:** Key by `(activity_name, resource)` tuple:
```python
acts = {}
for a in SPEC["activities"]:
    for r in a.get("eligible_resources", []):
        acts[(a["name"], r)] = a

dur = {}
for a in SPEC["activities"]:
    for r in a.get("eligible_resources", []):
        dur[(a["name"], r)] = make_sampler(a["duration"], rng)
```

And in `do_step`, look up using `(act_name, r)` after `pick_resource` determines `r`.

**Impact:** 
- `failure_rate`: sim 0.0155 vs observed 0.0417 (**bias -63%**, outside 95% PI)
- `activity_mape`: 21% (worst: `/sm/sort` 154%, `/mm/mill` 116%) — wrong distributions used
- `/vgr/pick_up_and_transport` duration is wrong for vgr_1 cases

---

## Bug 2: CONCURRENCY_JOIN = "end" (Line 2041)

**Location:** `simulation.py` line 2041

**Current (buggy):**
```python
CONCURRENCY_JOIN = "end"
```

**Required:**
```python
CONCURRENCY_JOIN = "next"
```

**Problem:** With `"end"`, background (concurrent) steps are only joined at the very end of the case. With `"next"`, they are joined before the next sequential step that is not `concurrent_with_previous`. The spec's concurrency model requires `"next"` semantics so that background steps complete before the next non-concurrent step begins.

**Impact:**
- `overlapping_steps_per_case`: sim 1.013 vs observed 1.667 (**bias -39%**)
- `mean_wip`: sim 4.43 vs observed 7.09 (**bias -38%**, outside 95% PI)
- `time_in_system_all_s`: sim 495.5 vs observed 660.5 (**bias -25%**)
- Cases appear to have fewer concurrent steps than observed because background steps don't overlap correctly with subsequent steps

---

## Contract Test

**Result: PASSED** (25/25 checks)

The contract test passes because it checks structural properties (columns, types, reproducibility) but not semantic correctness of activity-resource mapping or concurrency semantics.

---

## Behavioural Check (30 replications)

**Verdict: PARTIAL** — 3 of 4 headline KPIs outside 20% tolerance

| KPI | Observed | Sim Mean | Bias % | In 95% PI? |
|-----|----------|----------|--------|------------|
| completed_cases | 3 | 3.3 | +10% | Yes |
| flow_time_completed_s | 656.4 | 577.1 | -12% | Yes |
| time_in_system_all_s | 660.5 | 495.5 | **-25%** | Yes |
| overlapping_steps_per_case | 1.667 | 1.013 | **-39%** | Yes |

**Additional significant discrepancies:**
- `failure_rate`: 0.0417 vs 0.0155 (**-63%**, outside PI) — Bug 1
- `mean_wip`: 7.09 vs 4.43 (**-38%**, outside PI) — Bug 2
- `activity_mape`: 21% (target <15%) — Bug 1
- `variant_jsd`: 0.115 (target <0.05) — spec issue
- Waiting time at `hbw`: sim 65s vs observed 289s — Bug 2 (concurrency)
- Waiting time at `sm`: sim 12s vs observed 3s — Bug 1 (wrong durations)

---

## Root Cause Attribution

| Discrepancy | Primary Cause | Bug |
|-------------|---------------|-----|
| failure_rate -63% | vgr_1 failure probability lost | Bug 1 |
| overlapping_steps -39% | background steps not joined before next step | Bug 2 |
| mean_wip -38% | concurrency semantics wrong | Bug 2 |
| time_in_system -25% | both bugs compound | Bug 1 + Bug 2 |
| activity_mape 21% | wrong duration distributions for duplicate-named activities | Bug 1 |
| hbw waiting under-simulated | cases don't wait for concurrent steps to finish | Bug 2 |
| sm waiting over-simulated | wrong duration distribution (sm_2 constant used for sm_1) | Bug 1 |

---

## Required Action

Both bugs are in the **compiler template**, not the spec. The compiler maintainer must:

1. **Fix activity lookup** to key by `(activity_name, resource)` tuple instead of `activity_name` alone
2. **Change `CONCURRENCY_JOIN`** from `"end"` to `"next"` in the generated code
3. **Update `do_step`** to look up activities and durations using `(act_name, r)` after `pick_resource` determines the resource

After these compiler fixes, recompile and re-run the full validation pipeline.
