# Topology & Control-Logic Report — Fischertechnik Lab B (paper-swift-of-youth)

**Window:** 2021-06-30 15:24:34 → 17:03:37 UTC (T ≈ 5943.71 s)
**Data:** 461 instances, 38 cases, 20 activities, 15 resources (3-row-per-instance lifecycle layout: scheduled/start/complete)
**First activity:** `/hbw/unload` · **Terminal activity:** `/hbw/store`

---

## 1. Censoring & case completeness

| Metric | Value |
|---|---|
| Cases total | 38 |
| Complete (reach `/hbw/store`) | 14 |
| Left-censored (overlap window start) | 0 |
| Right-censored (cut at window end) | 0 |
| Incomplete interior (stop mid-process) | 24 |
| Initial WIP at window start | 0 |

- **No window-edge truncation.** All 38 cases start and end inside the window (edge tolerance 72.2 s). The 24 incomplete cases are **not** window artifacts — they stop mid-process well inside the window.
- **3 of the 24 are failure-terminated with no recovery** — `WF_102_16`, `WF_102_17`, `WF_104_9` each end on a `failure` state with no subsequent step. Per the context file these are truncation artifacts and are **excluded from routing / variant-mix / early-exit estimation** (recorded in `initial_state.excluded_from_estimation`).
- **The remaining 21 incomplete cases are genuine early exits** (scrap / abandonment) and are modelled as early exits per variant (Section 4).

## 2. Resources

15 concrete resources in 9 classes, all capacity 1:

| Class | Resources | Queue discipline | Evidence |
|---|---|---|---|
| hbw | hbw_1, hbw_2 | **priority** | FIFO rejected (50% vs case_age 98.5%) |
| vgr | vgr_1, vgr_2 | fifo | FIFO 100% (21 decisions) |
| ov | ov_1, ov_2 | fifo (default) | no contention observed |
| wt | wt_1, wt_2 | fifo (default) | no contention observed |
| mm | mm_1, mm_2 | fifo (default) | no contention observed |
| sm | sm_1, sm_2 | fifo (default) | no contention observed |
| dm | dm_2 | fifo (default) | no contention observed |
| hw | hw_1 | fifo (default) | no contention observed |
| pm | pm_1 | fifo (default) | no contention observed |

**hbw priority order** (learned, leave-one-out): `/hbw/store` → `/hbw/get_empty_bucket` → `/hbw/store_empty_bucket` → `/hbw/unload`. Dominant overtaking: `store_empty_bucket` chosen over waiting `unload` (110 occurrences).

## 3. Variant routing (complete cases)

Variant arrival mix (over 35 retained cases, failure-terminated excluded):

| Variant | Prob. | Main routing (activities) |
|---|---|---|
| WF_101 | 0.171 | unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → sort → vgr → human_review → get_empty_bucket → vgr → vgr → store |
| WF_102 | 0.086 | unload → vgr → store_empty_bucket → burn → wt → drill → sm_transport → lower → vgr → human_review → vgr → get_empty_bucket → vgr → store |
| WF_103 | 0.143 | unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → sm_transport → punch_recesses → vgr → human_review |
| WF_104 | 0.114 | unload → vgr → store_empty_bucket → burn → wt → mill → sort → vgr → vgr → wt → deburr → sm_transport → punch_gill → vgr → human_review → vgr → get_empty_bucket → vgr → store |
| WF_105 | 0.114 | unload → vgr → store_empty_bucket → vgr → burn → wt → deburr → sort → vgr → human_review → vgr → get_empty_bucket → vgr → store |
| WF_108 | 0.086 | unload → vgr → store_empty_bucket → burn → wt → drill → deburr → sort → vgr → vgr → human_review → get_empty_bucket → vgr → vgr → store |
| WF_109 | 0.114 | unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → sm_transport → punch_ribbing → vgr → human_review |
| WF_1106 | 0.057 | unload → vgr → store_empty_bucket → burn → wt → **mill** → sm_transport → cylindrical_drill → vgr → human_review → get_empty_bucket → vgr → vgr → store |
| WF_1106_b | 0.057 | same as WF_1106 but **transport_from_to** instead of mill |
| WF_1107 | 0.029 | unload → vgr → store_empty_bucket → vgr → burn → wt → **transport_from_to** → sm_transport → **punch_ribbing** → vgr → human_review → get_empty_bucket → vgr → vgr → store |
| WF_1107_b | 0.029 | same as WF_1107 but **mill** + **punch_recesses** |

**Alternative sub-types captured** (context file: capture ALL observed variants as separate sub-types):
- **WF_1106_b** — complete case uses `/mm/transport_from_to` instead of `/mm/mill` (1 case).
- **WF_1107_b** — complete case uses `/mm/mill` + `/pm/punch_recesses` instead of `/mm/transport_from_to` + `/pm/punch_ribbing` (1 case).
- Each sub-type carries 0.5 of the parent's probability.
- **WF_105** has no genuine alternative: its only "other sequence" is the logged order of the concurrent pair `/vgr` + `/hbw/get_empty_bucket` (same routing) → kept as a single variant.
- **WF_102 / WF_104** "other sequences" differ only by `/hbw/store_empty_bucket` presence, which is **failure-driven** (attempted, failed, case continued) — not a routing branch. `/hbw/store_empty_bucket` is kept at probability 1.0 (always attempted).

