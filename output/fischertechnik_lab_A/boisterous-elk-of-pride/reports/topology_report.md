# Topology Report — fischertechnik_lab_A / boisterous-elk-of-pride

**Window:** 2021-07-06 15:08:27.914 → 16:01:31.117 UTC (horizon 3183.2 s ≈ 53 min)
**Data:** 576 rows / 192 activity instances / 18 cases / 9 variants / 20 activities / 15 resources (lifecycle layout: scheduled → start → complete)
**Spec sections written:** `window`, `resources`, `variants`, `control_policies`, `initial_state`, `assumptions` (see `simulation_spec.json`)

---

## 1. Resources

15 concrete machines, all capacity 1. Suffix `_1`/`_2` = shop floor.

| Class | Machines | Activities observed on class | Notes |
|---|---|---|---|
| hbw (bucket warehouse) | hbw_1, hbw_2 | /hbw/unload, /hbw/store, /hbw/get_empty_bucket, /hbw/store_empty_bucket | **Priority queue** (see §4.2); dominant bottleneck for waiting |
| vgr (vision-guided robot) | vgr_1, vgr_2 | /vgr/pick_up_and_transport | FIFO; most-used class (55 steps) |
| mm (machine milling/drilling) | mm_1, mm_2 | /mm/mill, /mm/deburr, /mm/drill, /mm/transport_from_to | |
| ov (oven) | ov_1, ov_2 | /ov/burn, /ov/temper | |
| wt (work table) | wt_1, wt_2 | /wt/pick_up_and_transport | |
| sm (sorting machine) | sm_1, sm_2 | /sm/sort, /sm/transport | |
| dm (drill machine) | dm_2 only | /dm/lower, /dm/cylindrical_drill | single-floor |
| hw (human workstation) | hw_1 only | /hw/human_review | single-floor |
| pm (punch machine) | pm_1 only | /pm/punch_recesses, /pm/punch_gill, /pm/punch_ribbing | single-floor |

Routing pattern: early steps of a case run on floor `_2` (hbw_2, vgr_2, ov_2, wt_2, mm_2, sm_2, dm_2), later steps on floor `_1` (vgr_1, hbw_1, mm_1, sm_1, wt_1, pm_1, hw_1) — the two floors are used in sequence per case, not as interchangeable parallel copies.

## 2. Variants & Routing

9 variants (`process_model_id`), 18 released cases. Variant shares (share of released cases, all 18): WF_101/102/103/105/1106/1107 = 2 cases each (0.1333), WF_104/108/109 = 1 case each (0.0667).

| Variant | Cases | Completed | Main sequence (complete cases) | Early exit |
|---|---|---|---|---|
| WF_101 | 2 | 1 | unload → vgr → store_empty_bucket → vgr → **ov/burn → ov/temper** → mm/mill → mm/deburr → sm/sort → vgr → hw/human_review → vgr → get_empty_bucket → vgr → **store** | 50% after 12 steps (after /hw/human_review) |
| WF_102 | 2 | 1 | unload → vgr → wt → mm/drill → sm/transport → dm/lower → store_empty_bucket → vgr → hw/human_review → vgr → get_empty_bucket → vgr → **store** | 50% after 10 steps (after /hw/human_review) |
| WF_103 | 2 | 0 | unload → vgr → store_empty_bucket → vgr → ov/burn → ov/temper → wt → mm/mill → mm/deburr → sm/transport → pm/punch_recesses → vgr → hw/human_review → get_empty_bucket (partial) | 100% (after 13 or 14 steps) |
| WF_104 | 1 | 0 | vgr → store_empty_bucket → ov/burn → wt → mm/mill → sm/sort → vgr → vgr → wt → mm/deburr → sm/transport → pm/punch_gill → vgr → hw/human_review → get_empty_bucket (partial; no /hbw/unload observed) | 100% after 15 steps |
| WF_105 | 2 | 0 | unload → vgr → store_empty_bucket → vgr → ov/burn → wt → mm/deburr → sm/sort → vgr → hw/human_review → get_empty_bucket → vgr (partial) | 100% (after 9 or 12 steps) |
| WF_108 | 1 | 0 | unload → vgr → store_empty_bucket → ov/burn → wt → mm/drill → mm/deburr → sm/sort → vgr → vgr → hw/human_review → vgr → get_empty_bucket (partial) | 100% after 13 steps |
| WF_109 | 1 | 0 | unload → vgr → store_empty_bucket → vgr → ov/burn → ov/temper → wt → mm/mill → mm/deburr → sm/transport → pm/punch_ribbing → vgr → hw/human_review → get_empty_bucket (partial) | 100% after 14 steps |
| WF_1106 | 2 | 1 | unload → vgr → ov/burn → wt → get_empty_bucket → mm/transport_from_to → sm/transport → dm/cylindrical_drill → vgr → hw/human_review → vgr → get_empty_bucket → vgr → **store** | 50% after 9 steps |
| WF_1107 | 2 | 0 | unload → vgr → store_empty_bucket → vgr → ov/burn → wt → mm/drill → sm/transport → pm/punch_ribbing → vgr → hw/human_review → vgr → get_empty_bucket (partial) | 100% (after 3 or 13 steps) |

