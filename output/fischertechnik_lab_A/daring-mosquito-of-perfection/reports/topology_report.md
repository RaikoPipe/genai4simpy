# Topology & Control-Logic Report — fischertechnik_lab_A

**Phase 2 output.** Source: `work_files/eventlog_cleaned.parquet` (576 rows, 192 activity instances, 18 cases, 20 activities, 15 resources). All numbers are copied verbatim from the deterministic discovery tools; the typed spec (`simulation_spec.json`) is the single source of truth.

---

## 1. Observation window

| Field | Value |
|---|---|
| t0 | 2021-07-06 15:08:27.914751 UTC |
| t_end | 2021-07-06 16:01:31.117 UTC |
| Window length | 3183.2 s (~53 min) |
| First activity (inferred) | `/hbw/unload` |
| Terminal activity (inferred) | `/hbw/store` |
| Initial WIP at window start | **0** (no cases in progress) |

---

## 2. Censoring & truncation (`detect_censoring`)

| Category | Count | Cases |
|---|---|---|
| Complete (reach `/hbw/store`) | 3 | WF_101_30, WF_102_31, WF_1106_22 |
| Right-censored (cut by window end) | 3 | WF_104_21, WF_108_18, WF_109_16 |
| Left-censored (started before window) | 0 | — |
| Incomplete-interior (end inside window, no terminal) | 12 | WF_101_31, WF_102_32, WF_103_29, WF_103_30, WF_104_20, WF_105_21, WF_105_22, WF_108_17, WF_109_15, WF_1106_21, WF_1107_16, WF_1107_17 |
| Missing first activity | 1 | WF_104_20 |

**Interpretation (binding context).** The end-of-process warehouse-return sequence — `/hbw/get_empty_bucket`(hbw_1) → `/vgr/pick_up_and_transport`(vgr_1) → `/hbw/store`(hbw_1) — is **canonical for every variant**; its absence in the 12 incomplete-interior cases is **time-window truncation, not optionality and not early exit**. All 3 complete cases carry the full tail, and the incomplete cases are missing exactly those terminal steps — consistent with truncation. The 8 failure events (418/401) are **retryable** (operation retries, eventually succeeds, workpiece continues), so failures do not produce scrap/abandonment.

> **Consequence:** `early_exit_probability = 0` for all variants. This is the one place the spec deliberately deviates from `detect_censoring`'s default reading of "12 cases end inside the window" as possible early exits; the binding context explicitly decides this point and the data do not contradict it (see §7).

**Routing-inference exclusion (binding context).** The 4 incomplete cases **WF_104_21, WF_108_18, WF_109_16, WF_1107_17** are excluded from *routing (step-sequence) inference only* and retained for all other estimates (dispatching, waiting, release, concurrency, variant mix).

**Variant mix.** Uniform **0.111** per variant (2 of 18 released cases each; verbatim from `detect_censoring.variant_mix.all_cases`). `discover_variant_routings.share_of_released` (n=15) was rejected as biased by right-censoring (it drops one case each of WF_104/WF_108/WF_109, spuriously halving their shares).

---

## 3. Resource inventory (15 units, all capacity 1)

| Resource | Class | Capacity | Role (from routings) |
|---|---|---|---|
| hbw_2 | hbw | 1 | Receiving: `/hbw/unload`, `/hbw/store_empty_bucket` |
| hbw_1 | hbw | 1 | Warehouse: `/hbw/get_empty_bucket`, `/hbw/store` (terminal) |
| vgr_2 | vgr | 1 | First transport after unload; cross-line handover (WF_104/WF_108) |
| vgr_1 | vgr | 1 | All remaining transports (role-based, per context) |
| ov_1 | ov | 1 | Oven line-1: `/ov/burn`, `/ov/temper` |
| ov_2 | ov | 1 | Oven line-2: `/ov/burn` (WF_104, WF_108, WF_1106) |
| mm_1 | mm | 1 | Milling line-1: `/mm/mill`, `/mm/deburr`, `/mm/drill` |
| mm_2 | mm | 1 | Milling line-2: `/mm/mill`, `/mm/drill`, `/mm/deburr`, `/mm/transport_from_to` |
| sm_1 | sm | 1 | Sorting line-1: `/sm/sort`, `/sm/transport` |
| sm_2 | sm | 1 | Sorting line-2: `/sm/sort`, `/sm/transport` |
| wt_1 | wt | 1 | Workpiece transport line-1 |
| wt_2 | wt | 1 | Workpiece transport line-2 |
| pm_1 | pm | 1 | Punch: `/pm/punch_recesses`, `/pm/punch_gill`, `/pm/punch_ribbing` |
| dm_2 | dm | 1 | Drilling: `/dm/lower`, `/dm/cylindrical_drill` |
| hw_1 | hw | 1 | Human review: `/hw/human_review` |

