# Execution Results

**Spec version:** `concurrency_join: "end"` (reverted from "next")
**Compiled:** simulation.py (2189 lines)

---

## Contract Test: PASSED

- **26/26 checks passed**, 0 failures
- **Warning:** spec activities never emitted in seed 1: `['/dm/lower']`
- Evidence: `output/fischertechnik_lab_A/passionate-magnificent-tortoise/reports/evidence/contract_test.json`

---

## Behavioural Check: FAIL

**Verdict:** FAIL — 4 headline KPIs exceed 20% bias threshold; 3 exceed 50%.

| KPI | Observed | Sim Mean | 95% PI | Bias % | Covered |
|---|---|---|---|---|---|
| completed_cases | 3 | 12.9 | [8.45, 17.0] | +330% | No |
| flow_time_completed_s | 657 | 1430 | [1135, 1705] | +118% | No |
| time_in_system_all_s | 662 | 1235 | [974, 1523] | +86% | No |
| overlapping_steps_per_case | 1.67 | 0.87 | [0.60, 1.49] | -48% | No |
| cases_entered | 18 | 25.6 | [17.7, 36.8] | +42% | Yes |
| wip_at_T | 15 | 12.7 | [2.5, 27.0] | -15% | Yes |
| failure_rate | 0.042 | 0.043 | [0.025, 0.065] | +4% | Yes |
| idle_s | 243 | 883 | [591, 1151] | +264% | No |
| mean_wip | 7.1 | 12.5 | [7.2, 19.2] | +76% | No |
| activity_mape | — | 13.5 | [8.9, 20.7] | — | — |
| variant_jsd | — | 0.077 | [0.022, 0.169] | — | — |
| utilization_mae_pp | — | 11.3 | [6.9, 16.8] | — | — |

**Waiting time by resource class (observed vs sim):**

| Resource | Observed (s) | Sim (s) |
|---|---|---|
| dm | 4.1 | 0.0 |
| hbw | 289.0 | 108.8 |
| hw | 3.9 | 0.3 |
| mm | 6.2 | 0.2 |
| ov | 6.2 | 2.8 |
| pm | 3.2 | 0.5 |
| sm | 2.7 | 8.9 |
| vgr | 26.4 | 202.4 |
| wt | 5.5 | 0.6 |

**Distribution distances:**
- Cycle-time EMD: 766 s
- Arrival EMD: 294 s
- Bigram JSD: 0.569

**Key findings:**
1. **completed_cases:** sim mean 12.9 vs observed 3 (bias +330%) — far too many cases complete
2. **flow_time_completed_s:** sim mean 1430 s vs observed 657 s (bias +118%) — cases take too long
3. **time_in_system_all_s:** sim mean 1235 s vs observed 662 s (bias +86%)
4. **overlapping_steps_per_case:** sim mean 0.87 vs observed 1.67 (bias -48%) — too little parallelism
5. **vgr waiting:** sim 202 s vs observed 26 s — vgr_1 is a severe bottleneck in simulation
6. **hbw waiting:** sim 109 s vs observed 289 s — underestimates hbw queueing
7. **Activity `/vgr/pick_up_and_transport`** never simulated
8. **Variant mix JSD 0.077 > 0.05** — variant distribution mismatch

**Evidence:** `output/fischertechnik_lab_A/passionate-magnificent-tortoise/reports/evidence/behavioural_check.json`

---

## Metamorphic Tests: PASSED

All 4 metamorphic relations passed (10 replications, T=3183 s):

| Relation | Status | Base | Follow-up |
|---|---|---|---|
| MR1: +1 capacity at vgr_1 must not increase waiting/flow | **pass** | wait=92.6, flow=1115 | wait=29.8, flow=660.5 |
| MR2: ARRIVAL_RATE_SCALE=1.5 must not decrease cases/WIP | **pass** | entered=30.5, WIP=13.9 | entered=31.2, WIP=15.2 |
| MR3: FAILURES_ENABLED=False → failure rate 0, no flow increase | **pass** | fail=0.038, flow=1115 | fail=0.0, flow=984.8 |
| MR4: 2× SIMULATION_TIME → ≥1.5× cases entered | **pass** | 30.5 | 46.8 |

**Evidence:** `output/fischertechnik_lab_A/passionate-magnificent-tortoise/reports/evidence/metamorphic_tests.json`

---

## Summary

- **Contract:** ✅ All 26 checks passed
- **Behavioural:** ❌ FAIL — major biases in completed cases (+330%), flow time (+118%), time in system (+86%), and overlapping steps (-48%)
- **Metamorphic:** ✅ All 4 relations passed

**Root causes (spec-level, not code):**
1. **Arrival schedule / rate** — the simulation generates far more completed cases (12.9 vs 3) and more entered cases (25.6 vs 18), suggesting inter-arrival times are too short or the arrival window is mis-specified
2. **`concurrency_join: "end"`** — with sequential joining, overlapping steps drop to 0.87 vs observed 1.67, indicating the observed data has significant parallelism that `"end"` joining cannot reproduce
3. **Resource capacities / durations** — vgr waiting is 8× higher in simulation (202 s vs 26 s), making vgr_1 an artificial bottleneck; hbw waiting is underestimated (109 s vs 289 s)
4. **Activity `/vgr/pick_up_and_transport`** is defined in the spec but never emitted, suggesting a missing activity mapping or unreachable path
