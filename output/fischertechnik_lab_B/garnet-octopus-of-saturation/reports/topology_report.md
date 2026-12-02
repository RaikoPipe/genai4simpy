# Topology Report — Fischertechnik Lab B

## 1. Dataset Overview

| Property | Value |
|----------|-------|
| Source | `eventlog_cleaned.parquet` |
| Shape | 1383 rows × 11 columns (cleaned) |
| Activity Instances | 461 |
| Cases (workpieces) | 38 |
| Unique Activities | 20 |
| Unique Resources | 15 |
| Time Span | 2021-06-30T15:24:34 → 2021-06-30T17:03:17 (~5944 s) |
| Outcomes | 452 success, 9 failure |

## 2. Observation Window & Censoring

| Property | Value |
|----------|-------|
| Window start (t0) | 2021-06-30T15:24:34.013477+00:00 |
| Horizon | 5943.7 s |
| Inferred first activity | `/hbw/unload` |
| Inferred terminal activity | `/hbw/store` |
| Right-censored cases | 0 |
| Left-censored cases | 0 |
| Initial WIP at window start | 0 |
| Complete cases | 14 / 38 |
| Incomplete interior cases | 24 |

**Key finding**: 24 cases end inside the window without reaching `/hbw/store`. These are NOT window truncation artifacts — they are **early exits** (scrap, abandonment, or cases that stop after human review). Routing and variant-mix estimates must use complete cases only.

### Variant Mix (Complete Cases Only)

| Variant | Share (all) | Share (complete) | Completed |
|---------|-------------|------------------|-----------|
| WF_101 | 15.8% | 14.3% | 2/6 |
| WF_102 | 13.2% | 14.3% | 2/5 |
| WF_103 | 13.2% | — | 0/5 |
| WF_104 | 13.2% | 14.3% | 2/5 |
| WF_105 | 10.5% | 14.3% | 2/4 |
| WF_108 | 7.9% | 14.3% | 2/3 |
| WF_109 | 10.5% | — | 0/4 |
| WF_1106 | 10.5% | 14.3% | 2/4 |
| WF_1107 | 5.3% | 14.3% | 2/2 |

## 3. Resources

| Resource | Class | Capacity | Role |
|----------|-------|----------|------|
| hbw_1 | hbw | 1 | Loading/unloading station (bucket operations) |
| hbw_2 | hbw | 1 | Loading/unloading station (unload/store_empty_bucket) |
| vgr_1 | vgr | 1 | Vertical gripper robot (transport) |
| vgr_2 | vgr | 1 | Vertical gripper robot (transport) |
| wt_1 | wt | 1 | Water table (transport) |
| wt_2 | wt | 1 | Water table (transport) |
| mm_1 | mm | 1 | Milling machine (mill, deburr, transport) |
| mm_2 | mm | 1 | Milling machine (mill, drill) |
| ov_1 | ov | 1 | Oven (burn, temper) |
| ov_2 | ov | 1 | Oven (burn) |
| sm_1 | sm | 1 | Sorting machine (sort, transport) |
| sm_2 | sm | 1 | Sorting machine (sort, transport) |
| pm_1 | pm | 1 | Punching machine (punch_gill, punch_recesses, punch_ribbing) |
| dm_2 | dm | 1 | Drilling machine (lower, cylindrical_drill) |
| hw_1 | hw | 1 | Human workstation (human_review) |

## 4. Variant Routings