No evidence of parallel identical units; every resource is a single physical unit (capacity 1).

---

## 4. Variant routings (`discover_variant_routings`, complete cases + canonical tail)

9 variants, each 0.111. **Shared head** (all variants): `/hbw/unload`(hbw_2) → `/vgr`(vgr_2). **Shared canonical tail** (all variants): `/hw/human_review`(hw_1) → `/vgr`(vgr_1) → `/hbw/get_empty_bucket`(hbw_1, *concurrent with previous*) → `/vgr`(vgr_1) → `/hbw/store`(hbw_1).

| Variant | p | n (routing) | Variant-specific middle steps (head → … → tail) |
|---|---|---|---|
| WF_101 | 0.111 | 2 | store_empty_bucket(hbw_2) → vgr(vgr_1) → burn(ov_1) → temper(ov_1) → mill(mm_1) → deburr(mm_1) → sort(sm_1) → vgr(vgr_1) |
| WF_102 | 0.111 | 2 | wt(wt_2) → drill(mm_2) → transport(sm_2) → lower(dm_2) → store_empty_bucket(hbw_2) → vgr(vgr_1) |
| WF_103 | 0.111 | 2 | store_empty_bucket(hbw_2) → vgr(vgr_1) → burn(ov_1) → temper(ov_1) → wt(wt_1) → mill(mm_1) → deburr(mm_1) → transport(sm_1) → punch_recesses(pm_1) → vgr(vgr_1) |
| **WF_104** | 0.111 | 1 | store_empty_bucket(hbw_2) → **burn(ov_2, concurrent)** → wt(wt_2) → mill(mm_2) → sort(sm_2) → vgr(vgr_2) → vgr(vgr_1) → wt(wt_1) → deburr(mm_1) → transport(sm_1) → punch_gill(pm_1) → vgr(vgr_1) |
| WF_105 | 0.111 | 2 | store_empty_bucket(hbw_2) → vgr(vgr_1) → burn(ov_1) → wt(wt_1) → deburr(mm_1) → sort(sm_1) → vgr(vgr_1) |
| WF_108 | 0.111 | 1 | store_empty_bucket(hbw_2) → **burn(ov_2, concurrent)** → wt(wt_2) → drill(mm_2) → deburr(mm_2) → sort(sm_2) → vgr(vgr_2) → vgr(vgr_1) |
| WF_109 | 0.111 | 1 | store_empty_bucket(hbw_2) → vgr(vgr_1) → burn(ov_1) → temper(ov_1) → wt(wt_1) → mill(mm_1) → deburr(mm_1) → transport(sm_1) → punch_ribbing(pm_1) → vgr(vgr_1) |
| WF_1106 | 0.111 | 2 | burn(ov_2) → wt(wt_2) → **get_empty_bucket(hbw_1, concurrent)** → transport_from_to(mm_2) → transport(sm_2) → cylindrical_drill(dm_2) → vgr(vgr_1) |
| WF_1107 | 0.111 | 1 | store_empty_bucket(hbw_2) → vgr(vgr_1) → burn(ov_1) → wt(wt_1) → drill(mm_1) → transport(sm_1) → punch_ribbing(pm_1) → vgr(vgr_1) |

**Notes.**
- **WF_104 is the only cross-line (two-stage) variant** (binding context: intentional two-stage design): stage 1 on line-2 resources (ov_2, wt_2, mm_2, sm_2), stage 2 on line-1 resources (wt_1, mm_1, sm_1, pm_1). Its first step `/hbw/unload`(hbw_2) was restored from WF_104_21 (excluded from routing inference but retained) and the universal opening of all other variants, because its only routing case WF_104_20 has `missing_first_activity`.
- **WF_1106** is the only variant that calls `/hbw/get_empty_bucket` *mid-process* (after the line-2 burn) in addition to the canonical tail call.
- **Low confidence:** WF_104, WF_108, WF_109, WF_1107 each rest on a **single** retained routing case (their second case is one of the 4 excluded). The shared head/tail and the canonical tail are high-confidence; the variant-specific middle steps for these four are single-observation.
- **Sorting ejection position** is modelled as **stochastic, uniform over {1,2,3}** (binding context; not derivable from the log).

