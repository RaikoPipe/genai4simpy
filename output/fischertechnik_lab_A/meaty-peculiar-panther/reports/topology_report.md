# Topology & Control-Logic Report — Fischertechnik Lab A

**Observation window:** 2021-07-06 15:08:27.91 → 16:01:31.12 UTC (T ≈ 3183.2 s)
**Dataset:** 576 rows = 192 activity instances × 3 lifecycle transitions (scheduled→start→complete); 18 cases; 20 activities; 15 resources.
**First activity:** `/hbw/unload` · **Terminal activity:** `/hbw/store`

---

## 1. Resources

15 concrete resources, all capacity 1, grouped into 8 resource classes. Two physical lines (line 1 = `*_1`, line 2 = `*_2`) plus shared singletons.

| Resource | Class | Capacity | Role |
|---|---|---|---|
| `hbw_1` | hbw | 1 | Warehouse / bucket store (terminal `store`, `get_empty_bucket`) |
| `hbw_2` | hbw | 1 | Warehouse / bucket store (entry `unload`, `store_empty_bucket`) |
| `vgr_1` | vgr | 1 | Vertical guide rail — all transports **after** the first |
| `vgr_2` | vgr | 1 | Vertical guide rail — **first** transport of each case |
| `wt_1` / `wt_2` | wt | 1 | Workpiece transport (line 1 / line 2) |
| `mm_1` / `mm_2` | mm | 1 | Milling / drilling machine (line 1 / line 2) |
| `ov_1` / `ov_2` | ov | 1 | Oven — burn / temper (line 1 / line 2) |
| `sm_1` / `sm_2` | sm | 1 | Sorting machine — sort / transport (line 1 / line 2) |
| `pm_1` | pm | 1 | Punching machine (recesses / gill / ribbing) |
| `dm_2` | dm | 1 | Drilling machine (lower / cylindrical_drill) |
| `hw_1` | hw | 1 | Human review station |

**Role-based VGR assignment (binding context):** `vgr_2` performs the first transport of every case (`hbw_2 → first machine`); `vgr_1` performs all subsequent transports. Documented source-data exceptions are honored.

---

## 2. Variant Routing

9 variants, uniform mix **1/9 ≈ 0.1111** each (18 released cases, exactly 2 per variant). All variants share the canonical head (`/hbw/unload` → `vgr_2`) and the canonical warehouse-return tail (`/hbw/get_empty_bucket` → `vgr_1` → `/hbw/store`).

| Variant | Mix | n steps | Distinguishing body (between head and tail) |
|---|---|---|---|
| WF_101 | 0.1111 | 15 | burn→temper→mill→deburr→sort→human_review |
| WF_102 | 0.1111 | 13 | wt→drill→sm_transport→lower→human_review |
| WF_103 | 0.1111 | 16 | burn→temper→wt→mill→deburr→sm_transport→punch_recesses→human_review |
| WF_104 | 0.1111 | 18 | burn→wt→mill→sort→(vgr_2)→(vgr_1)→wt→deburr→sm_transport→punch_gill→human_review *(cross-line)* |
| WF_105 | 0.1111 | 13 | burn→wt→deburr→sort→human_review |
| WF_108 | 0.1111 | 15 | burn→wt→drill→deburr→sort→(vgr_2)→(vgr_1)→human_review |
| WF_109 | 0.1111 | 16 | burn→temper→wt→mill→deburr→sm_transport→punch_ribbing→human_review |
| WF_1106 | 0.1111 | 14 | burn→wt→get_empty_bucket→mm_transport→sm_transport→cylindrical_drill→human_review |
| WF_1107 | 0.1111 | 15 | burn→wt→drill→sm_transport→punch_ribbing→human_review |

**Routing notes**
- **WF_104 cross-line routing** is intentional (two-stage design): line-2 burn/mill/sort, then line-1 deburr/transport/punch_gill. Cross-line routing is allowed for WF_104 only (binding context).
- **WF_1106** is the only variant that calls `/hbw/get_empty_bucket` *mid-process* (after burn/wt) in addition to the terminal one.
- **Sorting ejection position** is modelled stochastic, uniform over {1,2,3} (binding context).
- **Failures (HTTP 418/401)** are modelled retryable: the operation retries and eventually succeeds; the workpiece continues (binding context).

---

## 3. Censoring Summary

| Category | Count | Cases |
|---|---|---|
| Complete (end at `/hbw/store`) | 3 | WF_101_30, WF_102_31, WF_1106_22 |
| Right-censored (cut by window end) | 3 | WF_104_21, WF_108_18, WF_109_16 |
| Incomplete-interior (end inside window, no terminal) | 12 | WF_101_31, WF_102_32, WF_103_29, WF_103_30, WF_104_20, WF_105_21, WF_105_22, WF_108_17, WF_109_15, WF_1106_21, WF_1107_16, WF_1107_17 |
| Left-censored | 0 | — |
| Initial WIP at window start | 0 | — |

**Reconciliation (binding context):** The tool flags 12 cases as "incomplete-interior" (potential early exits). Per the binding context, the warehouse-return tail is **canonical** for every variant, so a missing tail is **time-window truncation, not optionality** — these are *not* modelled as early exits (`early_exit_probability = 0` for all variants). The 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are excluded from **routing inference only** and retained for service-time / arrival estimation.

