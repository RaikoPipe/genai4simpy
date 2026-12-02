# Topology Report — Fischertechnik Lab B (Phase 2)

**Window**: 2021-06-30 15:24:34 → 17:03:37 UTC (horizon 5943.7 s, ~99 min) · **Cases**: 38 · **Activity instances**: 461 · **Variants**: 9 · **Machines**: 15

All numbers below are copied verbatim from the deterministic discovery tools (evidence files under `reports/evidence/`). The typed spec (`simulation_spec.json`) is the single source of truth; this report is a human-readable summary.

## 1. Resources

15 single-capacity machines in 9 classes. Suffix `_1`/`_2` = shop floor.

| Class | Machines | Instances (n) | Mean wait (s) | p90 wait (s) | Queue discipline |
|---|---|---|---|---|---|
| hbw (bucket/workpiece handling) | hbw_1, hbw_2 | 104 | 144.8 | 525.3 | **priority** (FIFO rejected) |
| vgr (vertical gripper/transport) | vgr_1, vgr_2 | 127 | 23.0 | 65.0 | FIFO |
| ov (oven) | ov_1, ov_2 | 47 | 5.0 | 6.3 | unconstrained (no contention) |
| mm (milling machine) | mm_1, mm_2 | 54 | 4.9 | 5.9 | unconstrained |
| wt (workpiece transport) | wt_1, wt_2 | 41 | 4.7 | 5.7 | unconstrained |
| sm (sorting machine) | sm_1, sm_2 | 37 | 2.3 | 3.0 | unconstrained |
| hw (human workstation) | hw_1 | 30 | 2.9 | 4.7 | unconstrained |
| pm (punching machine) | pm_1 | 13 | 1.9 | 2.4 | unconstrained |
| dm (drilling machine) | dm_2 | 8 | 2.3 | 2.8 | unconstrained |

- **hbw is the system bottleneck**: mean wait 144.8 s (p90 525.3 s) vs ≤ 23 s everywhere else; `/hbw/unload` alone averages 385.6 s wait (p90 700 s).
- Waiting-cause decomposition (461 steps): overall 29.5% contention, 22.6% prioritization, 47.9% extraneous. At hbw: 27.5% contention, 28.3% prioritization (later-enabled steps overtaking), 44.2% extraneous. At vgr: 49.5% contention, 50.5% extraneous. At all other classes 100% of waiting is extraneous (resource idle while the case waits → hand-off/transport/orchestrator latency, not queueing).

## 2. Variant Routing

Variant shares from all 38 released cases (no window-edge censoring); sequences and step presence from the 14 complete cases only. Terminal activity `/hbw/store`, first activity `/hbw/unload`.

