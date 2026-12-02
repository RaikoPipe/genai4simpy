# Topology & Control-Logic Report — Fischertechnik Lab B

**Dataset:** `eventlog_cleaned.parquet` — 1,383 rows, 461 activity instances, 38 cases, 9 variants, 20 activities, 15 resources.
**Window:** 2021-06-30 15:24:34.013 → 17:03:37.726 UTC (horizon 5,943.7 s ≈ 99.1 min).
**Layout:** lifecycle (scheduled → start → complete per instance). First activity `/hbw/unload`, terminal activity `/hbw/store`.

---

## 1. Resources (15 concrete, 9 classes)

| Resource | Class | Capacity | Activities served (observed) |
|---|---|---|---|
| hbw_1 | hbw | 1 | /hbw/get_empty_bucket (15), /hbw/store (14), /hbw/store_empty_bucket (1) |
| hbw_2 | hbw | 1 | /hbw/unload (38), /hbw/store_empty_bucket (36) |
| vgr_1 | vgr | 1 | /vgr/pick_up_and_transport (85) |
| vgr_2 | vgr | 1 | /vgr/pick_up_and_transport (42) |
| wt_1 | wt | 1 | /wt/pick_up_and_transport (27) |
| wt_2 | wt | 1 | /wt/pick_up_and_transport (14) |
| ov_1 | ov | 1 | /ov/burn (21), /ov/temper (14) |
| ov_2 | ov | 1 | /ov/burn (12) |
| mm_1 | mm | 1 | /mm/mill (15), /mm/deburr (21), /mm/transport_from_to (1) |
| mm_2 | mm | 1 | /mm/mill (4), /mm/deburr (4), /mm/drill (7), /mm/transport_from_to (2) |
| sm_1 | sm | 1 | /sm/sort (10), /sm/transport (13) |
| sm_2 | sm | 1 | /sm/sort (6), /sm/transport (8) |
| dm_2 | dm | 1 | /dm/cylindrical_drill (4), /dm/lower (4) |
| pm_1 | pm | 1 | /pm/punch_gill (3), /pm/punch_recesses (5), /pm/punch_ribbing (5) |
| hw_1 | hw | 1 | /hw/human_review (30) |

**Resource assignment is deterministic per (variant, step-position).** For every dual-resource activity, a given (variant, occurrence) used exactly one concrete resource across all cases (0 mixed rows). E.g. `/ov/burn` is always ov_1 for WF_101/103/105/109/1107 and always ov_2 for WF_102/104/108/1106. The spec therefore pins a single resource per step (not a random split). This is a *routing variant* in the sense that different variants/positions map to different machines, but it is not stochastic within a (variant, position).

---

## 2. Variant Routing (9 variants, from COMPLETE cases)

Variant mix (share of released cases, n=38): WF_101 0.158, WF_102 0.132, WF_103 0.132, WF_104 0.132, WF_105 0.105, WF_109 0.105, WF_1106 0.105, WF_108 0.079, WF_1107 0.053.

| Variant | Cases | Completed | Main seq length | Main-seq share | Early-exit P | Early-exit after (steps) |
|---|---|---|---|---|---|---|
| WF_101 | 6 | 2 | 16 | 1.0 | 0.667 | 12 (0.75), 15 (0.25) |
| WF_102 | 5 | 2 | 13 | 0.5 | 0.60 | 0 (0.33), 8 (0.33), 10 (0.33) |
| WF_103 | 5 | 0 | 13* | — | 1.0 | 5 (0.2), 13 (0.8) |
| WF_104 | 5 | 2 | 19 | 0.5 | 0.60 | 0 (0.33), 4 (0.33), 14 (0.33) |
| WF_105 | 4 | 2 | 14 | 0.5 | 0.50 | 8 (1.0) |
| WF_108 | 3 | 2 | 15 | 1.0 | 0.333 | 10 (1.0) |
| WF_109 | 4 | 0 | 13* | — | 1.0 | 13 (1.0) |
| WF_1106 | 4 | 2 | 14 | 0.5 | 0.50 | 8 (0.5), 10 (0.5) |
| WF_1107 | 2 | 2 | 15 | 0.5 | 0.0 | — |

\* WF_103 and WF_109 have **no complete case**; their "main sequence" is the longest observed (partial) sequence and is truncated at `/hw/human_review` (the step where all their cases stop). Their true terminal steps (get_empty_bucket → store) are inferred from the sibling variants but are not directly observed.

