# Topology Report — fischertechnik_lab_C

**Phase 2 — Topology & Control-Logic Discovery (final, persisted)**
All findings below are confirmed by user decisions (see "Confirmed Decisions"); the spec sections `window`, `resources`, `variants`, `control_policies`, `initial_state`, `assumptions` are written and validated with **zero deviations** (`check_spec_against_evidence`).

## 1. Observation Window

| Item | Value |
|---|---|
| t0 | 2021-07-01T18:48:23.227456+00:00 |
| Horizon | 5461.506544 s (~91 min) |
| First activity (case start) | `/hbw/unload` |
| Terminal activity (case completion) | `/hbw/store` |
| Cases in window | 37 |

## 2. Censoring Summary

- **Initial WIP = 0** — no left-censored cases; the simulation starts empty.
- **No right-censored cases** — no case is cut by the window end; nothing is excluded from estimation (`excluded_from_estimation` is empty).
- **24/37 cases (65%) end without the terminal activity `/hbw/store`** — these are **genuine early exits (scrap/abandonment)**, not window truncation: every one has its last row `complete` with no pending `scheduled` row, and a median gap of 2564 s (max 4839 s) to the window end, versus a typical within-case next-step scheduling latency of 0.02 s (p90 6.1 s).
- **Failure behaviour:** 5 failed instances (3× HTTP 418 on `/vgr/pick_up_and_transport` at vgr_1, 2× HTTP 401 on `/hbw/unload` at hbw_2) are each the **last activity of their case**; no case has a later instance of the same activity → **no retries exist in the data**. Failures are modelled as case termination (early exit at the failed step).

## 3. Resources (15, all capacity 1)

Max concurrent service on any resource = 1 (verified).

| Resource | Class | Capacity | Queue discipline |
|---|---|---|---|
| dm_2 | dm | 1 | FIFO (default) |
| hbw_1 | hbw | 1 | **Priority** (see §5.1) |
| hbw_2 | hbw | 1 | **Priority** (see §5.1) |
| hw_1 | hw | 1 | FIFO (default) |
| mm_1 | mm | 1 | FIFO (default) |
| mm_2 | mm | 1 | FIFO (default) |
| ov_1 | ov | 1 | FIFO (default) |
| ov_2 | ov | 1 | FIFO (default) |
| pm_1 | pm | 1 | FIFO (default) |
| sm_1 | sm | 1 | FIFO (default) |
| sm_2 | sm | 1 | FIFO (default) |
| vgr_1 | vgr | 1 | FIFO (100% agreement, 15 decision points) |
| vgr_2 | vgr | 1 | FIFO (100% agreement, 15 decision points) |
| wt_1 | wt | 1 | FIFO (default) |
| wt_2 | wt | 1 | FIFO (default) |

