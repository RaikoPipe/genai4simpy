# Topology Report — Fischertechnik Lab B (event log)

Phase 2 (topology & control logic) is complete. All findings below are backed by the deterministic discovery tools; the typed spec (`reports/simulation_spec.json`) is the single source of truth for numbers. Zero deviations from evidence remain; all open questions were answered by the user and the decisions are recorded in the spec `assumptions`.

## 1. Observation window & censoring

| Item | Value |
|---|---|
| Window start (t0) | 2021-06-30T15:24:34.013477+00:00 |
| Horizon | 5943.71 s (~99 min) |
| First activity (case start) | `/hbw/unload` |
| Terminal activity (case completion) | `/hbw/store` |
| Cases in window | 38 |
| Left-censored (started before window) | 0 — initial WIP = 0 |
| Right-censored (cut by window end) | excluded from routing/variant-mix estimation by the tools |
| Early exits (stop mid-process inside window) | 24 non-complete cases — **not** truncation; modeled as early exits |

The first 4 cases are released in a burst at t0, consistent with the bursty release pattern (Section 4).

## 2. Resources

15 concrete resources, all capacity 1, in 9 resource classes:

| Class | Resources | Queue discipline |
|---|---|---|
| hbw | hbw_1, hbw_2 | **priority** (see Section 4) |
| vgr | vgr_1, vgr_2 | FIFO |
| ov | ov_1, ov_2 | FIFO (no mixed-activity decision points) |
| wt | wt_1, wt_2 | FIFO (no mixed-activity decision points) |
| mm | mm_1, mm_2 | FIFO (no mixed-activity decision points) |
| sm | sm_1, sm_2 | FIFO (no mixed-activity decision points) |
| dm | dm_2 | FIFO (single resource) |
| pm | pm_1 | FIFO (single resource) |
| hw | hw_1 | FIFO (single resource) |

Routing to concrete machines is **deterministic per (variant, activity, step position)** — not a random choice. Verified counts: `/hbw/unload` 38/38 on hbw_2; `/hbw/get_empty_bucket` 15/15 on hbw_1; `/hbw/store` 14/14 on hbw_1; `/hbw/store_empty_bucket` 36/37 on hbw_2 (single outlier WF_102_14 on hbw_1 — treated as noise per user decision, deterministic hbw_2 kept).

The only non-trivial machine rule is for `/vgr/pick_up_and_transport`: the first pick after `/hbw/unload` always uses vgr_2 (36/36); a pick immediately followed by another `/vgr/pick_up_and_transport` uses vgr_2 (6/6); all other picks use vgr_1. This is encoded per step in the variant sequences.

## 3. Variants & routing

Variant mix (share of released cases, complete cases only):

| Variant | Probability | Steps | Early-exit probability | Early exit after |
|---|---|---|---|---|
| WF_101 | 0.1579 | 16 | 0.667 | step 12 (75%), step 15 (25%) |
| WF_102 | 0.1316 | 13 | 0.600 | step 0 (33.3%), step 8 (33.3%), step 10 (33.3%) |
| WF_103 | 0.1316 | 13 | 1.000 | step 5 (20%), step 13 (80%) |
| WF_104 | 0.1316 | 19 | 0.600 | step 0 (33.3%), step 4 (33.3%), step 14 (33.3%) |
| WF_105 | 0.1053 | 14 | 0.500 | step 8 (100%) |
| WF_108 | 0.0789 | 15 | 0.333 | step 10 (100%) |
| WF_109 | 0.1053 | 13 | 1.000 | step 13 (100%) |
| WF_1106 | 0.1053 | 14 | 0.500 | step 8 (50%), step 10 (50%) |
| WF_1107 | 0.0526 | 15 | 0.000 | — |

Common structure: every variant starts `/hbw/unload` (hbw_2) → `/vgr/pick_up_and_transport` (vgr_2), then diverges into variant-specific machining (ov burn/temper, wt, mm mill/drill/deburr, sm, pm, dm), passes `/hw/human_review` (hw_1), and — for completing cases — ends with the bucket-return chain `/hbw/get_empty_bucket` (hbw_1) → `/vgr/pick_up_and_transport` (vgr_1) → `/hbw/store` (hbw_1). Full per-step resource assignments are in the spec `variants` section.

