# Topology & Control-Logic Report — fischertechnik_lab_C

**Window:** 2021-07-01 18:48:23 → 20:19:24 UTC (5,461.5 s ≈ 91 min) · **37 cases** · **379 activity instances** · **21 activities** · **15 resources**

## 1. Resource Inventory

15 concrete resources, all capacity 1, in 9 classes (prefix = class; suffix `_1`/`_2` = shop floor).

| Class | Resources | Activities served (instances) |
|---|---|---|
| hbw | hbw_1, hbw_2 | hbw_2: `/hbw/unload` (37), `/hbw/store_empty_bucket` (34) · hbw_1: `/hbw/get_empty_bucket` (14), `/hbw/store` (13) |
| vgr | vgr_1, vgr_2 | `/vgr/pick_up_and_transport` (vgr_1: 68, vgr_2: 36) |
| mm | mm_1, mm_2 | mm_1: `/mm/deburr` (14), `/mm/mill` (7), `/mm/transport_from_to` (1) · mm_2: `/mm/deburr` (5), `/mm/drill` (8), `/mm/mill` (4), `/mm/transport_from_to` (2) |
| ov | ov_1, ov_2 | ov_1: `/ov/burn` (14), `/ov/temper` (8) · ov_2: `/ov/burn` (18) |
| wt | wt_1, wt_2 | `/wt/pick_up_and_transport` (wt_1: 14, wt_2: 15) |
| sm | sm_1, sm_2 | sm_1: `/sm/sort` (6), `/sm/transport` (9) · sm_2: `/sm/sort` (7), `/sm/transport` (10) |
| dm | dm_2 | `/dm/drill` (4), `/dm/cylindrical_drill` (2), `/dm/lower` (4) |
| pm | pm_1 | `/pm/punch_gill` (4), `/pm/punch_recesses` (2), `/pm/punch_ribbing` (2) |
| hw | hw_1 | `/hw/human_review` (17) |

Activity→resource affinity is near-deterministic per variant (e.g. `/hbw/unload` always hbw_2, `/hbw/store` always hbw_1, `/hw/human_review` always hw_1). Where a step's class has two machines, the observed per-step split is used (e.g. WF_102 step 2: vgr_2 0.6 / vgr_1 0.4).

## 2. Censoring

- **Right-censored: 0, left-censored: 0** — no case overlaps the window start or end; initial WIP at t0 = 0.
- **13/37 cases complete** the full route to the terminal activity `/hbw/store`.
- **24/37 cases end mid-process** — verified to be **genuine early exits, not window truncation**:
  - every one ends on a clean `complete` row (20 success, 4 failure);
  - **none has a pending `scheduled` instance** for a next step (in complete cases the next step is scheduled within seconds of the previous completing, so a still-in-progress case would show a queued instance);
  - end times are scattered across the window — several cases stop >80 min before the window ends.
- Handling: early exits are modelled per variant with observed probabilities (below); routing/step-presence estimated from the 13 complete cases only.

## 3. Variant Routings

Variant probabilities from all 37 released cases. Main sequences from complete cases (WF_104 has none — see note).

| Variant | p (released) | cases | completed | route length | early-exit p | early-exit points (after n steps) |
|---|---|---|---|---|---|---|
| WF_1106 | 0.162 | 6 | 1 | 14 | 0.833 | `/dm/drill` (8), `/dm/cylindrical_drill` (7) |
| WF_102 | 0.135 | 5 | 2 | 14 | 0.600 | `/vgr/pick_up_and_transport` (6, 12), `/mm/drill` (8) |
| WF_103 | 0.135 | 5 | 2 | 17 | 0.600 | `/hw/human_review` (3), `/vgr/pick_up_and_transport` (4, 12) |
| WF_101 | 0.108 | 4 | 2 | 16 | 0.500 | `/hbw/unload` failure (0) |
| WF_105 | 0.108 | 4 | 2 | 14 | 0.500 | `/sm/sort` (8) |
| WF_1107 | 0.108 | 4 | 1 | 14 | 0.750 | `/hbw/unload` (1), `/pm/punch_gill` (3), `/vgr/pick_up_and_transport` (8) |
| WF_104 | 0.081 | 3 | 0 | 23* | 1.000* | `/vgr/pick_up_and_transport` (6), `/sm/sort` (15) |
| WF_108 | 0.081 | 3 | 1 | 15 | 0.667 | `/vgr/pick_up_and_transport` (7), `/sm/sort` (9) |
| WF_109 | 0.081 | 3 | 2 | 17 | 0.333 | `/mm/deburr` (8) |

\* WF_104 has **no complete case**; its 23-step sequence is the longest observed partial sequence and its early-exit probability is a degenerate small-sample estimate — treat as low-confidence.

**Common structure** (all variants): `/hbw/unload` (hbw_2) → `/vgr/pick_up_and_transport` (vgr_2) → `/hbw/store_empty_bucket` (hbw_2) → variant-specific machining block (ov burn/temper, mm mill/drill/deburr, dm drill/lower, pm punch, sm sort/transport, wt transport) → `/hw/human_review` (hw_1) → `/hbw/get_empty_bucket` (hbw_1) → `/vgr/pick_up_and_transport` (vgr_1) → `/hbw/store` (hbw_1). Variant branches: WF_101/103/105/109 use the floor-1 machining chain (ov_1/mm_1/sm_1); WF_102/104/108/1106 use floor-2 (ov_2/mm_2/sm_2/dm_2); WF_1107 mixes (ov_1, mm_1, sm_1, pm_1). `/vgr/pick_up_and_transport` legitimately repeats 2–8× per case as the inter-machine transport.