Note: `dm_1` does not appear in the data; the drilling machine is `dm_2` only (column-mapping report's "dm_1/2" corrected to dm_2).

## 4. Variant Routings (9 variants)

Variant mix (share of released cases, complete cases only) and main step sequences. All variants start with `/hbw/unload` (hbw_2) → `/vgr/pick_up_and_transport` (vgr_2) → `/hbw/store_empty_bucket` (hbw_2) and end with `/hbw/store` (hbw_1) on complete cases.

| Variant | P(variant) | Steps | Main sequence (activities) | Early exit P | Exit points (after step n / after activity) |
|---|---|---|---|---|---|
| WF_101 | 0.1081 | 16 | unload → vgr → store_empty_bucket → vgr → ov/burn → ov/temper → wt → mm/mill → mm/deburr → sm/sort → vgr → hw/human_review → hbw/get_empty_bucket → vgr → vgr → hbw/store | 0.5 | after 0 steps (1.0); after /hbw/unload (1.0) |
| WF_102 | 0.1351 | 14 | unload → vgr → store_empty_bucket → ov/burn → wt → mm/drill → sm/transport → dm/lower → vgr → hw/human_review → hbw/get_empty_bucket → vgr → vgr → hbw/store | 0.6 | after 6 (0.333), 8 (0.333), 12 (0.333); after /vgr/pick_up_and_transport (0.667), /mm/drill (0.333) |
| WF_103 | 0.1351 | 17 | unload → vgr → store_empty_bucket → vgr → ov/burn → ov/temper → wt → mm/mill → mm/deburr → sm/transport → pm/punch_recesses → vgr → hw/human_review → hbw/get_empty_bucket → vgr → vgr → hbw/store | 0.6 | after 3 (0.333), 4 (0.333), 12 (0.333); after /hw/human_review (0.333), /vgr/pick_up_and_transport (0.333) |
| WF_104 | 0.0811 | 23 | unload → vgr → store_empty_bucket → ov/burn → wt → sm/sort → vgr → vgr → wt → mm/deburr → sm/transport → pm/punch_gill → vgr → hw/human_review → vgr → store_empty_bucket → ov/burn → wt → mm/mill → sm/sort → vgr → vgr → vgr | 1.0 | after 6 (0.333), 15 (0.333), 23 (0.333); after /vgr/pick_up_and_transport (0.333), /sm/sort (0.333) |
| WF_105 | 0.1081 | 14 | unload → vgr → store_empty_bucket → vgr → ov/burn → wt → mm/deburr → sm/sort → vgr → hw/human_review → vgr → hbw/get_empty_bucket → vgr → hbw/store | 0.5 | after 8 (1.0); after /sm/sort (1.0) |
| WF_108 | 0.0811 | 15 | unload → vgr → store_empty_bucket → ov/burn → wt → mm/drill → mm/deburr → sm/sort → vgr → vgr → hw/human_review → vgr → hbw/get_empty_bucket → vgr → hbw/store | 0.667 | after 7 (0.5), 9 (0.5); after /vgr/pick_up_and_transport (0.5), /sm/sort (0.5) |
| WF_109 | 0.0811 | 17 | unload → vgr → store_empty_bucket → vgr → ov/burn → ov/temper → wt → mm/mill → mm/deburr → sm/transport → pm/punch_ribbing → vgr → hw/human_review → hbw/get_empty_bucket → vgr → vgr → hbw/store | 0.333 | after 8 (1.0); after /mm/deburr (1.0) |
| WF_1106 | 0.1622 | 14 | unload → vgr → store_empty_bucket → ov/burn → wt → mm/transport_from_to → sm/transport → dm/drill → vgr → hw/human_review → vgr → hbw/get_empty_bucket → vgr → hbw/store | 0.833 | after 7 (0.4), 8 (0.6); after /dm/drill (0.6), /dm/cylindrical_drill (0.4) |
| WF_1107 | 0.1081 | 14 | unload → vgr → store_empty_bucket → vgr → ov/burn → mm/transport_from_to → sm/transport → pm/punch_gill → vgr → hw/human_review → hbw/get_empty_bucket → vgr → vgr → hbw/store | 0.75 | after 1 (0.333), 3 (0.333), 8 (0.333); after /pm/punch_gill (0.333), /vgr/pick_up_and_transport (0.333), /hbw/unload (0.333) |

(Step names abbreviated: vgr = /vgr/pick_up_and_transport, wt = /wt/pick_up_and_transport, unload = /hbw/unload, store_empty_bucket = /hbw/store_empty_bucket, get_empty_bucket = /hbw/get_empty_bucket, store = /hbw/store.)

**Resource selection** is deterministic per variant/step except two steps with observed probabilistic choice:
- WF_102 step 2 `/vgr/pick_up_and_transport`: vgr_2 0.6 / vgr_1 0.4
- WF_104 step 7 `/vgr/pick_up_and_transport`: vgr_1 0.5 / vgr_2 0.5

**WF_104 assumption (confirmed by user):** WF_104 has **no complete case** in the window. Its route is modelled as the **longest observed partial sequence (23 steps)** with `early_exit_probability = 1.0`; the true full route of WF_104 is unknown. This assumption is recorded in the spec `assumptions`.

## 5. Control-Logic Findings

### 5.1 Queue discipline — hbw is a priority queue (CONFIRMED)

- `test_dispatching_rules` (group_by=resource): **hbw FIFO agreement 50.8%** over 65 decision points; **case_age / activity_priority agreement 100%**; **122 overtakes** of `/hbw/unload` by `/hbw/store_empty_bucket`.
- **vgr: FIFO, 100% agreement** over 15 decision points.
- All other classes (dm, hw, mm, ov, pm, sm, wt): 100% extraneous waiting, no overtaking → FIFO default.
- **Modelled priority order for class `hbw`: [`/hbw/store_empty_bucket`, `/hbw/unload`]** (store_empty_bucket first), implemented with a priority resource.

### 5.2 Waiting-time decomposition

- ~**52% of all waiting time** (50.5% at hbw) is **extraneous** — the resource is idle while the case waits (hand-off, transport, release delay). This is not resource queueing and is to be captured by waiting-time distributions fitted in a later phase.
- Prioritization (overtaking) is material only at hbw, consistent with §5.1.

### 5.3 Release control — open, bursty (CONFIRMED)

- **37 releases in 12 bursts**; burst sizes: 9, 1, 5, 5, 2, 2, 2, 1, 1, 5, 1, 3 (mean 3.08).
- **Burst IAT mean 1.97 s (n=25)**; **gap IAT mean 418.8 s (n=11)**.
- **No WIP cap** (WIP at release 0–8, max WIP 9); completion-triggered release not supported (within-30 s lift 0.75 < 1).
- **Modelled as:** open release preserving the burst/gap structure — a gap process between bursts plus a burst-size distribution (no WIP cap).

### 5.4 Intra-case concurrency (CONFIRMED)

4 (previous, next) step pairs overlap in a material share of cases; **81% of cases have at least one overlapping step pair** (1.05 overlapping steps per case):

| Previous → Next | Cases | Mean overlap |
|---|---|---|
| /hbw/store_empty_bucket → /ov/burn | 17 | 35.5 s |
| /hbw/store_empty_bucket → /vgr/pick_up_and_transport | 13 | 28.8 s |
| /vgr/pick_up_and_transport → /hbw/get_empty_bucket | 5 | 17.2 s |
| /hbw/get_empty_bucket → /vgr/pick_up_and_transport | 4 | 22.3 s |

Physically plausible: the follow-up step (e.g. burn, next transport, bucket retrieval) is prepared while the previous step still runs. Modelled via `concurrent_with_previous` flags on the affected steps in the spec.

## 6. Initial State

- `wip_at_start = 0`, `cases_in_progress = []`, `excluded_from_estimation = []`.

## 7. Confirmed Decisions (user, authoritative)

1. **Early exits (24/37 cases):** confirmed as genuine early exits (scrap/abandonment) with per-variant exit probabilities and exit points as derived from the data (see §4).
2. **No retries:** confirmed — failures are modelled as case termination (early exit at the failed step). Data evidence is binding over the context hypothesis that "a retry of a failed operation appears as a new activity instance" (no such pattern exists in the data).
3. **hbw priority queue:** confirmed — hbw modelled as a priority queue with order [`/hbw/store_empty_bucket`, `/hbw/unload`].
4. **Bursty releases:** confirmed — the burst/gap structure is preserved (gap process between bursts + burst-size distribution); no WIP cap.
5. **WF_104 route:** unknown — the longest observed partial route (23 steps) is used, with the assumption explicitly noted in this report and in the spec `assumptions`.

## 8. Open Questions

None. All findings that contradicted default assumptions (FIFO, open release, sequential steps, every case completes) were raised and resolved by the user decisions in §7. The spec is validated with zero deviations.