| Variant | Share | Cases | Completed | Main sequence (steps) | Early-exit prob. | Early-exit points |
|---|---|---|---|---|---|---|
| WF_101 | 0.1579 | 6 | 2 | unload → vgr → store_empty_bucket → vgr → ov/burn → ov/temper → wt → mm/mill → mm/deburr → sm/sort → vgr → hw/human_review → hbw/get_empty_bucket → vgr → vgr → hbw/store (16) | 0.667 | after 12 steps: /hw/human_review (0.75); after 15: /vgr (0.25) |
| WF_102 | 0.1316 | 5 | 2 | unload → vgr → ov/burn → wt → mm/drill → sm/transport → dm/lower → vgr → hw/human_review → vgr → hbw/get_empty_bucket → vgr → hbw/store (13) | 0.6 | after 0: /hbw/unload failure (0.333); after 8: /hw/human_review (0.333); after 10: /vgr failure (0.333) |
| WF_103 | 0.1316 | 5 | 0 | unload → vgr → store_empty_bucket → vgr → ov/burn → ov/temper → wt → mm/mill → mm/deburr → sm/transport → pm/punch_recesses → vgr → hw/human_review (13, longest partial) | 1.0 | after 5: /ov/burn (0.2); after 13: /hw/human_review (0.8) |
| WF_104 | 0.1316 | 5 | 2 | unload → vgr → store_empty_bucket → ov/burn → wt → mm/mill → sm/sort → vgr → vgr → wt → mm/deburr → sm/transport → pm/punch_gill → vgr → hw/human_review → vgr → hbw/get_empty_bucket → vgr → hbw/store (19) | 0.6 | after 0: /hbw/unload failure (0.333); after 4: /ov/burn (0.333); after 14: /hw/human_review (0.333) |
| WF_105 | 0.1053 | 4 | 2 | unload → vgr → store_empty_bucket → vgr → ov/burn → wt → mm/deburr → sm/sort → vgr → hw/human_review → vgr → hbw/get_empty_bucket → vgr → hbw/store (14) | 0.5 | after 8: /sm/sort (1.0) |
| WF_108 | 0.0789 | 3 | 2 | unload → vgr → store_empty_bucket → ov/burn → wt → mm/drill → mm/deburr → sm/sort → vgr → vgr → hw/human_review → hbw/get_empty_bucket → vgr → vgr → hbw/store (15) | 0.333 | after 10: /hw/human_review (1.0) |
| WF_109 | 0.1053 | 4 | 0 | unload → vgr → store_empty_bucket → vgr → ov/burn → ov/temper → wt → mm/mill → mm/deburr → sm/transport → pm/punch_ribbing → vgr → hw/human_review (13, longest partial) | 1.0 | after 13: /hw/human_review (1.0) |
| WF_1106 | 0.1053 | 4 | 2 | unload → vgr → store_empty_bucket → ov/burn → wt → mm/mill → sm/transport → dm/cylindrical_drill → vgr → hw/human_review → hbw/get_empty_bucket → vgr → vgr → hbw/store (14) | 0.5 | after 8: /hw/human_review (0.5); after 10: /dm/cylindrical_drill (0.5) |
| WF_1107 | 0.0526 | 2 | 2 | unload → vgr → store_empty_bucket → vgr → ov/burn → wt → mm/transport_from_to → sm/transport → pm/punch_ribbing → vgr → hw/human_review → hbw/get_empty_bucket → vgr → vgr → hbw/store (15) | 0.0 | — |

**Routing structure** (common skeleton): `/hbw/unload` (hbw_2) → `/vgr/pick_up_and_transport` (vgr_2) → optional `/hbw/store_empty_bucket` (hbw_2) → variant-specific machining block (ov burn/temper, wt, mm, sm, pm, dm on the _1 or _2 shop floor) → `/hw/human_review` (hw_1) → `/hbw/get_empty_bucket` (hbw_1) → `/vgr` (vgr_1) → `/hbw/store` (hbw_1). The `_2` machines serve the front end (unload/burn/wt/mill) for WF_102/104/108/1106, the `_1` machines for the rest; the back end (review → store) always runs on `_1`.

**Early exits**: 24 of 38 cases (63%) stop mid-process well inside the window — verified genuine (last event 220–5505 s before window end; zero instances pending at window end). 13 of 24 exit at `/hw/human_review` (interpreted as a quality gate: rejected workpieces leave the observed process), the rest at `/ov/burn` (2), `/sm/sort` (2), `/dm/cylindrical_drill` (1), `/vgr/pick_up_and_transport` (2), and 3 cases abandon immediately after a 401/418 failure at `/hbw/unload` or `/vgr`.

**Failures**: 9 failed instances (418 = precondition not met, 401 = not authorised). 4 are retried as a new instance of the same activity (e.g. WF_104_8: `/wt/pick_up_and_transport` failed twice, then succeeded); 5 lead to case abandonment.

## 3. Censoring Summary

- **Complete cases**: 14 (terminal activity `/hbw/store` observed)
- **Right-censored / left-censored**: 0 — no case overlaps the window edges
- **Initial WIP at window start**: 0
- **Interior early exits**: 24 (modelled, not truncated)
- Consequence: routing/step-presence estimated from complete cases only; variant shares and arrival statistics may use all 38 cases.

## 4. Control Logic