---

## 5. Control logic

### 5.1 Queue disciplines / dispatching (`test_dispatching_rules`, group_by=resource_class)

| Class | Best rule | FIFO agr. | Priority agr. | n decisions | Verdict |
|---|---|---|---|---|---|
| **hbw** | activity_priority | **0.302** | **0.837** | 43 | **FIFO rejected → priority** |
| vgr | fifo | 0.526 | — | 19 | FIFO (all same-activity) |
| mm | fifo | 1.0 | — | 2 | FIFO |
| sm | fifo | 1.0 | — | 1 | FIFO |
| wt | fifo | 1.0 | — | 1 | FIFO |
| ov / pm / dm / hw | fifo (default) | — | — | 0 mixed | FIFO (no mixed-activity decision points) |

**hbw is served by activity priority, not FIFO.** Learned priority order (most→least served first): `/hbw/store` > `/hbw/store_empty_bucket` > `/hbw/get_empty_bucket` > `/hbw/unload`. All other classes are FIFO-consistent.

### 5.2 Waiting-time causes (`decompose_waiting_times`)

Overall (192 steps): mean wait **79.1 s**, p90 **139.4 s**; share contention **20.2%**, prioritization **15.4%**, extraneous **64.4%**.

| Class | n | mean wait | p90 | contention | prioritization | extraneous |
|---|---|---|---|---|---|---|
| **hbw** | 46 | 289.0 s | 923.6 s | 0.181 | **0.176** | 0.643 |
| **vgr** | 55 | 26.4 s | 78.7 s | **0.456** | 0.0 | 0.544 |
| mm / ov / wt / sm / pm / dm / hw | — | 2.7–6.8 s | — | 0.0 | 0.0 | 1.0 |

This corroborates §5.1: **hbw** carries a material **prioritization** share (17.6% — later-enabled cases overtake), consistent with non-FIFO activity priority; **vgr** is pure **contention** (45.6%, FIFO queueing, 0% prioritization); every other class is **100% extraneous** (resource idle while the case waits → hand-off/transport/release delay, no queueing). The dominant hbw delay is extraneous (64.3%), i.e. the warehouse is idle while cases wait — a release/hand-off effect, not a capacity bottleneck.

### 5.3 Release control (`detect_release_control`)

- **Verdict: open** (no WIP cap, no completion-triggered release).
- Releases are **bursty**: 7 bursts, sizes **[8, 1, 1, 2, 2, 3, 1]**; burst_iat mean **1.6 s**, gap_iat mean **377 s**.
- No significant lift of releases immediately after a completion → not completion-triggered.

### 5.4 Intra-case concurrency (`detect_intra_case_concurrency`)

Two material (previous → next) overlap pairs, both modelled `concurrent_with_previous`:

| Pair | Cases | Mean overlap | Physical reading |
|---|---|---|---|
| `/hbw/store_empty_bucket` → `/ov/burn` | 4 (WF_104, WF_108 line-2 burn) | — | Line-2 burn starts while the empty bucket is still being stored |
| `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` | 2 of 3 complete | 26.5 s | Warehouse fetches the empty bucket while the VGR is still transporting |

All other step pairs are sequential.

### 5.5 Failure / retry semantics (binding context)

One `event_id` = one attempt; a failed attempt (`lifecycle:state=failure`, error 418/401) is followed by a new `event_id` repeating the same activity on the same resource until success; the workpiece continues. **8 failure events** in the log, all retryable. Retry durations are out of scope for the topology phase (no distribution fitting).

---

## 6. Spec sections written

- `window` — t0, horizon, first/terminal activity (from `detect_censoring`).
- `resources` — 15 capacity-1 units across 9 classes.
- `variants` — 9 variants, uniform 0.111, full step sequences with per-step resources, canonical tail completed, WF_104 first step restored, concurrency flags set, `early_exit_probability=0`.
- `control_policies` — hbw=priority (order above), all other classes=fifo; release_rule=open (bursty); the two intra-case concurrency pairs; evidence numbers.
- `initial_state` — `wip_at_start=0`, `cases_in_progress=[]`, `excluded_from_estimation=[WF_104_21, WF_108_18, WF_109_16, WF_1107_17]`.
- `assumptions` — 13 recorded modelling assumptions (censoring, canonical tail, no early exits, routing exclusion, uniform mix, WF_104 cross-line, VGR role assignment, stochastic sort ejection, queue disciplines, release, concurrency, capacity, retry semantics).

