# Topology & Control-Logic Report — fischertechnik_lab_B / magnificent-unbeatable-echidna

**Phase 2 — Topology & Control-Logic Discovery**
Source: `work_files/eventlog_cleaned.parquet` (1383 rows = 461 activity instances × 3 lifecycle rows; 38 cases; 20 activities; 15 resources; 9 variants).
Window: 2021-06-30 15:24:34.013 → 17:03:37.726 UTC (T = 5943.7 s ≈ 99.1 min).

---

## 1. Resources

15 machines, all **capacity 1** (verified: max concurrent service on any machine = 1; no machine runs two operations at once). The `_1`/`_2` suffix denotes the shop floor.

| Resource | Class | Activities served (n instances) | Capacity |
|---|---|---|---|
| hbw_2 | hbw | /hbw/unload (38), /hbw/store_empty_bucket (36) | 1 |
| hbw_1 | hbw | /hbw/get_empty_bucket (15), /hbw/store (14), /hbw/store_empty_bucket (1) | 1 |
| vgr_1 | vgr | /vgr/pick_up_and_transport (85) | 1 |
| vgr_2 | vgr | /vgr/pick_up_and_transport (42) | 1 |
| ov_1 | ov | /ov/burn (21), /ov/temper (14) | 1 |
| ov_2 | ov | /ov/burn (12) | 1 |
| wt_1 | wt | /wt/pick_up_and_transport (27) | 1 |
| wt_2 | wt | /wt/pick_up_and_transport (14) | 1 |
| mm_1 | mm | /mm/deburr (21), /mm/mill (15), /mm/transport_from_to (1) | 1 |
| mm_2 | mm | /mm/drill (7), /mm/deburr (4), /mm/mill (4), /mm/transport_from_to (2) | 1 |
| sm_1 | sm | /sm/transport (13), /sm/sort (10) | 1 |
| sm_2 | sm | /sm/transport (8), /sm/sort (6) | 1 |
| pm_1 | pm | /pm/punch_recesses (5), /pm/punch_ribbing (5), /pm/punch_gill (3) | 1 |
| dm_2 | dm | /dm/cylindrical_drill (4), /dm/lower (4) | 1 |
| hw_1 | hw | /hw/human_review (30) | 1 |

**Structural note:** the two `hbw` machines serve *disjoint* activity sets — `hbw_2` handles the front-end (unload, store_empty_bucket) and `hbw_1` handles the back-end (get_empty_bucket, store). They are modelled as one `hbw` resource class with a shared priority queue (see §4).

---

## 2. Censoring (window edges)

- **Right-censored: 0. Left-censored: 0. Initial WIP at window start: 0.** No case is cut mid-service at either window edge; every one of the 38 cases ends on a `complete` row.
- **14 of 38 cases are complete** (reach the terminal activity `/hbw/store`).
- **24 of 38 cases stop mid-process well inside the window** (last event spread from ~7 to ~95 min into the window, none clustered at the end). These are **genuine early exits (scrap/abandonment), NOT window truncation**, and are modelled as such.
  - Most stop at `/hw/human_review` (success) — the case is released after review but never returns to be stored.
  - A few stop at `/ov/burn`, `/sm/sort`, `/dm/cylindrical_drill`, `/vgr/pick_up_and_transport` (success), and two stop on a *failure* (`/hbw/unload` 401, `/vgr/pick_up_and_transport` 418).
- **Consequence:** routing sequences, step-presence and per-variant early-exit probabilities are estimated from **complete cases only** (14). Variants **WF_103** and **WF_109** have *no* complete case, so their `main_sequence` is the longest observed *partial* sequence (flagged in the tool output).

---

## 3. Variant routings (per `process_model_id`)

Variant mix (share of released cases): WF_101 0.158, WF_102 0.132, WF_103 0.132, WF_104 0.132, WF_105 0.105, WF_109 0.105, WF_1106 0.105, WF_108 0.079, WF_1107 0.053.

