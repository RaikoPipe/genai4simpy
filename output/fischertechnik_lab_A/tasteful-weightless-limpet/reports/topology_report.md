# Topology & Control-Logic Report — Fischertechnik Lab A

**Dataset:** 576 rows = 192 activity instances × 3 lifecycle rows (scheduled/start/complete) · 18 cases · 9 variants · 20 activities · 15 resources · 184 success / 8 failure.
**Window:** t0 = 2021-07-06T15:08:27.914751Z, horizon = 3183.2 s (≈ 53 min).
**First activity:** `/hbw/unload` · **Terminal activity:** `/hbw/store`.

---

## 1. Resources

15 concrete machines, all capacity 1 (single-operation-at-a-time; no parallel service observed on any machine). Suffix `_1`/`_2` = shop floor.

| Resource | Class | Capacity | Instances (rows) | Role |
|---|---|---|---|---|
| vgr_1 | vgr | 1 | 111 | vertical gripper / pick-up & transport (floor 1) |
| vgr_2 | vgr | 1 | 54 | vertical gripper / pick-up & transport (floor 2) |
| hbw_1 | hbw | 1 | 42 | horizontal bucket workpiece (floor 1) |
| hbw_2 | hbw | 1 | 96 | horizontal bucket workpiece (floor 2) |
| hw_1 | hw | 1 | 42 | human workstation / review |
| mm_1 | mm | 1 | 42 | milling machine (floor 1) |
| mm_2 | mm | 1 | 21 | milling machine (floor 2) |
| ov_1 | ov | 1 | 39 | oven (floor 1) |
| ov_2 | ov | 1 | 15 | oven (floor 2) |
| sm_1 | sm | 1 | 27 | sorting machine (floor 1) |
| sm_2 | sm | 1 | 18 | sorting machine (floor 2) |
| wt_1 | wt | 1 | 24 | workpiece transport (floor 1) |
| wt_2 | wt | 1 | 18 | workpiece transport (floor 2) |
| pm_1 | pm | 1 | 15 | punching machine (floor 1) |
| dm_2 | dm | 1 | 12 | drilling machine (floor 2) |

> Note: `pm` and `dm` appear only on floor 1 / floor 2 respectively (no `pm_2`, no `dm_1` in the log).

---

## 2. Variant Routing

9 variants. `share_of_released` from 15 non-censored cases. Main sequence from **complete cases** where available; otherwise the longest observed **partial** sequence (flagged). Per-step resources are deterministic (observed 100% share).

| Variant | Share | Cases | Completed | Main seq. length | Early-exit prob. | Early-exit after (steps) |
|---|---|---|---|---|---|---|
| WF_101 | 0.1333 | 2 | 1 | 15 | 0.5 | 12 (after `/hw/human_review`) |
| WF_102 | 0.1333 | 2 | 1 | 13 | 0.5 | 10 (after `/hw/human_review`) |
| WF_103 | 0.1333 | 2 | 0 | 14 (partial) | 1.0 | 13 (0.5), 14 (0.5) |
| WF_104 | 0.0667 | 1 | 0 | 15 (partial) | 1.0 | 15 |
| WF_105 | 0.1333 | 2 | 0 | 12 (partial) | 1.0 | 9 (0.5), 12 (0.5) |
| WF_108 | 0.0667 | 1 | 0 | 13 (partial) | 1.0 | 13 |
| WF_109 | 0.0667 | 1 | 0 | 14 (partial) | 1.0 | 14 |
| WF_1106 | 0.1333 | 2 | 1 | 14 | 0.5 | 9 |
| WF_1107 | 0.1333 | 2 | 0 | 13 (partial) | 1.0 | 3 (0.5), 13 (0.5) |

**Routing structure (common skeleton).** All variants share a common backbone:
`/hbw/unload → /vgr/pick_up_and_transport → [variant-specific machining] → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store`.
Variant-specific machining differs:
- **WF_101:** burn → temper → mill → deburr → sort (floor-1 machines).
- **WF_102:** drill → transport → lower → (floor-2 machines).
- **WF_103:** burn → temper → transport → mill → deburr → transport → punch_recesses.
- **WF_104:** starts at `/vgr/pick_up_and_transport` (no `/hbw/unload`); burn → transport → mill → sort → deburr → transport → punch_gill.
- **WF_105:** burn → transport → deburr → sort.
- **WF_108:** burn → transport → drill → deburr → sort.
- **WF_109:** burn → temper → transport → mill → deburr → transport → punch_ribbing.
- **WF_1106:** burn → transport → get_empty_bucket → transport_from_to → transport → cylindrical_drill.
- **WF_1107:** burn → transport → drill → transport → punch_ribbing.