**Consequence:** only 3/18 cases are complete, so per-variant routing from complete cases is thin. The full routing for the 6 variants with no complete case was reconstructed from the longest non-excluded case trace of each variant plus the canonical tail (and the `/hbw/unload` head for WF_104).

---

## 4. Control-Logic Findings

### 4.1 Queue discipline (`test_dispatching_rules`)
| Class | Best rule | FIFO agreement | Verdict |
|---|---|---|---|
| `hbw` | **activity_priority** | **56%** (rejected) | Priority order: `/hbw/store` > `/hbw/store_empty_bucket` > `/hbw/get_empty_bucket` > `/hbw/unload` |
| `vgr` | **FIFO** | **100%** | FIFO |

The `hbw` queue is **not FIFO** — a high-priority terminal `store` overtakes earlier-enabled `unload`/`get_empty_bucket` requests. Modelled with `simpy.PriorityResource`.

### 4.2 Waiting-time decomposition (`decompose_waiting_times`)
- **64% of all waiting is "extraneous"** (resource idle while the case waited) — hand-off / transport / release delay, not queueing.
- Dominated by `hbw` (mean 289 s, p90 924 s) and `vgr` (contention 46%).
- **Prioritization (overtaking)** explains a material share at `hbw`, consistent with the activity-priority discipline above.

### 4.3 Release control (`detect_release_control`)
- **Verdict: open (bursty releases).** No WIP cap, no completion-triggered release.
- 7 bursts, mean burst size 2.6; gap IAT mean ≈ 377 s, burst IAT mean ≈ 1.6 s.

### 4.4 Intra-case concurrency (`detect_intra_case_concurrency`)
Two material overlap pairs (modelled as concurrent, not a strictly sequential chain):
- `/hbw/store_empty_bucket` → `/ov/burn` (4 cases, mean overlap 38.7 s)
- `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` (3 cases, mean overlap 35.1 s)

Physically plausible: the empty-bucket return to the warehouse runs while the next processing step is being set up.

---

## 5. Spec Sections Written

- `window` — t0, horizon 3183.2 s, first `/hbw/unload`, terminal `/hbw/store`.
- `resources` — 15 resources, capacity 1, 8 classes.
- `variants` — 9 variants, uniform 1/9, full routing incl. canonical tail, concurrency flags, no early exits.
- `control_policies` — hbw priority (order above), vgr FIFO, open bursty release, 2 concurrency pairs, evidence numbers.
- `initial_state` — `excluded_from_estimation` = the 4 incomplete cases; `wip_at_start = 0`.
- `assumptions` — 12 modelling assumptions (canonical tail, WF_104 cross-line, VGR roles, stochastic ejection, retryable failures, 4-case exclusion, uniform mix, open release, hbw priority, concurrency, extraneous waiting, WF_104 head inference).

**Deviations vs. deterministic evidence:** the only remaining deviations are the early-exit ones (spec models 0 early exits; the tool detected mid-process stops). All are justified by the binding context (canonical tail = truncation) and logged.

---

## QUESTIONS FOR USER

*(Autonomous mode — each answered from data evidence / binding context; logged for review.)*

1. **Are the 12 "incomplete-interior" cases early exits (scrap/abandonment) or window truncation?**
   → **Answer: truncation.** The binding context makes the warehouse-return tail canonical for every variant, so a missing tail is truncation, not optionality. Modelled with `early_exit_probability = 0` for all variants.

2. **Should the 4 incomplete cases be excluded from routing inference only, or from all estimation?**
   → **Answer: routing inference only.** Per the binding context they are retained for service-time and arrival estimation. `initial_state.excluded_from_estimation` lists all 4.

3. **Is the variant mix uniform (1/9) or should it reflect the tool's `share_of_released` (which excluded the 3 right-censored cases)?**
   → **Answer: uniform 1/9.** The variant mix is an arrival-mix (non-routing) estimate; the binding context retains the incomplete cases for non-routing estimation. All 18 cases are exactly 2 per variant → 1/9 each.

4. **Is WF_104's missing `/hbw/unload` head (case WF_104_20 flagged `missing_first_activity`) a real routing difference or left-truncation?**
   → **Answer: left-truncation.** The context makes only the *tail* canonical, but all 8 other variants and the system-level inferred first activity start with `/hbw/unload`, so WF_104's missing head is treated as the case being released at/just before window start. `/hbw/unload` is included as WF_104's first step.

5. **Is the `hbw` queue truly priority (not FIFO)?**
   → **Answer: yes, activity priority.** FIFO agreement is only 56% vs 97% for the learned activity-priority rule (`store > store_empty_bucket > get_empty_bucket > unload`). Modelled with `simpy.PriorityResource`.

6. **Is release open, WIP-capped, or completion-triggered?**
   → **Answer: open (bursty).** No WIP cap and no completion-trigger detected; 7 bursts (mean size 2.6), gap IAT ≈ 377 s, burst IAT ≈ 1.6 s.

7. **Are the 8 failure events (418/401) terminal or retryable?**
   → **Answer: retryable.** Per the binding context the operation retries and eventually succeeds; the workpiece continues.
