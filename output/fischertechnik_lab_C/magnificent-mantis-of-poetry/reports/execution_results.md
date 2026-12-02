# Execution Results — fischertechnik_lab_C (magnificent-mantis-of-poetry)

Recompiled `simulation.py` (2361 lines) from the fixed spec (arrivals now use `{"scale": ...}` for `intra_burst_iat` = 1.9737 and `inter_burst_gap` = 418.8268). All knobs read at call time; no file I/O; no trace replay.

## 1. Contract test (OUTPUT CONTRACT v2)
**PASS — 26/26 checks, 0 failures.**
Warnings (non-blocking): spec activities never emitted in seed 1: `/dm/drill`, `/pm/punch_ribbing` (rare branches, n=2 each).
Evidence: `reports/evidence/contract_test.json`

## 2. Behavioural check (30 replications)
**Verdict: FAIL** — rule: PASS if all |bias| ≤ 20% on [completed_cases, flow_time_completed_s, time_in_system_all_s, overlapping_steps_per_case]; FAIL if any > 50%.
Bias: completed_cases **+81.8%**, flow_time_completed_s **+74.9%**, time_in_system_all_s **+113.8%**, overlapping_steps_per_case **−13.5%**.

| KPI | observed | sim mean | 95% PI | bias % | PI covered |
|---|---|---|---|---|---|
| completed_cases | 13 | 23.633 | [12.6, 32.8] | +81.8 | yes |
| cases_entered | 37 | 39.233 | [16.5, 64.2] | +6.0 | yes |
| wip_at_T | 24 | 15.6 | [3.2, 35.9] | −35.0 | yes |
| flow_time_completed_s | 597.549 | 1045.006 | [511.8, 1899.6] | +74.9 | yes |
| time_in_system_all_s | 430.603 | 920.436 | [440.6, 1789.1] | +113.8 | **no** |
| failure_rate | 0.013 | 0.014 | [0.001, 0.021] | +5.5 | yes |
| overlapping_steps_per_case | 1.462 | 1.264 | [0.80, 1.63] | −13.5 | yes |
| idle_s | 169.538 | 585.544 | [54.1, 1429.3] | +245.4 | yes |
| activity_mape | — | 9.906 | [3.6, 21.2] | — | — |
| activity_coverage | — | 0.968 | [0.89, 1.0] | — | — |
| variant_jsd | — | 0.068 | [0.01, 0.19] | — | — |
| utilization_mae_pp | — | 8.065 | [3.3, 14.1] | — | — |
| mean_wip | 6.068 | 9.569 | [1.6, 22.9] | +57.7 | yes |

Waiting by class (obs vs sim, s): dm 3.0/0.7, hbw 177.9/87.6, hw 3.1/13.8, mm 4.8/0.3, ov 5.0/1.9, pm 3.2/0.3, sm 2.5/0.2, **vgr 19.4/122.3**, wt 6.5/0.1.
Release spacing median: obs 1.6 s vs sim 14.8 s.
Distances: cycle_time_emd 530.4 s, arrival_emd 230.5 s, bigram_jsd 0.099.

**Findings (verbatim):**
- time_in_system_all_s: sim mean 920 vs observed 431 (bias +114%), observed value outside the 95% PI [441, 1.79e+03]
- activity coverage 0.97: some observed activities are missing in some replications (rare branches)
- variant mix JSD 0.068 > 0.05
- mean waiting at hbw: sim 88 s vs observed 178 s
- mean waiting at hw: sim 14 s vs observed 3 s
- mean waiting at vgr: sim 122 s vs observed 19 s
- mean waiting at wt: sim 0 s vs observed 7 s
- median case release spacing: sim 15 s vs observed 2 s
- idle/wait time per completed case before vgr steps: sim 539 s vs observed 114 s
- largest utilisation deviations (pp): vgr_1 31, hbw_1 15, hw_1 12

Evidence: `reports/evidence/behavioural_check.json`