**Storage steps** `/hbw/get_empty_bucket → /hbw/store` are present in all complete cases (probability 1.0) and captured; they are conditional only in that early-exiting cases never reach them.

## 4. Early exits (genuine, failure-terminated excluded)

| Variant | Early-exit prob. | After step (n) | After activity |
|---|---|---|---|
| WF_101 | 0.667 | 12 (0.75), 15 (0.25) | human_review (0.75), vgr (0.25) |
| WF_102 | 0.333 | 10 (1.0) | human_review |
| WF_103 | 1.000 | 5 (0.2), 13 (0.8) | burn (0.2), human_review (0.8) |
| WF_104 | 0.500 | 4 (0.5), 14 (0.5) | burn (0.5), human_review (0.5) |
| WF_105 | 0.500 | 8 (1.0) | sort |
| WF_108 | 0.333 | 10 (1.0) | human_review |
| WF_109 | 1.000 | 13 (1.0) | human_review |
| WF_1106 / _b | 0.500 | 8 (0.5), 10 (0.5) | cylindrical_drill (0.5), human_review (0.5) |
| WF_1107 / _b | 0.000 | — | — |

> WF_102 (0.333) and WF_104 (0.500) are recomputed excluding the failure-terminated cases (tool's raw rates were 0.60 each over all 5 cases). WF_1106's early-exiting cases cannot be attributed to a sub-type, so the parent distribution is carried on both sub-types.

## 5. Control logic

### 5.1 Queue discipline
- **hbw = priority** (FIFO rejected: 50% agreement vs case_age 98.5% / activity_priority 97% over 66 decisions). Model with `simpy.PriorityResource`, order: store → get_empty_bucket → store_empty_bucket → unload.
- **vgr = FIFO** (100% over 21 decisions).
- All other classes: no contention observed → FIFO default.

### 5.2 Waiting-time decomposition (461 steps)
Overall: mean wait 41.0 s, p90 66.6 s; contention 29.5%, prioritization 22.6%, extraneous 47.9%.

| Class | n | mean wait (s) | p90 (s) | contention | prioritization | extraneous |
|---|---|---|---|---|---|---|
| hbw | 104 | 144.8 | 525.3 | 0.275 | 0.283 | 0.442 |
| vgr | 127 | 23.0 | 65.0 | 0.495 | 0.0 | 0.505 |
| ov | 47 | 5.0 | 6.3 | 0.0 | 0.0 | 1.0 |
| wt | 41 | 4.7 | 5.7 | 0.0 | 0.0 | 1.0 |
| mm | 54 | 4.9 | 5.9 | 0.0 | 0.0 | 1.0 |
| sm | 37 | 2.3 | 3.0 | 0.0 | 0.0 | 1.0 |
| hw | 30 | 2.9 | 4.7 | 0.0 | 0.0 | 1.0 |
| pm | 13 | 1.9 | 2.4 | 0.0 | 0.0 | 1.0 |
| dm | 8 | 2.3 | 2.8 | 0.0 | 0.0 | 1.0 |

- **hbw** is the dominant bottleneck: mean wait 144.8 s (p90 525.3 s), with a material **prioritization share (28.3%)** — consistent with the non-FIFO priority discipline. `/hbw/unload` alone has mean wait 385.6 s (p90 700 s).
- **vgr** waiting is pure FIFO contention (49.5%) + extraneous (50.5%); no overtaking.
- All other classes: waiting is entirely extraneous (hand-off/transport/release), no queueing.

### 5.3 Release control
- **Open release with bursty arrivals** (two-regime: short in-burst inter-arrivals, long gaps between bursts). No WIP cap and no completion-triggered release detected.

### 5.4 Intra-case concurrency
5 (previous, next) activity pairs overlap in a material share of cases — the next step's resource is requested before the previous step releases it:
- `/hbw/store_empty_bucket` → `/ov/burn`
- `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport`
- `/hbw/store_empty_bucket` → `/wt/pick_up_and_transport`
- `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport`
- `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket`

Modelled via `concurrent_with_previous` on the affected steps. Physically plausible: a follow-up step is prepared/transported while the previous one still runs.

### 5.5 Failure / rework
- **`/wt/pick_up_and_transport`** failures are modelled as **retry-on-same-resource with a delay** (observed: WF_104_8 two retries then success; WF_109_6 and WF_1107_7 one retry then success).
- **`/hbw/store_empty_bucket`** failures are **not retried** — the case continues without the step (observed WF_102_15, WF_104_8).
- Failure probabilities and retry delays are to be fitted in the service-time/failure phase, not here.

## 6. Initial state
- WIP at window start = 0 (no case overlaps the window start). Simulation starts empty.
- Excluded from estimation: `WF_102_16`, `WF_102_17`, `WF_104_9` (failure-terminated, no recovery).

## 7. Open questions
See QUESTIONS FOR USER in the accompanying message.