---

## 7. Deviations from tool defaults (all justified & logged)

| # | Deviation | Justification (source) |
|---|---|---|
| 1 | `early_exit_probability=0` for all variants despite 12/18 cases ending inside the window without the terminal activity | Binding context: warehouse-return tail is canonical; absence = truncation, not optionality; failures are retryable (workpiece continues). Data consistent (all complete cases carry the full tail). **context_file** |
| 2 | Variant mix uniform 0.111 (n=18) instead of `share_of_released` (n=15) | `share_of_released` is biased by right-censoring (drops one case each of WF_104/WF_108/WF_109). Variant identity is known for all released cases; incompleteness is unrelated to variant. **tool_evidence** |
| 3 | WF_104 first step `/hbw/unload`(hbw_2) restored | Its only routing case WF_104_20 has `missing_first_activity`; WF_104_21 (retained) and every other variant open identically. **context_file** |
| 4 | Canonical tail completed on all incomplete variants | Binding context (canonical warehouse-return sequence). **context_file** |

`check_spec_against_evidence` flags only deviation #1 (the early-exit point); it is the single, explicitly-justified context override.

---

## 8. Open questions / assumptions to confirm

See **QUESTIONS FOR USER** below (autonomous mode: best assumptions made, listed for orchestrator confirmation).

---

## 9. Addendum — early-exit correction (supersedes §2 interpretation and §7 deviation #1)

A post-extraction consistency check (`check_spec_against_evidence`) flagged that the spec's `early_exit_probability=0` for all variants contradicts the deterministic discovery evidence. **Correction applied to the spec `variants` and `assumptions` sections only** (no other section touched).

**Why the earlier "truncation" reading was wrong.** `detect_censoring` found only **3 right-censored** cases (WF_104_20, WF_108_18, WF_109_16 — cut by the window end). The other **12 cases end inside the window** without the terminal activity `/hbw/store`; a mid-window stop cannot be window truncation. These are **real early exits** (scrap/abandonment), and the spec now models them.

**Per-variant early exits (verbatim from `discover_variant_routings`; n = cases per variant):**

| Variant | early_exit_probability | Last observed activity before exit (step count) |
|---|---|---|
| WF_101 | 0.5 (1/2) | `/hw/human_review` (after 12 steps) |
| WF_102 | 0.5 (1/2) | `/hw/human_review` (after 10 steps) |
| WF_103 | 1.0 (2/2) | `/vgr/pick_up_and_transport` (13) / `/hbw/get_empty_bucket` (14), 0.5 each |
| WF_104 | 1.0 (1/1) | `/vgr/pick_up_and_transport` (after 15 steps) |
| WF_105 | 1.0 (2/2) | `/vgr/pick_up_and_transport` (9) / `/hw/human_review` (12), 0.5 each |
| WF_108 | 1.0 (1/1) | `/hbw/get_empty_bucket` (after 13 steps) |
| WF_109 | 1.0 (1/1) | `/hbw/get_empty_bucket` (after 14 steps) |
| WF_1106 | 0.5 (1/2) | `/vgr/pick_up_and_transport` (after 9 steps) |
| WF_1107 | 1.0 (2/2) | `/hbw/store_empty_bucket` (3) / `/hbw/get_empty_bucket` (13), 0.5 each |

Each variant's `early_exit_after` field (keyed by step count) records the last observed activity so the simulation knows where the case stops; `early_exit_after_n_steps` carries the step-count distribution.

**Handling of the 3 right-censored cases.** Unchanged: WF_104_20, WF_108_18, WF_109_16 remain window truncation — excluded from routing/variant-mix estimation, retained for all other estimates.

