# Topology Report — fischertechnik_lab_C

**Window:** 2021-07-01 18:48:23 → 20:19:24 UTC (5,461.5 s ≈ 91 min)
**Data:** 1,137 rows = 379 activity instances × 3 lifecycle rows (scheduled/start/complete); 37 cases, 21 activities, 15 resources, 9 variants.
**Case lifecycle:** first activity `/hbw/unload` (release), terminal activity `/hbw/store` (completion).

---

## 1. Resources

15 single-server machines across two shop floors (suffix `_1` = floor 1, `_2` = floor 2). No evidence of parallel service on any machine.

| Resource | Class | Floor | Role (activities served) | Instances |
|---|---|---|---|---|
| hbw_1 | hbw | 1 | `/hbw/get_empty_bucket`, `/hbw/store` | 81 |
| hbw_2 | hbw | 2 | `/hbw/unload`, `/hbw/store_empty_bucket` | 213 |
| vgr_1 | vgr | 1 | `/vgr/pick_up_and_transport` | 204 |
| vgr_2 | vgr | 2 | `/vgr/pick_up_and_transport` | 108 |
| ov_1 | ov | 1 | `/ov/burn`, `/ov/temper` | 66 |
| ov_2 | ov | 2 | `/ov/burn` | 54 |
| mm_1 | mm | 1 | `/mm/mill`, `/mm/deburr`, `/mm/transport_from_to` | 66 |
| mm_2 | mm | 2 | `/mm/drill`, `/mm/deburr`, `/mm/transport_from_to` | 57 |
| sm_1 | sm | 1 | `/sm/sort`, `/sm/transport` | 45 |
| sm_2 | sm | 2 | `/sm/sort`, `/sm/transport` | 51 |
| wt_1 | wt | 1 | `/wt/pick_up_and_transport` | 42 |
| wt_2 | wt | 2 | `/wt/pick_up_and_transport` | 45 |
| dm_2 | dm | 2 | `/dm/drill`, `/dm/cylindrical_drill`, `/dm/lower` | 30 |
| pm_1 | pm | 1 | `/pm/punch_gill`, `/pm/punch_recesses`, `/pm/punch_ribbing` | 24 |
| hw_1 | hw | 1 | `/hw/human_review` | 51 |

Note: `dm` and `pm` exist only on floor 2 / floor 1 respectively; `hw` only on floor 1.

## 2. Variant Routing

Variant mix (share of released cases, n=37): WF_1106 0.162, WF_102 0.135, WF_103 0.135, WF_101 0.108, WF_105 0.108, WF_1107 0.108, WF_104 0.081, WF_108 0.081, WF_109 0.081.

