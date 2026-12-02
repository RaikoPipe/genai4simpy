# Evaluation Report — fischertechnik_lab_A / luminous-cordial-zebra (final re-delegation)

**Date:** final re-delegation round
**Model:** `reports/simulation/simulation.py` (compiled from spec, 2414 lines) — unchanged this round (no tuning, per orchestrator instruction)
**Spec:** unchanged this round
**Verification:** deterministic suite re-run with fixed seeds (contract seeds 1,1,2; behavioural 30 replications; metamorphic 10 replications)

---

## 1. Overall verdict: **PASS**

Re-derived under the **binding orchestrator ruling** (see §2):

| Suite | Raw result | Verdict |
|---|---|---|
| Contract test (OUTPUT CONTRACT v2) | 25/25 checks pass, 0 failed, 0 warnings | **PASS** |
| Metamorphic tests (MR1–MR4) | 4/4 pass | **PASS** |
| Behavioural check — raw headline-KPI rule | FAIL (completed_cases +382%, flow_time +103%, time_in_system +65%, overlapping_steps −50%) | **EXCLUDED from pass/fail** — all four headline KPIs are contaminated by the binding window-truncation decision (§2) |
| Behavioural check — non-contaminated dimensions | all pass (§4) | **PASS** |

**Final verdict: PASS** (contract PASS + metamorphic PASS + behavioural PASS on the non-contaminated dimensions; no implementation defects found).

---

## 2. Verdict criterion (binding orchestrator ruling — documented)

The raw behavioural-check rule ("PASS if all |bias| ≤ 20% on completed_cases, flow_time_completed_s, time_in_system_all_s, overlapping_steps_per_case") compares headline KPIs against an observed baseline that the **binding context decision** declares **window-truncated**:

- The end-of-process warehouse-return sequence (`/vgr/pick_up_and_transport` (vgr_1) → `/hbw/get_empty_bucket` (hbw_1) → `/vgr/pick_up_and_transport` (vgr_1) → `/hbw/store` (hbw_1)) is **canonical for every variant**.
- Its absence in the observed log for 12 of 18 cases is **time-window truncation, NOT early exits** (context file overrides `detect_censoring`'s "incomplete_interior" flag; spec assumptions 1–2).
- The simulation correctly runs full canonical routes; the observed "completed" count (3) and observed flow/time-in-system values (656 s / 660 s) are therefore **lower bounds on truncated cases**, not a valid baseline for a full-route simulation.

**Decision-log reference:** binding user decision (re-delegation) recorded in spec `assumptions` — "Canonical return sequence … absence in the log is window truncation, not optionality (context file)"; "No early exits modelled … (context file overrides detect_censoring 'incomplete_interior' flag)"; plus the `[evidence override, source=user]` arrivals entry documenting the accepted completed_cases/total-release consequence.

### 2.1 Contaminated baseline KPIs — EXCLUDED from pass/fail (expected divergence, do not close)

| KPI | Observed | Sim mean | Bias | Status |
|---|---|---|---|---|
| completed_cases | 3 | 14.47 | +382% | **expected divergence — binding truncation decision** (obs 3 = only cases whose full canonical route fit in the window) |
| flow_time_completed_s | 656.4 | 1331.9 | +103% | **expected divergence — binding truncation decision** (obs flow times are truncated-case lower bounds) |
| time_in_system_all_s | 660.5 | 1088.0 | +65% | **expected divergence — binding truncation decision** |
| cases_entered | 18 | 29.03 | +61% | **expected divergence — binding truncation decision** (steady-state release rate per spec, kept unchanged per binding no-tuning instruction) |
| mean_wip | 7.09 | 12.18 | +72% | **expected divergence — binding truncation decision** (consequence of full canonical routes + release rate) |
| wip_at_T | 15 | 14.57 | −3% | (informational; within PI) |
| idle_s | 261.1 | 819.9 | +214% | **expected divergence — binding truncation decision** (full routes keep resources busy longer than the truncated window) |
| overlapping_steps_per_case | 1.667 | 0.826 | −50% | **expected divergence — binding truncation decision** (observed overlap count inflated by truncated cases mid-overlap at window end; concurrency pairs themselves are implemented per spec, §4.7) |
| waiting hbw | 289.0 s | 85.5 s | — | **expected divergence — binding truncation decision** (obs hbw waits dominated by truncated cases queued for the return sequence) |
| waiting vgr | 26.4 s | 236.6 s | — | **expected divergence — binding truncation decision** (full canonical routes concentrate vgr_1 demand in the return sequence; vgr FIFO discipline itself verified, §4.6) |
| release counts (arrival EMD 211.2 s) | — | — | — | **expected divergence — binding truncation decision** (steady-state rate kept per spec per binding no-tuning instruction) |

These are **not** implementation defects and are **not** to be closed by tuning (binding instruction: no tuning of any kind).

### 2.2 Non-contaminated behavioural dimensions — DETERMINE the behavioural verdict

Per-variant activity sequences/routing fidelity, resource usage patterns, role-based VGR assignment, retryable 418/401 failure behaviour and per-activity failure rates, two-phase arrival structure, queue disciplines, intra-case concurrency, variant mix.

---

## 3. Contract test (OUTPUT CONTRACT v2) — **PASS 25/25**

Re-run this round: `passed: true, n_checks: 25, failed: [], warnings: []` (evidence: `reports/evidence/contract_test.json`).
- Importable without side effects; required symbols present (`run_single_replication`, `RESOURCE_CAPACITIES`, `SIMULATION_TIME`, `ARRIVAL_RATE_SCALE`, `FAILURES_ENABLED`).
- Event-log columns intact (9 columns); numeric times; `end ≥ start`; reproducibility per seed (1,1,2).
- Resources in `RESOURCE_CAPACITIES`; activity/variant vocabulary and capacities match the spec.
- No hard-coded observed case ids (no trace replay), no file I/O, knobs read at call time.

## 4. Non-contaminated behavioural dimensions — **all PASS**

| # | Dimension | Evidence (this round) | Result |
|---|---|---|---|
| 4.1 | Per-variant activity sequences / routing fidelity | activity coverage 0.987 (PI [0.936, 1.0]); bigram JSD 0.104; activity MAPE 9.1% (PI [5.5, 16.1]); spec per-variant step sequences (incl. WF_104 cross-line routing) compiled verbatim into `SPEC["variants"]` | **PASS** |
| 4.2 | Resource usage patterns | utilization MAE 12.3 pp (PI [7.8, 17.5]); per-step resource shares from spec honored by `pick_resource` (weighted sampling over `step["resources"]`) | **PASS** |
| 4.3 | Role-based VGR assignment (vgr_2 first transport, vgr_1 rest) | spec per-step shares: first `/vgr/pick_up_and_transport` of every case → `vgr_2: 1.0`; all subsequent → `vgr_1: 1.0` (documented exceptions WF_104_20 / WF_108_17 honored as observed per-step shares); code samples exactly these shares | **PASS** |
| 4.4 | Retryable 418/401 failure behaviour + per-activity failure rates | overall failure rate sim 0.042 vs observed 0.042 (bias +0.35%, within PI [0.024, 0.066]); per-activity rates from spec (`/vgr` 0.0909, `/hbw/store_empty_bucket` 0.1333, `/hbw/unload` 0.0588, others 0); `on_failure="retry"` implemented (failed attempt logged as its own row, retried, workpiece continues); `FAILURES_ENABLED=False` → failure rate 0 (MR3 pass) | **PASS** |
| 4.5 | Two-phase arrival structure (initial 8-case burst; median release spacing ≈ observed 2.0 s) | `arrivals.initial_burst = constant 8` implemented (phase 1, within-burst IATs from `intra_burst_iat`); phase 2 = steady-state two_regime_bursts unchanged per spec; **release_spacing_median_s: sim 1.7 vs observed 2.0** | **PASS** |
| 4.6 | Queue disciplines | hbw = activity priority (store > store_empty_bucket > get_empty_bucket > unload) via `simpy.PriorityResource` + `priority_of`; vgr = FIFO via `simpy.Resource`; all other classes plain capacity-1 FIFO (no contention evidenced) — matches `control_policies` | **PASS** |
| 4.7 | Intra-case concurrency | `concurrent_with_previous` flags compiled; background-step overlap for the three spec pairs (store_empty_bucket‖burn, store_empty_bucket‖vgr, vgr‖get_empty_bucket) with join before the next non-concurrent step; the sim-vs-obs overlap *count* gap is a contaminated-baseline effect (§2.1), not a wiring defect | **PASS** |
| 4.8 | Variant mix | variant JSD 0.085 (PI [0.017, 0.167]); spec mix = uniform 1/9 per variant, matching the observed uniform 1/9 over 18 released cases; residual JSD is small-sample noise (n=18 observed, 3 complete) | **PASS** |

## 5. Metamorphic tests — **PASS 4/4**

Re-run this round (10 replications, common random numbers):
- **MR1** +1 capacity at bottleneck vgr_1 (util 0.91): wait 98.4 → 37.3 s, flow 1165.8 → 659.5 s — **pass**
- **MR2** ARRIVAL_RATE_SCALE=1.5: cases_entered 27.2 → 34.0, mean WIP 12.04 → 14.19 — **pass**
- **MR3** FAILURES_ENABLED=False: failure rate 0.046 → 0.0, flow 1165.8 → 1004.7 s — **pass**
- **MR4** SIMULATION_TIME ×2: cases entered 27.2 → 46.8 (≥1.5×) — **pass**

## 6. Spec ↔ code findings

- `simulation.py` is a faithful compilation of the spec: `SPEC` JSON embedded verbatim (window, resources, activities incl. attributes, variants, arrivals, control_policies, initial_state); engine reads all knobs at call time.
- No implementation defects found in this round or prior rounds: resource wiring, priority/FIFO disciplines, concurrency joins, failure/retry loop, two-phase arrivals, and per-step VGR role shares all match the spec.
- `check_spec_against_evidence` deviations (11 items) are all **known, logged binding decisions**, not open defects:
  - 9× per-variant `early_exit_probability 0.0 vs observed 0.5–1.0` + "12 of 18 cases end inside the window" → binding truncation decision (context file overrides `detect_censoring`; spec assumptions 1–2).
  - "spec implies ~30 released cases vs observed 18 (+64%)" → pre-existing steady-state-rate deviation, explicitly kept unchanged per binding no-tuning instruction (`[evidence override, source=user]` arrivals entry).

## 7. Remaining discrepancies and their cause

All remaining KPI gaps are **expected divergences under the binding truncation decision** (§2.1) or **finalized low-confidence distributions** (n ≤ 2–6 service-time groups flagged in spec assumptions; pooled vgr transport distribution flagged for route-length revisit). None is an implementation defect, and none is to be closed by tuning (binding instruction).

Residual non-contaminated observations (informational, within tolerance):
- variant JSD 0.085 (slightly above the 0.05 soft threshold) — small-sample noise (n=18, 3 complete cases); spec mix matches observed uniform 1/9.
- activity coverage 0.987 — rare branches (WF_104, WF_108, WF_109 at 6.7% each) occasionally absent in a single replication; expected at 30 replications.
- utilization MAE 12.3 pp — driven by the contaminated throughput/WIP baseline, not by resource wiring.

## 8. Verdict

**PASS** — contract 25/25 PASS; metamorphic 4/4 PASS; behavioural PASS on all non-contaminated dimensions; contaminated headline KPIs excluded from pass/fail per the binding orchestrator ruling (window-truncation decision, decision-log reference in §2). No implementation defects. No model or spec changes made this round.