Common skeleton: `/hbw/unload` → `/vgr/pick_up_and_transport` → (bucket handling) → machining (ov/wt/mm/sm/pm/dm) → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`.

| Variant | p | Steps (main seq) | Early-exit p | Early-exit points (after n steps) |
|---|---|---|---|---|
| WF_101 | 0.158 | 16 | 0.667 | /hw/human_review (12), /vgr (15) |
| WF_102 | 0.132 | 13 | 0.600 | /hbw/unload (0), /vgr (8), /hw/human_review (10) |
| WF_103 | 0.132 | 13* | 1.000 | /ov/burn (5), /hw/human_review (13) |
| WF_104 | 0.132 | 19 | 0.600 | /hbw/unload (0), /ov/burn (4), /hw/human_review (14) |
| WF_105 | 0.105 | 14 | 0.500 | /sm/sort (8) |
| WF_108 | 0.079 | 15 | 0.333 | /hw/human_review (10) |
| WF_109 | 0.105 | 13* | 1.000 | /hw/human_review (13) |
| WF_1106 | 0.105 | 14 | 0.500 | /dm/cylindrical_drill (8), /hw/human_review (10) |
| WF_1107 | 0.053 | 15 | 0.000 | — |

\* no complete case; longest observed partial sequence.

**Per-step resource assignment** is deterministic per variant in the data (each step maps to a single concrete machine, e.g. WF_101 front-end on `hbw_2`/`vgr_2`/`ov_1`, back-end on `hbw_1`/`vgr_1`). These are written verbatim into the spec `variants` section.

**Routing nuance (WF_102 / WF_104 / WF_1106):** `/hbw/store_empty_bucket` appears at 0.5 presence in complete cases because one complete case's `store_empty_bucket` instance **failed** (e.g. WF_102_15, 418) and was dropped from the main sequence, while the other's succeeded (WF_102_18). The step is effectively always *attempted*; the 0.5 reflects the failed-instance artifact, not an optional step.

---

## 4. Dispatching rules / queue discipline

`test_dispatching_rules` (per concrete resource, 87 decision points):

| Class | FIFO | LIFO | case_age | most_progressed | activity_priority | Best | FIFO rejected? |
|---|---|---|---|---|---|---|---|
| **hbw** (66 pts) | 0.50 | 0.50 | **0.985** | 0.664 | 0.970 | case_age | **YES** |
| **vgr** (21 pts) | **1.00** | 0.00 | 0.476 | 0.405 | 1.00 | FIFO | no |

- **hbw is NOT FIFO.** The best rule is `case_age` (oldest case first, 98.5%), statistically equivalent to a learned `activity_priority` (97%). Dominant overtaking: `/hbw/store_empty_bucket` chosen over a waiting `/hbw/unload` (110 overtakes). → Model `hbw` as a **priority queue** with activity order `[/hbw/store, /hbw/get_empty_bucket, /hbw/store_empty_bucket, /hbw/unload]`.
- **vgr is FIFO** (100% agreement).
- All other classes (dm, hw, mm, ov, pm, sm, wt) show ~0% contention (see §5), so FIFO is a non-binding default there.

---

## 5. Waiting-time decomposition (causes)

Overall mean wait 41.0 s (p90 66.6 s). Share of waiting by cause:

| Class | n | mean wait (s) | contention | prioritization | extraneous |
|---|---|---|---|---|---|
| **hbw** | 104 | 144.8 | 0.275 | **0.283** | 0.442 |
| **vgr** | 127 | 23.0 | 0.495 | 0.000 | 0.505 |
| ov | 47 | 5.0 | 0.000 | 0.000 | 1.000 |
| mm | 54 | 4.9 | 0.000 | 0.000 | 1.000 |
| wt | 41 | 4.7 | 0.000 | 0.000 | 1.000 |
| hw | 30 | 2.9 | 0.000 | 0.000 | 1.000 |
| sm | 37 | 2.3 | 0.000 | 0.000 | 1.000 |
| dm | 8 | 2.3 | 0.000 | 0.000 | 1.000 |
| pm | 13 | 1.9 | 0.000 | 0.000 | 1.000 |

- **hbw** is the only class with material *prioritization* waiting (28%): later-enabled steps overtake earlier ones → confirms the non-FIFO priority queue.
- **vgr** waiting is half *contention* (FIFO queueing) and half *extraneous* (resource idle while the case waits → hand-off/transport/release delay).
- **All other classes are 100% extraneous** — the resource is idle while the case waits, so the delay is hand-off/transport/release control, not machine contention. These machines are effectively never the bottleneck.
- `/hbw/unload` has the largest mean wait (385.6 s, p90 700 s) — the front-end hbw queue is the system's dominant delay.

---

## 6. Release control

`detect_release_control` (38 releases): **verdict = open (bursty releases).**

- Max WIP 9, time-averaged WIP 5.91; WIP at release mean 5.0 (min 0, max 8) — no fixed WIP cap.
- **Arrivals come in bursts:** 14 bursts, mean burst size 2.7 (values up to 9), mean within-burst IAT 2.44 s, mean gap between bursts 394.7 s (gap-to-burst ratio 161.5). → Model a gap process between bursts + burst-size arrivals, not a single mixed mean IAT.
- **Not completion-triggered:** share of releases within 5 s of a completion = 0.026 (lift 0.86 < 1); within 30 s = 0.237 (lift 1.39, weak). No release controller detected.

---

## 7. Intra-case concurrency

`detect_intra_case_concurrency`: **material** — 0.97 overlapping steps/case (all cases), 1.57 per completed case; 68.4% of cases have at least one overlap. A case can occupy multiple resources simultaneously (the next resource is requested before the previous step releases).

Top overlapping (previous → next) pairs, share of cases:

| previous → next | count | share of cases | mean overlap (s) |
|---|---|---|---|
| /hbw/store_empty_bucket → /ov/burn | 12 | 31.6% | 34.5 |
| /hbw/store_empty_bucket → /vgr/pick_up_and_transport | 11 | 28.9% | 25.3 |
| /hbw/get_empty_bucket → /vgr/pick_up_and_transport | 6 | 18.4% | 31.4 |
| /vgr/pick_up_and_transport → /hbw/get_empty_bucket | 5 | 13.2% | 20.7 |
| /hbw/store_empty_bucket → /wt/pick_up_and_transport | 3 | 7.9% | 21.7 |

**Decision:** the two pairs above the 20% threshold — `/hbw/store_empty_bucket → /ov/burn` and `/hbw/store_empty_bucket → /vgr/pick_up_and_transport` — are modelled as **concurrent** (next step starts before the previous hbw step ends). Physically plausible: the follow-up machine is called while the hbw bucket operation still runs. The model is therefore **not** a strictly sequential step chain.

---

## 8. Control-logic summary (written to spec)

- **window:** t0 = 2021-06-30T15:24:34.013477+00:00, horizon 5943.71 s, first_activity `/hbw/unload`, terminal_activity `/hbw/store`.
- **resources:** 15 machines, all capacity 1 (table §1).
- **variants:** 9 routings with per-step resource assignment, probabilities, and early-exit probabilities/points (table §3).
- **control_policies:**
  - `queue_discipline`: hbw = **priority**, vgr = **fifo** (others default FIFO, non-binding).
  - `priority_order[hbw]`: [/hbw/store, /hbw/get_empty_bucket, /hbw/store_empty_bucket, /hbw/unload].
  - `release_rule`: **open (bursty releases)**.
  - `intra_case_concurrency`: /hbw/store_empty_bucket || /ov/burn; /hbw/store_empty_bucket || /vgr/pick_up_and_transport.
- **initial_state:** wip_at_start = 0, no cases in progress, no cases excluded from estimation.

`check_spec_against_evidence` → **no deviations.**

---

## 9. Assumptions & open questions (autonomous mode)

**Assumptions recorded in spec `assumptions`:**
1. All 15 resources capacity 1 (verified).
2. hbw_1/hbw_2 serve disjoint activity sets; modelled as one `hbw` class with a shared priority queue.
3. The 24 mid-window terminations are genuine early exits (scrap/abandonment), not truncation; early-exit probabilities estimated per variant from all cases.
4. hbw = priority queue (FIFO rejected); vgr = FIFO; other classes FIFO (non-binding, ~0% contention).
5. Release = open with bursty arrivals (14 bursts, mean size 2.7, mean gap ~395 s); no WIP cap, no completion trigger.
6. Intra-case concurrency material; two hbw→(ov/vgr) pairs modelled concurrent.
7. 9 failed instances (7×418, 2×401) modelled as new activity instances (retry); failure/retry distribution fitting is out of scope for this phase.
8. WF_102/WF_104/WF_1106 `/hbw/store_empty_bucket` 0.5 presence is a failed-instance artifact, not an optional step.
9. Routing from complete cases only; WF_103/WF_109 have no complete case (partial sequence flagged).

**Open questions (flagged, not blocking — best assumption made):**
- **Early exits at `/hw/human_review`:** 16 of the 24 early-exiting cases stop right after a *successful* human review. Is this (a) real abandonment/scrap after review, or (b) the workpiece leaving the observed system (e.g. shipped out-of-scope) so the `/hbw/store` tail is simply not logged? The data cannot distinguish; modelled as early exit.
- **hbw priority vs case_age:** the learned rule is `case_age` (98.5%) ≈ `activity_priority` (97%). Both are near-equivalent; the spec uses the activity-priority order. If the true discipline is strictly "oldest case first," the priority order should be replaced by case-age — worth confirming.
- **Bursty release driver:** arrivals cluster into 14 bursts with long gaps (~395 s). The trigger for a burst (batch release, material arrival, operator batch) is not in the log; modelled as an open bursty arrival process.
- **Extraneous waiting on non-hbw/vgr machines:** ~100% of waiting on ov/mm/wt/hw/sm/dm/pm is "resource idle while case waits." This is hand-off/transport/release delay, not machine load — it will be captured by service-time/transport modelling in a later phase, not by queue discipline here.