All variants share the same skeleton:
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → [variant-specific machining on floor 1 or 2] → `/hw/human_review` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`.

| Variant | p | Steps (main seq.) | Main-seq. share | Early-exit p | Early-exit points (after n steps) |
|---|---|---|---|---|---|
| WF_101 | 0.108 | 16 | 0.50 | 0.50 | `/hbw/unload` failure (0) |
| WF_102 | 0.135 | 14 | 0.50 | 0.60 | `/vgr` success (6), `/mm/drill` success (8), `/vgr` success (12) |
| WF_103 | 0.135 | 17 | 0.50 | 0.60 | `/vgr` failure (3), `/vgr` success (4), `/hw/human_review` success (12) |
| WF_104 | 0.081 | 23 (partial, no complete case) | — | 1.00 | `/vgr` failure (6), `/vgr` success (15), `/sm/sort` success (23) |
| WF_105 | 0.108 | 14 | 0.50 | 0.50 | `/sm/sort` success (8) |
| WF_108 | 0.081 | 15 | 1.00 | 0.667 | `/vgr` success (7), `/sm/sort` success (9) |
| WF_109 | 0.081 | 17 | 1.00 | 0.333 | `/mm/deburr` success (8) |
| WF_1106 | 0.162 | 14 | 1.00 | 0.833 | `/dm/drill` success (7/8), `/dm/cylindrical_drill` success (7/8) |
| WF_1107 | 0.108 | 14 | 1.00 | 0.75 | `/hbw/unload` success (1), `/pm/punch_gill` success (3), `/vgr` failure (8) |

Variant-specific machining blocks (between `store_empty_bucket` and `human_review`):
- **Floor-1 family** (ov_1/wt_1/mm_1/sm_1/pm_1): WF_101 (burn→temper→mill→deburr→sort), WF_103 (burn→temper→mill→deburr→transport→punch_recesses), WF_105 (burn→deburr→sort), WF_109 (burn→temper→mill→deburr→transport→punch_ribbing), WF_1107 (burn→transport→punch_gill).
- **Floor-2 family** (ov_2/wt_2/mm_2/sm_2/dm_2): WF_102 (burn→drill→transport→lower), WF_104 (burn→sort→deburr→transport→punch_gill→…→mill→sort, longest observed), WF_108 (burn→drill→deburr→sort), WF_1106 (burn→transport→transport→drill).

Conditional branches observed in complete cases (modelled as step probability 0.5):
- WF_102: `/wt/pick_up_and_transport` present in 1 of 2 complete cases (0.5); one case also skips the second `/vgr` hop after `store_empty_bucket`.
- WF_103: `/pm/punch_recesses` present in 1 of 2 (0.5).
- WF_105: `/hbw/get_empty_bucket` present in 1 of 2 (0.5).
- WF_101: both complete cases contain all steps (the two sequences differ only in the ordering of the final `/vgr` hops) → no branch.

**Early exits:** 24 of 37 cases stop mid-process well inside the window (last event 113 s–4,839 s before window end) without `/hbw/store`. These are modelled as early exits (scrap/abandonment), not window truncation. Most exits follow a *successful* step (e.g. after `/sm/sort`, `/dm/drill`, `/vgr/pick_up_and_transport`), consistent with a quality gate or manual decision; a few follow a failed step (5 failures total: 3× HTTP 418 precondition not met, 2× HTTP 401 not authorised).

## 3. Censoring Summary

- **Left-censored (started before window):** 0. **Right-censored (cut by window end):** 0. **Initial WIP at window start:** 0.
- **Complete cases:** 13 (contain `/hbw/store`). **Incomplete interior cases:** 24 → modelled as early exits.
- Consequence: routing, step presence and variant mix are estimated from the 13 complete cases only; arrival/service-time estimation may use all 37 cases.
- Complete-case flow times: 567 s–1,735 s (median ≈ 1,191 s).

## 4. Control Logic

### 4.1 Queue discipline (test_dispatching_rules, 80 decision points)
- **hbw: FIFO rejected.** FIFO agreement 50.8% vs. case_age 100% and learned activity_priority 100% over 65 decision points. Top overtaking: `/hbw/store_empty_bucket` chosen over waiting `/hbw/unload` (122 overtakes). → Modelled as **priority queue** with order `[/hbw/store_empty_bucket, /hbw/unload]` (simpy.PriorityResource).
- **vgr: FIFO** (100% agreement over 15 decision points).
- All other classes (dm, hw, mm, ov, pm, sm, wt): no contention observed (0% contention share) → FIFO by default.

### 4.2 Waiting-time decomposition (379 steps, mean wait 53.3 s)
- Overall: 25.5% contention, 22.5% prioritization (overtaking), 52.0% extraneous (resource idle while case waited → hand-off/transport/release delay).
- **hbw** is the bottleneck: mean wait 177.9 s (p90 643.4 s); 26.1% of its waiting is caused by later-enabled steps overtaking (non-FIFO), 50.5% extraneous. `/hbw/unload` alone: mean wait 465.1 s (p90 832.1 s) — new cases queue behind in-process bucket handling.
- **vgr**: mean wait 19.4 s, 52.9% contention (genuine FIFO queueing), 47.1% extraneous.
- ov/wt/dm/hw/mm/pm/sm: 100% extraneous waiting (≤ 6.5 s mean) — delays are upstream, not at the machine.

### 4.3 Release control (detect_release_control, 37 releases)
- **Verdict: open (bursty releases).** No WIP cap (WIP at release: mean 5.0, max 8, max WIP 9, time-avg 6.07) and no completion-triggered release (within-5 s lift 3.34, within-30 s lift 0.75).
- Arrivals are two-regime: **12 bursts** (mean size 3.08, burst IAT mean 1.97 s) separated by **gaps** (mean 418.8 s, min 33.3 s, max 989.3 s). Model the burst/gap process, not the mixed mean IAT (129.3 s).

### 4.4 Intra-case concurrency (detect_intra_case_concurrency)
- 81.1% of cases have overlapping steps; 1.05 overlapping steps per case (1.46 in complete cases) → the process is **not a strictly sequential chain**.
- Material overlapping pairs (next step requested before previous releases its resource):
  - `/hbw/store_empty_bucket` → `/ov/burn` (17 cases, mean overlap 35.5 s)
  - `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` (13 cases, mean overlap 28.8 s)
  - `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` (5 cases, 17.2 s)
  - `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` (4 cases, 22.3 s)
- Modelled as concurrent pairs: the two `store_empty_bucket` pairs (≥ 20% of cases); the two smaller pairs are noted but not modelled (below the materiality threshold).

## 5. Assumptions & Open Questions

Assumptions recorded in the spec (`assumptions` section):
1. All 15 machines single-server; floor from `_1`/`_2` suffix.
2. 24 interior-incomplete cases = early exits (scrap/abandonment), not truncation.
3. Routing/variant mix from 13 complete cases only.
4. hbw priority queue `[/hbw/store_empty_bucket, /hbw/unload]`; vgr FIFO; others FIFO by default.
5. Open release with burst/gap arrival process (burst IAT 1.97 s, gap IAT 418.8 s, burst size 3.08).
6. Concurrency only for the two `store_empty_bucket` pairs.
7. Failures/retries (5 instances, HTTP 418/401) not modelled in this phase — deferred.
8. Two zero-duration `/hw/human_review` instances kept as observed.
9. Simulation starts with WIP = 0.

Open questions (best assumptions made, per task instruction):
- **Early-exit semantics:** most exits follow a *successful* step (e.g. after `/sm/sort`, `/dm/drill`). Is this a quality-gate rejection, a manual stop, or missing log data? The spec models them as variant-specific early exits with the observed probabilities.
- **WF_104 has no complete case** (3/3 early-exited); its 23-step "main sequence" is the longest partial sequence and may be truncated. Its routing is the least certain in the spec.
- **hbw priority vs. case_age:** both rules fit 100%; the spec uses the activity-priority form (store_empty_bucket before unload) because it is directly implementable and matches the 122 observed overtakes.
- **Extraneous waiting (52% overall):** idle-resource waiting (hand-off/transport/release) is not modelled as a separate delay; it will emerge from the bursty release process and sequential step chaining.
- **Failure/retry model** (418 precondition, 401 not authorised) is left to a later phase.