## 4. Failure / Retry Structure

- **5 failed instances** (of 379): 2× HTTP **401** (not authorised) at `/hbw/unload`, 3× HTTP **418** (precondition not met) at `/vgr/pick_up_and_transport`.
- **All 5 are terminal in-window**: each failed instance is the *last* instance of its case; **no retry instance of the same case+activity follows** (the documented retry-as-new-instance pattern never materialises in this window).
- The 401 unload failures coincide with step-0 early exits (WF_101 ×2, WF_1107 ×1); the 418 vgr failures coincide with step-4 early exits (WF_103, WF_1107, WF_104).
- **Decision:** no retry mechanism is modelled (none observed); failures are subsumed by the per-variant early-exit probabilities. Repeated same-activity instances per case are the route's legitimate repetition, not retries.

## 5. Dispatching / Queue Discipline

| Class | FIFO agreement | Best rule | Decision |
|---|---|---|---|
| **hbw** | **50.8% (rejected)** | case_age / activity_priority (100%) | **Priority queue**: `/hbw/store_empty_bucket` > `/hbw/unload` (122 overtakes) |
| vgr | 100% | FIFO | FIFO |
| dm, hw, mm, ov, pm, sm, wt | no overtaking observed | — | FIFO |

Waiting-time decomposition confirms: hbw has 26% of waiting from later-enabled steps overtaking (non-FIFO) and 50% while the resource is idle; `/hbw/unload` is the dominant wait source (mean 465 s, p90 832 s). All other classes: 100% extraneous or contention-only waiting.

## 6. Release Control

**Verdict: open, bursty releases** (no WIP cap, no completion-triggered release — completion-trigger lift 0.75 < 1).

- 37 releases in **12 bursts**, sizes [9, 1, 5, 5, 2, 2, 2, 1, 1, 5, 1, 3] (mean 3.08).
- Inter-burst gap: mean **418.8 s** (median 416.8 s, min 33.3 s, max 989.3 s).
- Intra-burst spacing: mean **1.97 s** (median 1.08 s).
- Max WIP 9, time-avg WIP 6.07; WIP at release mean 5.0 (no cap binding).
- **Decision:** model a burst/gap arrival process (gap process + burst size), never the mixed mean IAT (129 s).

## 7. Intra-Case Concurrency

81% of cases have ≥1 overlapping step pair (1.05 overlapping steps/case; 1.46 in completed cases). Four material (previous → next) pairs, modelled as concurrent:

| Previous | Next | Overlaps | Mean overlap |
|---|---|---|---|
| `/hbw/store_empty_bucket` | `/ov/burn` | 17 | 35.5 s |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 13 | 28.8 s |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 17.2 s |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 4 | 22.3 s |

Physically plausible: the follow-up resource is requested while the previous machine still works (hand-off overlap). The model must not be a strictly sequential step chain.

## 8. Initial State

WIP at window start = 0 (no events before t0); simulation starts empty. No cases excluded from estimation (no censored cases).

## 9. Decisions & Open Questions

**Decisions (autonomous run, logged in spec `assumptions`):**
1. 24 mid-process case endings = early exits (scrap/abandonment/failure), not truncation — evidence: clean `complete` endings, no pending scheduled instances, scattered end times.
2. No retry mechanism modelled — all 5 failures terminal in-window.
3. hbw = priority queue (`store_empty_bucket` > `unload`); all other classes FIFO.
4. Open bursty release (12 bursts; gap ≈ 419 s, burst spacing ≈ 2 s).
5. 4 concurrent (prev,next) pairs modelled as intra-case concurrency.
6. All 15 resources capacity 1.
7. Variant probabilities from all released cases; routings from complete cases only.

**Open questions (cannot be resolved from this window):**
1. **Why do 65% of cases exit early?** The exit points are scattered (unload, vgr transport, sort, drill, human review, deburr) with no single dominant cause. Is this intentional (lab test runs aborted), scrap/rework, or a data-collection artifact? The per-variant early-exit probabilities (0.33–1.0) are small-sample estimates (1–3 exits per variant) and should be revisited with a longer log.
2. **Are the 5 failures (401/418) expected to be retried in production?** The documented retry-as-new-instance pattern never appears in this window; if retries are normal, the failure→retry loop (and its delay) is missing from the model.
3. **WF_104 routing** is unverified (no complete case) — its 23-step sequence and 100% early-exit rate are low-confidence.
4. **hbw priority semantics**: the learned order `store_empty_bucket > unload` is equivalent to case-age (oldest case first) in this data; with only two hbw activities the two rules are indistinguishable. If more hbw activities appear, the priority list may need refinement.
5. **52% of waiting is "extraneous"** (resource idle while case waits), concentrated in `/hbw/unload` (mean 465 s). This is consistent with bursty release + the hbw priority queue, but a dedicated hand-off/release delay could not be ruled out — a Phase-3 timing question.