### WF_101 (15.8% — 16 steps, early_exit: 66.7%)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport → /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/sort → /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store
```
- Early exits: after `/hw/human_review` (75%), after `/vgr/pick_up_and_transport` (25%)
- Resources: hbw_2 → vgr_2 → hbw_2 → vgr_1 → ov_1 → ov_1 → wt_1 → mm_1 → mm_1 → sm_1 → vgr_1 → hw_1 → hbw_1 → vgr_1 → vgr_1 → hbw_1

### WF_102 (13.2% — 13 steps, early_exit: 60%)
```
/hbw/unload → /vgr/pick_up_and_transport → /ov/burn → /wt/pick_up_and_transport → /mm/drill → /sm/transport → /dm/lower → /vgr/pick_up_and_transport → /hw/human_review → /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store
```
- Alternative sequence (1 case): includes `/hbw/store_empty_bucket` after first transport
- Early exits: after `/hbw/unload` failure (33%), after `/vgr/pick_up_and_transport` failure (33%), after `/hw/human_review` (33%)
- Resources: hbw_2 → vgr_2 → ov_2 → wt_2 → mm_2 → sm_2 → dm_2 → vgr_1 → hw_1 → vgr_1 → hbw_1 → vgr_1 → hbw_1

### WF_103 (13.2% — 13 steps, early_exit: 100% — no complete cases)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport → /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/transport → /pm/punch_recesses → /vgr/pick_up_and_transport → /hw/human_review
```
- All cases exit after `/hw/human_review` (80%) or `/ov/burn` (20%)
- Longest observed partial sequence (no complete cases)

### WF_104 (13.2% — 19 steps, early_exit: 60%)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn → /wt/pick_up_and_transport → /mm/mill → /sm/sort → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /wt/pick_up_and_transport → /mm/deburr → /sm/transport → /pm/punch_gill → /vgr/pick_up_and_transport → /hw/human_review → /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store
```
- Alternative sequence (1 case): omits `/hbw/store_empty_bucket`
- Early exits: after `/hbw/unload` failure (33%), after `/ov/burn` (33%), after `/hw/human_review` (33%)

### WF_105 (10.5% — 14 steps, early_exit: 50%)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport → /ov/burn → /wt/pick_up_and_transport → /mm/deburr → /sm/sort → /vgr/pick_up_and_transport → /hw/human_review → /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store
```
- Early exits: after `/sm/sort` (100% of early exits)

### WF_108 (7.9% — 15 steps, early_exit: 33%)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn → /wt/pick_up_and_transport → /mm/drill → /mm/deburr → /sm/sort → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store
```
- Early exits: after `/hw/human_review` (100% of early exits)

### WF_109 (10.5% — 13 steps, early_exit: 100% — no complete cases)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport → /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/transport → /pm/punch_ribbing → /vgr/pick_up_and_transport → /hw/human_review
```
- All cases exit after `/hw/human_review`
- Longest observed partial sequence (no complete cases)

### WF_1106 (10.5% — 14 steps, early_exit: 50%)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn → /wt/pick_up_and_transport → /mm/mill → /sm/transport → /dm/cylindrical_drill → /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store
```
- Alternative sequence (1 case): `/mm/transport_from_to` instead of `/mm/mill`
- Early exits: after `/dm/cylindrical_drill` (50%), after `/hw/human_review` (50%)

### WF_1107 (5.3% — 15 steps, early_exit: 0%)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport → /ov/burn → /wt/pick_up_and_transport → /mm/transport_from_to → /sm/transport → /pm/punch_ribbing → /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store
```
- Alternative sequence (1 case): `/mm/mill` + `/pm/punch_recesses` instead of `/mm/transport_from_to` + `/pm/punch_ribbing`
- All cases complete successfully

## 5. Control Logic

### 5.1 Queue Discipline

| Resource Class | Decision Points | Best Rule | Agreement | FIFO Rejected? |
|---------------|-----------------|-----------|-----------|----------------|
| hbw | 66 | case_age / activity_priority | 98.5% / 97% | **Yes** (50%) |
| vgr | 21 | FIFO | 100% | No |
| Other | — | FIFO (default) | — | No contention |

**hbw priority order** (learned from overtaking patterns):
1. `/hbw/store` (highest priority)
2. `/hbw/get_empty_bucket`
3. `/hbw/store_empty_bucket`
4. `/hbw/unload` (lowest priority)

The dominant overtaking pattern: `/hbw/store_empty_bucket` chosen over waiting `/hbw/unload` (110 occurrences). This means completed cases are prioritized for storage over new case unloading.

### 5.2 Waiting Time Decomposition