**Common skeleton:** every variant starts `/hbw/unload` (hbw_2) → `/vgr/pick_up_and_transport` (vgr_2) → (optional `/hbw/store_empty_bucket`, hbw_2) → … → `/hw/human_review` (hw_1) → (optional `/hbw/get_empty_bucket`, hbw_1) → `/hbw/store` (hbw_1). The middle differs per variant (mill/deburr/sort vs drill/transport/lower vs punch_gill/recesses/ribbing vs cylindrical_drill, etc.).

**Alternative complete-case sequences (captured as sub-types, per context "capture ALL observed variants"):**
- **WF_102** (1 of 2 complete): inserts `/hbw/store_empty_bucket` (hbw_2) after the 2nd vgr step (main omits it).
- **WF_104** (1 of 2 complete): omits `/hbw/store_empty_bucket` (main includes it).
- **WF_105** (1 of 2 complete): reorders the tail — `/hbw/get_empty_bucket` then two `/vgr` steps then `/hbw/store` (main: get_empty_bucket → vgr → vgr → store, i.e. same set, minor ordering).
- **WF_1106** (1 of 2 complete): uses `/mm/transport_from_to` (mm_1) **instead of** `/mm/mill` (mm_2) at the same position.
- **WF_1107** (1 of 2 complete): uses `/mm/mill` (mm_1) + `/pm/punch_recesses` **instead of** `/mm/transport_from_to` (mm_1) + `/pm/punch_ribbing`.