Common skeleton: `/hbw/unload` (first activity, hbw_2) → vgr transport → bucket handling (hbw) → variant-specific machining (ov/wt/mm/sm/pm/dm) → `/hw/human_review` (hw_1) → `/hbw/get_empty_bucket` (hbw_1) → vgr → `/hbw/store` (terminal, hbw_1).

**Confidence caveat (autonomous decision):** only 3 of 18 cases are complete (WF_101, WF_102, WF_1106). Sequences for the other 6 variants are the longest observed *partial* sequences and their early-exit probabilities (1.0) reflect 1–2 cases each — low confidence, flagged in spec `assumptions`.

## 3. Censoring

- **Right-censored (3):** WF_104_21, WF_108_18, WF_109_16 — last activity ends 0–43 s before window end. Excluded from routing/variant-mix estimation; recorded in `initial_state.excluded_from_estimation`.
- **Left-censored (0):** no case started before window start.
- **Initial WIP at window start: 0** → `initial_state.wip_at_start = 0`, no in-progress cases to seed.
- **12 cases end mid-process well inside the window** (gaps to window end 175–2102 s; verified that each case's last instance is a fully completed scheduled→start→complete triple). These are **genuine early exits** (scrap/abandonment after a successful or failed step, e.g. after /hw/human_review or /hbw/get_empty_bucket), not truncation — modelled via per-variant `early_exit_probability` / `early_exit_after_n_steps`.

## 4. Control Logic

### 4.1 Release control — open, bursty
- 18 releases; max WIP 12, time-averaged WIP 7.09 (4.1% of time at max).
- **Two-regime arrivals:** 7 bursts of size 1–8 (mean 2.57); within-burst IAT mean 1.59 s (median 0.91 s), between-burst gap mean 377.5 s (median 299 s). Gap-to-burst ratio 237.
- **No completion-triggered release:** 0% of releases within 5 s / 30 s of a completion (lift 0.0 vs chance).
- → `release_rule = "open (bursty releases)"`; model a burst/gap arrival process, not a mixed-mean IAT and not a WIP cap.

### 4.2 Queue discipline — hbw priority, everything else FIFO
- **hbw: FIFO rejected.** Over 34 decision points: activity-priority rule agrees 97.1% vs FIFO 55.9%. Learned priority: `/hbw/store` > `/hbw/store_empty_bucket` > `/hbw/get_empty_bucket` > `/hbw/unload`. Dominant overtaking: store_empty_bucket over unload (55 overtakes). → `simpy.PriorityResource` for hbw with that order.
- **vgr: FIFO** (100% agreement over 10 decision points).
- All other classes (dm, hw, mm, ov, pm, sm, wt) had no mixed-activity decision points → FIFO by default.

### 4.3 Waiting-time causes
- Overall mean wait 79.1 s (p90 139.4 s); 64.4% of waiting is *extraneous* (resource idle while case waits → hand-off/transport/release timing), 20.2% contention, 15.4% prioritization.
- hbw: mean wait 289 s (p90 923.6 s) — the system's dominant delay; 18% contention + 18% prioritization (consistent with the priority queue), 64% extraneous.
- vgr: 46% contention (real queueing on the robot), 54% extraneous.
- mm/ov/wt/dm/hw/pm/sm: 100% extraneous — these machines are never the bottleneck; their small waits (2.5–6.8 s mean) are scheduling/hand-off latency.

### 4.4 Intra-case concurrency
- 50% of cases have ≥1 overlapping step pair; 0.72 overlapping steps per case (1.67 per completed case) — material.
- **Modelled pair:** `/hbw/store_empty_bucket` → `/ov/burn` (overlap in 4 cases, mean overlap 38.7 s): the oven is called while the bucket is still being stored. Marked `concurrent_with_previous: true` on /ov/burn in WF_104 and WF_108.
- Other pairs (store_empty_bucket || vgr, 3 cases; vgr || get_empty_bucket, 2 cases; etc.) fall below the ≥20%-of-cases threshold and are not modelled as concurrent.

## 5. Failures (context, not topology)

8 of 192 instances failed (7× HTTP 418 "precondition not met", 1× HTTP 401 "not authorised"); each was retried as a new instance of the same case (e.g. /vgr/pick_up_and_transport occurs 2–5× per case). The topology treats instances independently; failure/retry modelling is a later-phase concern.

## 6. Decisions & Open Questions (autonomous mode — answered from evidence)

1. **Are the 12 interior-stopping cases truncation?** No — verified last instance fully complete and 175–2102 s before window end. Treated as early exits.
2. **Is hbw FIFO?** No — 97.1% vs 55.9% agreement; priority queue adopted.
3. **Is release WIP-capped or completion-triggered?** No evidence for either (0% completion-triggered; WIP at release varies 0–11 with no cap pattern); open bursty arrivals adopted.
4. **Are steps strictly sequential?** No — store_empty_bucket || burn overlap is material and physically plausible (oven pre-heated/called while bucket stored); modelled as concurrent.
5. **Open (unresolvable from data):** per-variant routing for the 6 variants without a complete case is a partial-sequence estimate; early-exit probabilities rest on 1–2 cases. A longer observation window would be needed to confirm full routings and exit rates.
6. **Open:** the 64% "extraneous" waiting (resource idle while case waits) suggests a central dispatcher with hand-off latency; its exact mechanism (e.g. fixed transport/setup delay) is a phase-3 fitting question, not a topology one.