### 4.1 Queue discipline (test_dispatching_rules, 87 decision points)
- **hbw — FIFO rejected** (50% agreement). Best rule **case_age** (98.5%), statistically equivalent to the learned **activity priority** (97%): `/hbw/store` > `/hbw/get_empty_bucket` > `/hbw/store_empty_bucket` > `/hbw/unload`. Dominant overtake: `/hbw/store_empty_bucket` chosen over waiting `/hbw/unload` (110 times). → Modelled as `simpy.PriorityResource` with that order (spec decision: activity priority is directly implementable and indistinguishable from case_age).
- **vgr — FIFO** (100% over 21 decision points).
- All other classes: no contention observed → discipline unconstrained, FIFO assumed.

### 4.2 Release control (detect_release_control)
- **Verdict: open** — no WIP cap (WIP at release: mean 5.0, max 8, max WIP 9, time-avg 5.91), no completion trigger (share of releases within 5 s of a completion: 2.6%, lift 0.86; within 30 s: 23.7%, lift 1.39 — not significant).
- **Arrivals are bursty (two-regime)**: 14 bursts, mean burst size 2.71 (values up to 9), burst IAT mean 2.44 s (median 1.44 s), gap IAT mean 394.7 s (median 294.1 s, max 1336.6 s). The arrival phase must use burst/gap parameters, not the mixed mean IAT (140.3 s, cv 2.0).

### 4.3 Intra-case concurrency (detect_intra_case_concurrency)
- 68.4% of cases have overlapping steps; 1.57 overlapping steps per completed case (material).
- Modelled concurrent pairs (overlap in ≥ 20% of cases): **`/hbw/store_empty_bucket` → `/ov/burn`** (12 cases, mean overlap 34.5 s) and **`/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport`** (11 cases, mean overlap 25.3 s) — the next step is requested while the bucket is still being stored.
- Smaller overlaps treated as sequential: `/hbw/get_empty_bucket` → `/vgr` (6 cases, 31.4 s), `/vgr` → `/hbw/get_empty_bucket` (5 cases, 20.7 s), `/hbw/store_empty_bucket` → `/wt` (3 cases, 21.7 s).

### 4.4 Waiting causes (decompose_waiting_times)
- hbw: 28.3% of waiting is prioritization (overtaking) — consistent with the priority queue above; 27.5% contention; 44.2% extraneous.
- vgr: 49.5% contention (real queueing), 50.5% extraneous.
- All other classes: 100% extraneous → inter-step hand-off/transport/orchestrator latency, to be modelled as inter-step delays in the service-time phase.

## 5. Assumptions (data-silent points)

1. All 15 machines single-capacity (no parallel-server evidence).
2. The 24 interior non-completions are genuine early exits (scrap/rework/abandonment), not truncation — verified: no instance pending at window end, last events 220–5505 s before window end.
3. `/hw/human_review` acts as a quality gate: cases exiting there (13/24) are rejected workpieces leaving the observed process.
4. Failed instances: 4 retried (retry loop), 5 abandoned (captured by early-exit probabilities).
5. hbw modelled with the learned activity priority (equivalent to case_age at 97% vs 98.5% agreement).
6. Unconstrained classes (dm/hw/mm/ov/pm/sm/wt) assumed FIFO.
7. Burst/gap arrival parameters to be used by the arrival phase (not the mixed mean IAT).
8. Only the two ≥ 20%-overlap pairs are concurrent; smaller overlaps sequential.
9. Extraneous waiting (100% at 7 classes, ~50% at vgr) = inter-step hand-off/transport latency, not resource queueing.
10. Initial WIP = 0; simulation starts empty.
11. WF_103/WF_109 have no complete case (early_exit_probability = 1.0 from 5/4 cases); their sequences are the longest observed partials and their completion steps are assumed to mirror the other variants.
12. Per-step resource assignment is deterministic (100% on one machine) in all observed variants.

## 6. Open Questions

None blocking — every finding was resolvable from the data. Items worth confirming with the domain owner (non-blocking):
- Is the `/hw/human_review` exit a deliberate quality-gate rejection (assumed yes)?
- Are the 401 "not authorised" failures at `/hbw/unload` (3 cases abandoned) operator errors that should be modelled as abandonment (assumed yes)?
- Do the `_1`/`_2` shop floors have any cross-floor fallback (data shows none; assumed none)?