Early exits (user-confirmed interpretation):
- **Success-stops**: 15 of 24 non-complete cases stop after `/hw/human_review` — the human takes the part away, skipping bucket return + `/hbw/store`. Modeled as early exits.
- **Failure-stops**: cases stop after failed `/hbw/unload` or `/vgr/pick_up_and_transport` (see Section 4, retries).
- WF_103 and WF_109 have early_exit_probability = 1.0 because no case of these variants completed within the window.
- Small-sample caveat: per-variant early-exit probabilities come from n = 2–6 cases; accepted as-is, no regularization (user decision).

## 4. Control logic

### 4.1 Queue discipline
- **hbw = priority.** FIFO rejected (50% agreement); best rule `case_age` 98.5%, equivalent `activity_priority` 97%. Learned priority order (user-confirmed as the dispatching rule):
  `/hbw/store` > `/hbw/get_empty_bucket` > `/hbw/store_empty_bucket` > `/hbw/unload`
  i.e. bucket-return steps are served ahead of new unloads.
- **vgr = FIFO** (100% agreement over 21 decision points).
- All other resource classes have no mixed-activity decision points → FIFO default.

### 4.2 Release process
**Open system with bursty arrivals** (user-confirmed: open, no WIP cap, use observed burst/gap statistics):
- 38 releases in **14 bursts**; mean burst size 2.7, max 9.
- Burst IAT mean 2.4 s; gap IAT mean 394.7 s.
- No WIP cap or completion-triggered release detected (WIP at release mean 5.0, max 8; max WIP 9).

### 4.3 Intra-case concurrency
The step after `/hbw/store_empty_bucket` is requested before it completes (physically: the next operation is prepared while the bucket is still being stowed):
- `/hbw/store_empty_bucket` → `/ov/burn`: overlap in 12 cases
- `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport`: overlap in 11 cases

Both pairs are modeled with `concurrent_with_previous: true` on the following step. Smaller overlaps (get_empty_bucket→vgr 6, vgr→get_empty_bucket 5, store_empty_bucket→wt 3) are below the 20% threshold and not modeled.

### 4.4 Retries & failures (user-confirmed selective retry)
9 failed operations total: 7× HTTP 418 (precondition not met), 2× HTTP 401 (workpiece not in HBW).
- **Retried**: only `/wt/pick_up_and_transport` 418s — 4 retries across 3 cases, after 12–72 s (observed gaps 11.9–71.8 s) on the same resource.
- **Not retried**: 401s and all other 418s → case abandonment (early exit).
- Observed exception: WF_102_15 skipped a failed `/hbw/store_empty_bucket` and still completed; modeled per the user's abandonment rule.

## 5. Initial state
- WIP at window start = 0; no cases in progress; no cases excluded from estimation (no left-censored cases).

## 6. Assumptions & decisions (recorded in spec `assumptions`)
1. Deterministic dual-resource routing per (variant, activity, step position); WF_102_14 hbw_1 outlier treated as noise.
2. vgr machine rule (first pick / double-pick → vgr_2, else vgr_1) encoded per step.
3. Early-exit probabilities accepted as-is despite small samples (n = 2–6 per variant).
4. Post-`/hw/human_review` stops = human takes the part away → early exit.
5. Selective retry: only `/wt/pick_up_and_transport` 418s retried (12–72 s, same resource); 401s and other 418s → abandonment.
6. Open bursty release (14 bursts; burst size mean 2.7 / max 9; burst IAT 2.4 s; gap IAT 394.7 s); no WIP cap.
7. hbw priority order `/hbw/store` > `/hbw/get_empty_bucket` > `/hbw/store_empty_bucket` > `/hbw/unload`; vgr FIFO; all other classes FIFO.
8. Concurrency only for the two `/hbw/store_empty_bucket` successor pairs.
9. Initial WIP = 0.
10. Service times / queueing delays are **not** fitted in this phase (topology only); `planned_operation_time` is nominal, not observed.

## 7. Open questions
None outstanding — all questions from Phase 2 were answered by the user (early-exit interpretation, small-sample probabilities, hbw priority order, release process, WF_102_14 outlier, retry policy).