**Early exits** are real mid-process abandonment/scrap (cases end well inside the window, not truncation). Most common exit points: after `/hw/human_review` (WF_101, WF_102), after `/hbw/get_empty_bucket` (WF_103, WF_108, WF_109, WF_1107), and after a failed `/vgr/pick_up_and_transport` (WF_104, WF_105, WF_1106).

> **Low-confidence flag:** only 3 of 18 cases are complete (WF_101, WF_102, WF_1106). Per-variant routing for the 6 variants with no complete case is estimated from the longest partial sequence and is low-confidence.

---

## 3. Censoring Summary

| Category | Count | Cases |
|---|---|---|
| Complete | 3 | WF_101_30, WF_102_31, WF_1106_22 |
| Right-censored (cut by window end) | 3 | WF_104_21, WF_108_18, WF_109_16 |
| Incomplete-interior (early exit, NOT truncation) | 12 | WF_101_31, WF_102_32, WF_103_29, WF_103_30, WF_104_20, WF_105_21, WF_105_22, WF_108_17, WF_109_15, WF_1106_21, WF_1107_16, WF_1107_17 |
| Left-censored | 0 | — |
| Initial WIP at window start | 0 | — |

- **Right-censored** cases end ≤ 43 s before the window end and are **excluded** from routing / variant-mix estimation.
- **Incomplete-interior** cases end 175–2590 s before the window end → these are **early exits** (scrap/abandonment), modelled as such, not as truncation.
- **Initial WIP = 0** → simulation starts empty; no in-progress cases to seed.
- Variant mix (all 18 cases): uniform 0.111 per variant. From complete cases only: WF_101 / WF_102 / WF_1106 = 0.333 each.

---

## 4. Control-Logic Findings

### 4.1 Queue discipline (per resource class)

| Class | Decision points | FIFO | LIFO | case_age | most_progressed | activity_priority | Best | FIFO rejected? |
|---|---|---|---|---|---|---|---|---|
| **hbw** | 34 | 0.559 | 0.441 | 0.824 | 0.583 | **0.971** | activity_priority | **Yes** |
| **vgr** | 10 | **1.0** | 0.0 | 0.7 | 0.6 | 1.0 | FIFO | No |

- **hbw → priority queue.** Learned activity priority (leave-one-out, 97.1% agreement):
  `/hbw/store` > `/hbw/store_empty_bucket` > `/hbw/get_empty_bucket` > `/hbw/unload`.
  Dominant overtake: `/hbw/store_empty_bucket` chosen over waiting `/hbw/unload` (55×). Model with `simpy.PriorityResource`.
- **vgr → FIFO** (100% over 10 decisions).
- Other classes (mm, ov, sm, wt, hw, pm, dm) have **no mixed-activity decision points** → untested, assumed FIFO.

### 4.2 Waiting-time decomposition (enabled → start)

Overall: mean wait 79.1 s, p90 139.4 s; share contention 0.202, prioritization 0.154, extraneous 0.644.

| Class | n | mean wait (s) | p90 (s) | contention | prioritization | extraneous |
|---|---|---|---|---|---|---|
| **hbw** | 46 | **289.0** | **923.6** | 0.181 | 0.176 | 0.643 |
| **vgr** | 55 | 26.4 | 78.7 | **0.456** | 0.0 | 0.544 |
| mm | 21 | 6.2 | 8.9 | 0.0 | 0.0 | 1.0 |
| ov | 18 | 6.2 | 9.5 | 0.0 | 0.0 | 1.0 |
| wt | 14 | 5.5 | 6.8 | 0.0 | 0.0 | 1.0 |
| hw | 14 | 3.9 | 7.5 | 0.0 | 0.0 | 1.0 |
| pm | 5 | 3.2 | 4.7 | 0.0 | 0.0 | 1.0 |
| sm | 15 | 2.7 | 3.0 | 0.0 | 0.0 | 1.0 |
| dm | 4 | 4.1 | 5.4 | 0.0 | 0.0 | 1.0 |

- **hbw is the bottleneck** (mean 289 s, p90 924 s). 64% of its waiting is *extraneous* (resource idle while the case waits → hand-off/transport/release delay, not queueing).
- **vgr** has the highest *contention* share (45.6%) → genuine FIFO queueing on the grippers.
- All other classes: ~100% extraneous → negligible queueing; delay is hand-off/transport, not resource contention.

### 4.3 Release control