| Resource Class | Steps | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---------------|-------|---------------|------------|----------------|------------|
| hbw | 104 | 144.8 | 27.5% | 28.3% | 44.2% |
| vgr | 127 | 23.0 | 49.5% | 0% | 50.5% |
| mm | 54 | 4.9 | 0% | 0% | 100% |
| ov | 47 | 5.0 | 0% | 0% | 100% |
| wt | 41 | 4.7 | 0% | 0% | 100% |
| sm | 37 | 2.3 | 0% | 0% | 100% |
| hw | 30 | 2.9 | 0% | 0% | 100% |
| dm | 8 | 2.3 | 0% | 0% | 100% |
| pm | 13 | 1.9 | 0% | 0% | 100% |

**Overall**: 29.5% contention, 22.6% prioritization, 47.9% extraneous (hand-off/transport delays).

Only `hbw` and `vgr` show material contention. All other resources have 100% extraneous waiting (delays are caused by upstream hand-offs, not resource busy-ness).

### 5.3 Release Control

| Property | Value |
|----------|-------|
| Verdict | **Open (bursty releases)** |
| Max WIP | 9 |
| Time-averaged WIP | 5.91 |
| WIP at release (mean ± std) | 5.0 ± 2.3 |
| Number of bursts | 14 |
| Mean burst size | 2.7 |
| Burst IAT (mean) | 2.4 s |
| Gap IAT (mean) | 394.7 s |
| Completion-triggered (within 30s) | 23.7% (lift: 1.39 over chance) |

Releases come in bursts of 1–9 cases (mean 2.7), with long gaps (~395 s) between bursts. Within bursts, cases arrive every ~2.4 s. This is NOT completion-triggered (no significant lift over chance at 5s). Model as a two-regime arrival process.

### 5.4 Intra-Case Concurrency

| Overlapping Pair | Count | Mean Overlap (s) |
|-----------------|-------|------------------|
| `/hbw/store_empty_bucket` → `/ov/burn` | 12 | 34.5 |
| `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` | 11 | 25.3 |
| `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` | 6 | 31.4 |
| `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` | 5 | 20.7 |
| `/hbw/store_empty_bucket` → `/wt/pick_up_and_transport` | 3 | 21.7 |

- 68.4% of cases have at least one overlapping step pair
- 8% of all steps overlap in time
- 1.57 overlapping steps per completed case

**Interpretation**: The next step is requested before the previous one releases its resource. This is physically plausible — e.g., while the hbw is still storing the empty bucket, the oven burn process is already being initiated. Model these as concurrent SimPy processes.

## 6. Failure Events

9 failures observed across 38 cases (452 success / 9 failure). Failures occur at:
- `/hbw/unload` — cases that fail here exit immediately (early exit at step 0)
- `/vgr/pick_up_and_transport` — cases that fail here exit immediately

Failed cases are captured as early exits in the variant definitions. No retry-on-same-resource pattern was observed in the data (failed cases do not re-enter the same activity).

## 7. Modelling Assumptions

1. All resources have capacity 1 (single-server queues).
2. hbw uses priority queue discipline with order: store > get_empty_bucket > store_empty_bucket > unload.
3. vgr uses FIFO queue discipline.
4. All other resource classes default to FIFO (no material contention observed).
5. Release pattern is open with bursty arrivals (two-regime: burst IAT ~2.4s, gap IAT ~395s, mean burst size 2.7).
6. Intra-case concurrency for 3 step pairs (see §5.4).
7. Early exits are modelled as probabilistic termination points.
8. WF_103 and WF_109 have no complete cases; their sequences are longest observed partials.
9. No initial WIP at window start.
10. The storage sub-process (`get_empty_bucket` → `store`) is conditional and appears only in complete cases.

## 8. Open Questions

1. **WF_103 and WF_109 completeness**: These variants have 0 complete cases. Their main sequences are the longest observed partials. Do these variants truly always exit early (e.g., after human review), or is this a data collection artifact?
2. **Early exit semantics**: Most early exits occur after `/hw/human_review`. Is this a quality gate where rejected workpieces are scrapped, or are they sent to a rework loop not captured in this dataset?
3. **Failure handling**: 9 failures observed. Failed cases exit immediately with no retry. Is this the intended behavior, or should failures trigger rework loops?
4. **Bursty arrivals**: The gap IAT (~395s) is much longer than the burst IAT (~2.4s). Is this a batch release pattern (e.g., orders released in groups), or is it driven by upstream production?
