# Topology Report — Fischertechnik Lab C Event Log

**Window:** 2021-07-01 18:48:23.227 → 20:19:24.734 UTC (horizon 5,461.5 s ≈ 91 min)
**Volume:** 37 cases (workpieces), 379 activity instances (3 lifecycle rows each), 21 activity types, 15 resources, 9 product variants (`process_model_id` = WF_101…WF_1107)
**Outcomes:** 374 success, 5 failure (3 × HTTP 418 precondition not met, 2 × HTTP 401 not authorised); retries appear as new activity instances of the same case.

---

## 1. Resource Inventory

15 machines, all capacity 1. Suffix `_1`/`_2` = shop floor. Only the observed machines are modelled (no evidence of e.g. `dm_1`, `hw_2`, `pm_2`).

| Resource | Class | Role (activities observed) | Floor |
|---|---|---|---|
| hbw_1 | hbw | /hbw/get_empty_bucket, /hbw/store | 1 |
| hbw_2 | hbw | /hbw/unload, /hbw/store_empty_bucket | 2 |
| vgr_1 | vgr | /vgr/pick_up_and_transport | 1 |
| vgr_2 | vgr | /vgr/pick_up_and_transport | 2 |
| ov_1 | ov | /ov/burn, /ov/temper | 1 |
| ov_2 | ov | /ov/burn | 2 |
| wt_1 | wt | /wt/pick_up_and_transport | 1 |
| wt_2 | wt | /wt/pick_up_and_transport | 2 |
| mm_1 | mm | /mm/mill, /mm/deburr, /mm/transport_from_to | 1 |
| mm_2 | mm | /mm/drill, /mm/deburr, /mm/transport_from_to | 2 |
| sm_1 | sm | /sm/sort, /sm/transport | 1 |
| sm_2 | sm | /sm/sort, /sm/transport | 2 |
| dm_2 | dm | /dm/drill, /dm/cylindrical_drill, /dm/lower | 2 |
| pm_1 | pm | /pm/punch_recesses, /pm/punch_gill, /pm/punch_ribbing | 1 |
| hw_1 | hw | /hw/human_review | 1 |

Structural pattern: every variant starts at **hbw_2** (/hbw/unload), moves the workpiece via **vgr_2**, stores the empty bucket at **hbw_2**, then processes on floor-1 machines (ov_1/wt_1/mm_1/sm_1/pm_1/hw_1) and finishes at **hbw_1** (/hbw/store). Floor-2 machines (ov_2, wt_2, mm_2, sm_2, dm_2) serve the "drill/lower" family of variants (WF_102, WF_104, WF_108, WF_1106).

## 2. Censoring & Early Exits

- **No window truncation:** 0 left-censored, 0 right-censored cases; initial WIP at window start = 0.
- **13/37 cases complete** (reach terminal activity `/hbw/store`).
- **24/37 cases (65%) stop mid-process** — all end in a `complete` lifecycle transition **113–4,839 s before window end** (median ≈ 2,564 s), so these are genuine **early exits** (scrap/abandonment/failure), not truncation. 20 end after a successful step, 4 after a failed one (418/401).
- Consequence: routing and variant-mix estimates use complete cases only; early exits are modelled per variant (probabilities below are from small samples, 2–6 cases per variant).

## 3. Variant Routing (complete cases)