## 3. Metamorphic tests (10 replications, T = 5461.506544 s)
**All PASS.**
- MR1 +1 capacity at bottleneck vgr_1 (util 0.62) must not increase waiting/flow time — **pass** (wait 48.2→17.5, flow 876.4→462.9)
- MR2 ARRIVAL_RATE_SCALE=1.5 must not decrease cases entered or mean WIP — **pass** (cases 29.9→52.6, wip 6.71→14.13)
- MR3 FAILURES_ENABLED=False → failure rate 0, flow time not increased — **pass** (fail 0.014→0.0, flow 876.4→786.7)
- MR4 SIMULATION_TIME ×2 → cases entered roughly scales (≥1.5×) — **pass** (29.9→65.6)

Evidence: `reports/evidence/metamorphic_tests.json`

## 4. Spec-vs-evidence deviations (root causes of the FAIL)
The compiler implements the spec exactly, so the remaining gaps are SPEC decisions:

1. **`on_failure` = "retry" on both failure activities** (`/hbw/unload` p=0.0541, `/vgr/pick_up_and_transport` p=0.0288). The requirement is TERMINAL scrap (case aborts, no retry), but the spec keeps the schema default `retry`, so the engine retries up to MAX_ATTEMPTS=20. This is why the simulated failure_rate (0.014) is far below the per-attempt p (0.0541/0.0288) and why scrapped cases are under-counted. The spec's own `assumptions` state "observed failures are terminal precondition violations (case aborts), so the retry path is never exercised in the data" — the `on_failure` field contradicts that. **Most likely responsible for: completed_cases bias, failure_rate, scrapped count.**

2. **Inflated `early_exit_probability`** (WF_101 0.50, WF_103 0.20, WF_104 0.33, WF_1107 0.25). The spec's `assumptions` explicitly say the tool's early-exit rates "are therefore inflated and the spec uses failure-only rates," yet the variant-level `early_exit_probability` still carries the inflated all-mid-window-stop values. These cause cases to exit at non-terminal steps, which (a) deflates completed_cases and (b) inflates time_in_system_all_s (incomplete cases counted with long in-system time). **Most likely responsible for: time_in_system_all_s +114%, completed_cases +82%, wip_at_T −35%.**

3. **WF_104 rework modelled as a fixed inline 23-step sequence, not a probabilistic branch.** The requirement is a rework branch after `/hw/human_review` with p=1/3 (both paths ending at terminal `/hbw/store` on hbw_1). The spec's `assumptions` acknowledge "the schema has no branch node and only one case exhibits it," so the rework is baked inline — every WF_104 case runs the 9-step rework pass, inflating flow time for that variant. **Contributes to: flow_time_completed_s +75%.**

4. **vgr_1 over-congested.** vgr_1 is a shared resource used by nearly every variant's tail steps; sim wait at vgr (122 s) ≫ observed (19 s), and vgr_1 utilisation deviates by 31 pp. Combined with the inflated early-exits (more cases piling into the shared vgr tail), this drives the flow-time and idle-time gaps. **Contributes to: flow_time, idle_s, vgr wait.**

## Seed-1 counts (deterministic demo, `run_single_replication(1)`)
- **Total cases released: 12**
- **Total attempts (event-log rows): 179**
- **Completed (reached terminal `/hbw/store`): 10**
- **Scrapped (terminal failure at `/hbw/unload`): 2**
- In-progress at T: 0 (12 = 10 + 2)

Per-activity attempt counts (seed 1): /vgr/pick_up_and_transport 57, /hbw/store_empty_bucket 13, /hbw/unload 12, /ov/burn 12, /hw/human_review 11, /hbw/get_empty_bucket 10, /hbw/store 10, /wt/pick_up_and_transport 10, /sm/transport 9, /mm/deburr 6, /mm/mill 6, /ov/temper 5, /pm/punch_gill 4, /mm/transport_from_to 4, /sm/sort 4, /pm/punch_recesses 3, /dm/cylindrical_drill 1, /dm/lower 1, /mm/drill 1.