- **Verdict: open (bursty releases).** No WIP cap, no completion-triggered release.
- 18 releases; max WIP 12, time-avg WIP 7.09 (4.1% of time at max).
- WIP at release: mean 5.5, std 2.995, min 0, max 11.
- **Two-regime arrivals:** 7 bursts (sizes 8, 1, 1, 2, 2, 3, 1; mean 2.57). Burst IAT mean 1.59 s (median 0.91 s); gap IAT mean 377.46 s (median 299.4 s). Gap-to-burst ratio 237.5.
- Completion-triggered release: 0% within 5 s / 0% within 30 s (lift 0.0) → **not** completion-triggered.
- **Model:** open arrival stream with a burst/gap process (gap_iat between bursts, burst_size arrivals per burst spaced by burst_iat). Do **not** use the mixed mean IAT.

### 4.4 Intra-case concurrency

- 50% of cases have overlapping steps; 6.8% of steps overlap; 0.722 overlapping steps/case (all cases), 1.667 (completed cases). Material → model as concurrent, not a strictly sequential chain.
- Top overlapping (previous → next) pairs:

| Previous | Next | Count | Mean overlap (s) |
|---|---|---|---|
| `/hbw/store_empty_bucket` | `/ov/burn` | 4 | 38.7 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 3 | 35.1 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 2 | 26.5 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 1 | 27.4 |
| `/hbw/get_empty_bucket` | `/mm/transport_from_to` | 1 | 31.2 |
| `/hbw/store_empty_bucket` | `/wt/pick_up_and_transport` | 1 | 30.1 |
| `/wt/pick_up_and_transport` | `/hbw/get_empty_bucket` | 1 | 4.6 |

- **Modelled concurrent pairs** (count ≥ 2 of 18 cases): `store_empty_bucket → ov/burn`, `store_empty_bucket → vgr/pick_up_and_transport`, `vgr/pick_up_and_transport → hbw/get_empty_bucket`. Physically plausible: the next resource is requested while the previous machine still works.

### 4.5 Failure & retry behaviour

- **8 failures:** 7× HTTP 418 (precondition not met), 1× HTTP 401 (not authorised).
- **No retries observed:** 0 same-activity re-instances after any failure. After a failure the case either **proceeds to the next step** (failed operation skipped) or **terminates**.
- Failure locations: `/vgr/pick_up_and_transport` (5×, all 418), `/hbw/store_empty_bucket` (2×, 418), `/hbw/unload` (1×, 401).
- **Model:** `retry_on_failure = false`. Failed operations are not re-attempted.

---

## 5. Modelling Assumptions (recorded in spec `assumptions`)

1. All 15 machines capacity 1 (no parallel service on one machine).
2. Per-step resource assignment deterministic (observed 100% share per step).
3. Variants with no complete case use the longest partial sequence as main routing; the terminal tail (`get_empty_bucket → vgr → store`) may be missing from partial sequences.
4. Early-exit probabilities estimated from 1–2 cases/variant → low-confidence; represent real abandonment/scrap, not truncation.
5. No retry behaviour (failed ops skipped or case terminates).
6. WF_104 routing starts at `/vgr/pick_up_and_transport` (no `/hbw/unload`) — variant-specific, not left-censoring (first event at t=640 s, inside window).
7. Release open + bursty (7 bursts; burst IAT 1.59 s, gap IAT 377.46 s); no WIP cap, no completion trigger.
8. Queue discipline FIFO by default except hbw (priority) and vgr (FIFO confirmed); untested classes assumed FIFO.
9. 3 right-censored cases excluded from routing/variant-mix; initial WIP = 0.

---

## 6. Open Questions

1. **Thin complete-case base (3/18).** Per-variant routing for 6 variants rests on partial sequences. Is the common terminal tail (`/hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store`) always present for those variants, or do some genuinely stop earlier?
2. **Early-exit semantics.** The 12 interior cases stop mid-process. Are these scrap/abandonment (model as early exit) or missing/lost data? This changes whether `early_exit_probability` is a real process parameter.
3. **hbw priority rule.** The learned priority (`store > store_empty_bucket > get_empty_bucket > unload`) is data-driven (97%). Is this an intentional dispatching policy, or an artefact of the small sample (34 decisions)?
4. **Bursty release.** Arrivals come in 7 bursts with long gaps (mean 377 s). Is this a deliberate batch-release schedule, or an artefact of the short 53-min window? A longer window would confirm the gap process.
5. **Failure handling.** Failed operations are never retried. Is "skip and continue" the intended behaviour, or should failures trigger a retry/exception path?