| Variant | p (released) | Cases | Completed | Main sequence (steps) | Early-exit p | Early-exit points |
|---|---|---|---|---|---|---|
| WF_101 | 0.108 | 4 | 2 | 16: unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → sort → vgr → human_review → get_empty_bucket → vgr → vgr → store | 0.50 | /hbw/unload (failure) ×2 |
| WF_102 | 0.135 | 5 | 2 | 14: unload → vgr → store_empty_bucket → burn → wt → drill → sm/transport → dm/lower → vgr → human_review → get_empty_bucket → vgr → vgr → store | 0.60 | vgr (success) ×2, mm/drill (success) ×1 |
| WF_103 | 0.135 | 5 | 2 | 17: unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → sm/transport → **pm/punch_recesses** → vgr → human_review → get_empty_bucket → vgr → vgr → store | 0.60 | human_review, vgr (fail), vgr (success) |
| WF_104 | 0.081 | 3 | 0 | 23 (longest partial; **no complete case — provisional**): unload → vgr → store_empty_bucket → burn → wt → sort → vgr → vgr → wt → deburr → sm/transport → pm/punch_gill → vgr → human_review → vgr → store_empty_bucket → burn → wt → mill → sort → vgr → vgr → vgr | 1.00 | vgr (fail), vgr (success), sm/sort |
| WF_105 | 0.108 | 4 | 2 | 14: unload → vgr → store_empty_bucket → vgr → burn → wt → deburr → sort → vgr → human_review → vgr → get_empty_bucket → vgr → store | 0.50 | sm/sort (success) ×2 |
| WF_108 | 0.081 | 3 | 1 | 15: unload → vgr → store_empty_bucket → burn → wt → drill → deburr → sort → vgr → vgr → human_review → vgr → get_empty_bucket → vgr → store | 0.67 | vgr (success), sm/sort |
| WF_109 | 0.081 | 3 | 2 | 17: unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → sm/transport → **pm/punch_ribbing** → vgr → human_review → get_empty_bucket → vgr → vgr → store | 0.33 | mm/deburr (success) |
| WF_1106 | 0.162 | 6 | 1 | 14: unload → vgr → store_empty_bucket → burn → wt → mm/transport_from_to → sm/transport → **dm/drill** → vgr → human_review → vgr → get_empty_bucket → vgr → store | 0.83 | dm/drill ×3, dm/cylindrical_drill ×2 |
| WF_1107 | 0.108 | 4 | 1 | 14: unload → vgr → store_empty_bucket → vgr → burn → mm/transport_from_to → sm/transport → **pm/punch_gill** → vgr → human_review → get_empty_bucket → vgr → vgr → store | 0.75 | pm/punch_gill, vgr (fail), hbw/unload |

**Conditional branches / optional steps** (complete cases):
- WF_102: `/wt/pick_up_and_transport` present in 50% of complete cases (optional).
- WF_103: `/pm/punch_recesses` present in 50% of complete cases (optional).
- WF_105: `/hbw/get_empty_bucket` present in 50% of complete cases (optional).
- All other steps are always present in complete cases of their variant.
- Per-step resource assignment is deterministic per variant except: WF_102 step 2 (vgr_2 0.6 / vgr_1 0.4) and WF_104 step 7 (vgr_1 0.5 / vgr_2 0.5).

## 4. Dispatching Rules & Queue Disciplines

| Class | Decision points | FIFO | LIFO | case_age | most_progressed | activity_priority | Verdict |
|---|---|---|---|---|---|---|---|
| hbw | 65 | 0.508 | 0.492 | **1.000** | 0.644 | 1.000 | **FIFO rejected** → priority queue |
| vgr | 15 | **1.000** | 0.000 | 0.600 | 0.467 | 1.000 | FIFO |

- **hbw is not FIFO.** 122 overtakings of `/hbw/unload` by `/hbw/store_empty_bucket` (bucket housekeeping jumps the unload queue). Best rule: case_age (100%), equivalent to activity priority `[/hbw/store_empty_bucket, /hbw/unload]` → model with `simpy.PriorityResource`, priority order store_empty_bucket ≻ unload.
- **vgr is FIFO** (100% agreement over 15 decision points).
- All other classes (dm, hw, mm, ov, pm, sm, wt) show **no contention decision points** (waiting while resource busy = 0) → default FIFO assumed.

## 5. Waiting-Time Decomposition

Overall: mean wait 53.3 s, p90 61.9 s; contention 25.5%, prioritization 22.5%, extraneous (resource idle) 52.0%.

| Class | n | mean wait (s) | p90 (s) | contention | prioritization | extraneous |
|---|---|---|---|---|---|---|
| hbw | 98 | 177.9 | 643.4 | 0.235 | 0.261 | 0.505 |
| vgr | 104 | 19.4 | 58.4 | 0.529 | 0.000 | 0.471 |
| ov | 40 | 5.0 | 5.8 | 0.000 | 0.000 | 1.000 |
| wt | 29 | 6.5 | 8.4 | 0.000 | 0.000 | 1.000 |
| mm | 41 | 4.8 | 5.3 | 0.000 | 0.000 | 1.000 |
| sm | 32 | 2.5 | 3.3 | 0.000 | 0.000 | 1.000 |
| dm | 10 | 3.0 | 4.5 | 0.000 | 0.000 | 1.000 |
| pm | 8 | 3.2 | 5.3 | 0.000 | 0.000 | 1.000 |
| hw | 17 | 3.1 | 4.9 | 0.000 | 0.000 | 1.000 |