> **Structural note:** WF_1106 and WF_1107 differ from their main sequence by a *different activity* at the same position, not just a different resource. A single linear per-variant step list (the spec's current form) cannot express both alternatives simultaneously. The spec encodes the **main** sequence for each variant; the alternatives are documented here and should be added as separate variant sub-types (e.g. WF_1106a/WF_1106b) in a later phase. This is the one place the spec is a simplification of the observed routing.

**Optional/conditional steps** (present in only a subset of complete cases): `/hbw/store_empty_bucket` (WF_102 0.5, WF_104 0.5), `/mm/mill` vs `/mm/transport_from_to` (WF_1106 0.5/0.5), `/pm/punch_ribbing` vs `/pm/punch_recesses` (WF_1107 0.5/0.5). These are captured in the main sequence where they are the majority path.

---

## 3. Censoring / Window Edges

- **Initial WIP at window start: 0** — no case overlaps the window start; simulation starts empty.
- **Right-censored (cut by window end): 0.** **Left-censored: 0.**
- **24 cases end inside the window without the terminal `/hbw/store`** — these are **not** window truncation (all end well before 17:03:37). They are **early exits** (abandonment/scrap) and are modelled via per-variant `early_exit_probability` / `early_exit_after_n_steps`.
- **14 complete cases** (reach `/hbw/store`) are used for routing/variant-mix estimation.

**Failure-terminated cases (3):** WF_102_16 (fails `/vgr` after 9 steps), WF_102_17 (fails `/hbw/unload` at step 1), WF_104_9 (fails `/hbw/unload` at step 1). All terminate immediately after a failure with no recovery → modelled as early exits, not excluded as truncation.

> **Context discrepancy:** the context states "WF_102_16 single event is a truncation artifact." The data contradicts this: WF_102_16 has **9 completed steps** and ends on a `/vgr/pick_up_and_transport` **failure** at 16:10:46 (well inside the window). It is treated as a real failure-termination (early exit), consistent with the data, not a single-event truncation.

---

## 4. Control Logic

### 4.1 Queue discipline (test_dispatching_rules, by resource)
- **hbw: FIFO REJECTED.** Best rule **case_age** (98.5% agreement) ≈ activity_priority (97%), vs FIFO 50%, over 66 decision points. Dominant overtaking: `/hbw/store_empty_bucket` chosen over waiting `/hbw/unload` (110×). **Model as a priority queue** with order `[/hbw/store, /hbw/get_empty_bucket, /hbw/store_empty_bucket, /hbw/unload]` (simpy.PriorityResource).
- **vgr: FIFO consistent** (100% over 21 decisions). Model as FIFO.
- All other classes (dm, hw, mm, ov, pm, sm, wt) have negligible waiting and no overtaking signal → FIFO.

### 4.2 Waiting-time causes (decompose_waiting_times)
- Overall mean wait 41.0 s (p90 66.6 s); shares: contention 29.5%, prioritization 22.6%, extraneous 47.9%.
- **hbw** is the bottleneck: mean wait 144.8 s (p90 525.3 s); 28.3% of its waiting is **prioritization** (later-enabled steps overtaking) → confirms the non-FIFO queue. `/hbw/unload` alone has mean wait 385.6 s (p90 700 s).
- **vgr**: 50.5% of waiting is **extraneous** (resource idle while case waits → hand-off/transport/release delay), 49.5% contention.
- **ov, mm, wt, sm, pm, dm, hw**: ~100% extraneous — waiting is not caused by these resources (hand-off/transport/release control), not by queueing.

### 4.3 Release control (detect_release_control)
- **Verdict: open (bursty releases).** 38 releases, max WIP 9, time-avg WIP 5.91.
- **No WIP cap, no completion-trigger** (within-5s share 2.6%, lift 0.86 < 1; within-30s lift 1.39, weak).
- **Arrivals are bursty (two-regime):** 14 bursts, mean burst size 2.7 (range 1–9); burst IAT mean 2.4 s (cv 0.98); gap IAT mean 394.7 s (cv 0.91); gap-to-burst ratio 161.5. **Model a gap process between bursts + burst_size arrivals per burst** — do not use the mixed mean IAT (140.3 s) and do not drop the gaps as outliers.

### 4.4 Intra-case concurrency (detect_intra_case_concurrency)
- 68.4% of cases have ≥1 overlapping step; 1.57 overlapping steps per completed case (material, > 0.3 threshold). The model must **not** be a strictly sequential chain.
- **Concurrent (previous, next) pairs modelled** (next step requests its resource before the previous releases):
  1. `/hbw/store_empty_bucket` → `/ov/burn` (12 cases, mean overlap 34.5 s)
  2. `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` (11 cases, 25.3 s)
  3. `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` (6 cases, 31.4 s)
  4. `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` (5 cases, 20.7 s)
- Physically plausible: a follow-up transport/machine is called while the bucket-handling step still runs.

### 4.5 Failure / rework
- 9 failed instances total. **Retry-on-same-resource observed:** WF_104_8 (2× failure → success on `/wt/pick_up_and_transport`), WF_109_6 and WF_1107_7 (1× failure → success on `/wt/pick_up_and_transport`). Modelled as retry-on-same-resource with a delay.
- 3 cases terminate after a failure with no recovery (see §3) → early exits.

---

## 5. Spec Sections Written

- **window:** t0 2021-06-30T15:24:34.013Z, horizon 5943.71 s, first `/hbw/unload`, terminal `/hbw/store`.
- **resources:** 15 concrete resources, capacity 1 each, grouped into 9 classes.
- **variants:** 9 variants with per-step activity, fixed resource, concurrency flags, early-exit distributions (main sequences).
- **control_policies:** hbw = priority (order above), vgr = fifo, release = open (bursty), 4 concurrent pairs.
- **initial_state:** wip_at_start 0, no cases in progress, none excluded.
- **assumptions:** 11 recorded modelling assumptions (see spec).

`check_spec_against_evidence` returned **no deviations** from the deterministic discovery evidence.

---

## 6. Open Questions

**QUESTIONS FOR USER**
1. **WF_1106 / WF_1107 alternative activities:** these variants use a *different activity* at the same position in half their complete cases (WF_1106: `/mm/mill` vs `/mm/transport_from_to`; WF_1107: `/mm/transport_from_to`+`/pm/punch_ribbing` vs `/mm/mill`+`/pm/punch_recesses`). The spec currently encodes only the main sequence per variant. Should I split these into separate sub-variant types (WF_1106a/b, WF_1107a/b) with 0.5/0.5 routing, or keep the main sequence and treat the alternative as a routing variant to be handled in a later phase?
2. **WF_102_16 truncation claim:** the context calls it a "single-event truncation artifact," but the data shows 9 completed steps ending in a `/vgr` failure inside the window. I treated it as a real failure-termination (early exit). Confirm this is the intended interpretation.
3. **hbw priority vs case_age:** the best rule is case_age (98.5%) with activity_priority (97%) nearly equivalent. I modelled it as an activity-priority queue (store > get_empty_bucket > store_empty_bucket > unload). Is an activity-priority queue acceptable, or should the model use case-age (oldest-case-first) dispatching for hbw?
4. **Bursty release modelling:** releases are open but strongly bursty (14 bursts, size up to 9, gaps up to 1337 s). Should the arrival process be modelled as a two-regime burst/gap process (recommended), or is a simpler open/Poisson arrival acceptable for this phase?
5. **WF_103 / WF_109 have no complete case** (all stop at `/hw/human_review`). Their terminal steps (get_empty_bucket → store) are inferred from sibling variants, not observed. Is it acceptable to model them as early-exit-only variants (P=1.0 stop after human_review), or should the inferred tail be included?