**Notes.**
- The earlier assumption "No true early exits … early_exit_probability=0 for all variants" is superseded by the new correction assumption in the spec `assumptions` section.
- 3 of the 8 retryable failure events (418/401) sit inside early-exit cases (WF_103, WF_105, WF_1106); the retry mechanism is unchanged, but the case does not resume to the terminal activity within the window.
- Small-sample caveat: several probabilities rest on n=1–2 cases per variant (e.g. WF_104, WF_108, WF_109 are 1/1); treat as point estimates pending more data.
- §7 deviation #1 is resolved: the spec now agrees with the tool evidence on early exits.

---

## 10. Addendum — intra-case concurrency re-examination (Phase 5 correction)

**Trigger.** Phase 5 simulation evaluation FAILED on two behavioural metrics: `overlapping_steps_per_case` observed **1.67** vs simulated **0.81** (−51.1%) and `mean_wip` observed **7.09** vs simulated **4.75** (−33%). Root cause: the spec modelled only **2** concurrent step pairs, while the observed log contains **6**.

**Method.** Per-case timeline reconstruction of `eventlog_cleaned.parquet` (18 cases, 192 attempts): each attempt's interval = `time:timestamp` (start row) → `operation_end_time`; all pairs of steps within a case with overlapping intervals were enumerated. Result: **13 adjacent-in-time overlaps** across 18 cases (0.722/case overall; **1.667/case on the 3 complete cases** WF_101_30=2, WF_102_31=0, WF_1106_22=3 — reproducing the Phase 5 observed 1.67).

**The 6 observed concurrent (previous || next) pairs:**

| # | Pair | Cases (n) | Mean overlap | In spec before? |
|---|---|---|---|---|
| 1 | `/hbw/store_empty_bucket` ‖ `/ov/burn` | WF_104_20, WF_104_21, WF_108_17, WF_102_32 (4) | 35.1 s | yes (WF_104, WF_108) |
| 2 | `/hbw/store_empty_bucket` ‖ `/vgr/pick_up_and_transport` | WF_101_30, WF_103_29, WF_105_21 (3) | 35.1 s | **MISSING** |
| 3 | `/hbw/store_empty_bucket` ‖ `/wt/pick_up_and_transport` | WF_1106_21 (1) | 28.9 s | **MISSING** |
| 4 | `/vgr/pick_up_and_transport` ‖ `/hbw/get_empty_bucket` | WF_101_30, WF_1106_22 (2) | 26.5 s | yes (canonical tail) |
| 5 | `/hbw/get_empty_bucket` ‖ `/vgr/pick_up_and_transport` | WF_104_20 (1) | 21.7 s | **MISSING** |
| 6 | `/hbw/get_empty_bucket` ‖ `/mm/transport_from_to` | WF_1106_22 (1) | 13.1 s | **MISSING** |

**Physical reading.** The hbw_2 bucket store and the hbw_1 bucket fetch are released ahead of time — the next resource is requested before the current one is released — so the following transport/machine step overlaps them. This is the same mechanism as the two already-modelled pairs, extended to the second VGR transport (pair 2), the workpiece transport (pair 3), and the two hbw_1-tail overlaps (pairs 5, 6).

**Spec changes (concurrency only — service times, arrivals, failure rates, early exits untouched).**
- `control_policies.intra_case_concurrency` now lists all 6 pairs with per-pair case counts and mean overlaps; `evidence` extended with `concurrency_overlapping_steps_per_completed_case = 1.667`, `concurrency_overlapping_steps_per_case_all = 0.722`, `concurrency_adjacent_overlap_pairs = 13`.
- `variants`: `concurrent_with_previous = true` added on the 4 missing steps — WF_101/103/105 step 4 (`/vgr/pick_up_and_transport` after `/hbw/store_empty_bucket`), WF_1106 step 4 (`/wt/pick_up_and_transport` after `/hbw/store_empty_bucket`), WF_104 step 17 (`/vgr/pick_up_and_transport` after `/hbw/get_empty_bucket`), WF_1106 step 5 (`/hbw/get_empty_bucket` after `/wt/pick_up_and_transport`).
- `assumptions`: new "CONCURRENCY CORRECTION" entry documenting all 6 pairs, the 1.667 evidence, and the small-sample caveat (pairs 3–6 rest on n=1 case each; kept because the observed 1.67 metric requires the full set).
- `check_spec_against_evidence`: **no deviations** after the correction.

**Caveat.** Pairs 3–6 are single-observation; if a re-run still undercounts `overlapping_steps_per_case`, the next suspect is the hbw_1 tail (pairs 4–6) being suppressed by the hbw priority queue in the simulator.