- **hbw** is the only congested class: 26% of its waiting is caused by later-enabled steps overtaking (the priority effect above), and 50% happens while the resource is idle (hand-off/release delay). `/hbw/unload` alone has mean wait 465 s (p90 832 s) — the dominant bottleneck.
- **vgr** waiting is pure FIFO contention (53%) — the two vgrs are the second bottleneck.
- All other classes: 100% of waiting is extraneous (resource idle) → their delays come from upstream hand-offs/transport, not from the machine itself.

## 6. Release Control

- **Verdict: open (bursty releases)** — no WIP cap, no completion trigger (release within 5 s of a completion: 10.8% vs 3.2% chance, lift 3.3; within 30 s: 13.5% vs 17.9% chance, lift 0.75 → not completion-triggered).
- WIP: max 9, time-averaged 6.07; WIP at release mean 5.03 (min 0, max 8) — no constant cap.
- **Arrivals come in bursts:** 12 bursts, mean size 3.08 (values 9,1,5,5,2,2,2,1,1,5,1,3); within-burst IAT mean 1.97 s (median 1.08 s); inter-burst gaps mean 418.8 s (median 416.8 s, min 33.3 s, max 989.3 s). Two-regime separation is strong (gap/burst ratio 212). **Model the burst/gap process, not the mixed mean IAT (129.3 s).**

## 7. Intra-Case Concurrency

Yes — a case can be processed in parallel on multiple resources: **81.1% of cases** have at least one overlapping step pair; 1.46 overlapping steps per completed case (1.05 overall). The next step requests its resource before the previous step releases it.

Material (previous → next) pairs:

| Previous | Next | Overlaps | Mean overlap (s) |
|---|---|---|---|
| /hbw/store_empty_bucket | /ov/burn | 17 | 35.5 |
| /hbw/store_empty_bucket | /vgr/pick_up_and_transport | 13 | 28.8 |
| /vgr/pick_up_and_transport | /hbw/get_empty_bucket | 5 | 17.2 |
| /hbw/get_empty_bucket | /vgr/pick_up_and_transport | 4 | 22.3 |

Physically plausible: while the bucket is being stored (hbw_2) or a part is being transported (vgr), the next machine (ov_1 burn / next vgr leg / hbw_1 bucket fetch) is already called. These 4 pairs are flagged `concurrent_with_previous` in the spec; the model must not be a strictly sequential step chain.

## 8. Initial State

- WIP at window start = 0; no cases in progress at t0; no cases excluded from estimation (no censored cases).

## 9. Spec Decisions & Assumptions (recorded in `simulation_spec.json`)

1. Only the 15 observed resources modelled; all capacity 1.
2. 24/37 mid-window stops modelled as **early exits** (not truncation) — every one ends in a `complete` transition 113–4,839 s before window end.
3. Early exits include both failed-last-operation cases (418/401) and cases stopping after a successful step; the log does not distinguish the reason.
4. WF_104 routing is provisional (no complete case; longest partial sequence, early_exit_p = 1.0).
5. hbw = priority queue (store_empty_bucket ≻ unload); vgr = FIFO; all other classes default FIFO (no contention observed).
6. Release = open but bursty (12 bursts; gap mean 418.8 s; burst size mean 3.08).
7. 4 concurrent (previous, next) pairs modelled as intra-case concurrency.
8. Retries are new activity instances; the 5 failed instances are retained.

## 10. Open Questions

- **Early-exit semantics:** 65% of cases never reach `/hbw/store`. Are these scrap/rework-outflow, deliberate test aborts, or a second (unlogged) exit path? The per-variant early-exit probabilities rest on 2–6 cases each and will dominate any throughput KPI.
- **WF_104:** no complete case observed — is its 23-step sequence the true routing, or did all 3 cases abort before completion?
- **hbw priority:** is the store_empty_bucket ≻ unload priority a fixed rule, or an artifact of bucket availability (e.g. no empty bucket to unload until one is stored)?
- **Bursty releases:** do bursts correspond to batch orders (e.g. a tray of workpieces released together)? If so, the burst size distribution (1–9) is a batch-size distribution, not an arrival artifact.
- **Optional steps** (WF_102 wt, WF_103 punch_recesses, WF_105 get_empty_bucket at 50%): are these conditional on a quality/parameter check (e.g. `parameters` column) or random?
