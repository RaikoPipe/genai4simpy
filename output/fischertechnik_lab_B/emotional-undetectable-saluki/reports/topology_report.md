# Topology Report — Fischertechnik Lab

## 1. Dataset Overview

| Property | Value |
|---|---|
| Source | `eventlog.parquet` |
| Shape | 1383 rows × 20 columns (461 activity instances × 3 lifecycle transitions) |
| Cases (workpieces) | 38 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 (`process_model_id`) |
| Observation window | 2021-06-30 15:24:34 → 17:23:18 (~99 min, 5943.7 s) |
| Outcomes | 452 success (98.05%), 9 failure (1.95%) |

## 2. Censoring / Window Edge Analysis

| Metric | Value |
|---|---|
| Complete cases | 14 / 38 (36.8%) |
| Right-censored | 0 |
| Left-censored | 0 |
| Incomplete interior (early exits) | 24 cases |
| Initial WIP at window start | 0 |
| Inferred first activity | `/hbw/unload` |
| Inferred terminal activity | `/hbw/store` |

**Key finding:** 24 cases end inside the window without reaching `/hbw/store`. These are NOT window truncation artifacts — they are genuine early exits (scrap, abandonment, or human-review rejection). Routing and variant-mix estimates use only the 14 complete cases.

## 3. Resources

| Resource | Class | Capacity | Notes |
|---|---|---|---|
| `hbw_1` | hbw | 1 | High-bay warehouse (storage side) |
| `hbw_2` | hbw | 1 | High-bay warehouse (unloading side) |
| `vgr_1` | vgr | 1 | Vertical gripper robot (inner loop) |
| `vgr_2` | vgr | 1 | Vertical gripper robot (outer loop) |
| `mm_1` | mm | 1 | Milling machine (inner loop) |
| `mm_2` | mm | 1 | Milling machine (outer loop) |
| `ov_1` | ov | 1 | Oven (inner loop) |
| `ov_2` | ov | 1 | Oven (outer loop) |
| `wt_1` | wt | 1 | Water tank (inner loop) |
| `wt_2` | wt | 1 | Water tank (outer loop) |
| `sm_1` | sm | 1 | Sorting machine (inner loop) |
| `sm_2` | sm | 1 | Sorting machine (outer loop) |
| `pm_1` | pm | 1 | Punching machine |
| `dm_2` | dm | 1 | Drilling machine |
| `hw_1` | hw | 1 | Human workstation |

**Resource architecture:** The lab has two parallel processing loops (inner = `_1` resources, outer = `_2` resources). All resources have capacity 1.

## 4. Variant Routing

### 4.1 Variant Mix (from complete cases)

| Variant | Share (all cases) | Share (complete) | Completed | Early exit prob. |
|---|---|---|---|---|
| WF_101 | 15.8% | 14.3% | 2/6 | 66.7% |
| WF_102 | 13.2% | 14.3% | 2/5 | 60.0% |
| WF_103 | 13.2% | — | 0/5 | 100% |
| WF_104 | 13.2% | 14.3% | 2/5 | 60.0% |
| WF_105 | 10.5% | 14.3% | 2/4 | 50.0% |
| WF_108 | 7.9% | 14.3% | 2/3 | 33.3% |
| WF_109 | 10.5% | — | 0/4 | 100% |
| WF_1106 | 10.5% | 14.3% | 2/4 | 50.0% |
| WF_1107 | 5.3% | 14.3% | 2/2 | 0% |

### 4.2 Routing Sequences (main sequences from complete cases)

**WF_101** (16 steps, 100% main sequence share):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport → /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/sort → /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store`

**WF_102** (13 steps, 50% main; 1 alternative with `/hbw/store_empty_bucket` after first transport):
`/hbw/unload → /vgr/pick_up_and_transport → /ov/burn → /wt/pick_up_and_transport → /mm/drill → /sm/transport → /dm/lower → /vgr/pick_up_and_transport → /hw/human_review → /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store`

**WF_103** (13 steps, no complete cases — longest partial path):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport → /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/transport → /pm/punch_recesses → /vgr/pick_up_and_transport → /hw/human_review`

**WF_104** (19 steps, 50% main; 1 alternative without `/hbw/store_empty_bucket`):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn → /wt/pick_up_and_transport → /mm/mill → /sm/sort → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /wt/pick_up_and_transport → /mm/deburr → /sm/transport → /pm/punch_gill → /vgr/pick_up_and_transport → /hw/human_review → /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store`

**WF_105** (14 steps, 50% main; 1 alternative with different vgr sequence near end):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport → /ov/burn → /wt/pick_up_and_transport → /mm/deburr → /sm/sort → /vgr/pick_up_and_transport → /hw/human_review → /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store`

**WF_108** (15 steps, 100% main):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn → /wt/pick_up_and_transport → /mm/drill → /mm/deburr → /sm/sort → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store`

**WF_109** (13 steps, no complete cases — longest partial path):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport → /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/transport → /pm/punch_ribbing → /vgr/pick_up_and_transport → /hw/human_review`

**WF_1106** (14 steps, 50% main; 1 alternative with `/mm/transport_from_to` instead of `/mm/mill`):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn → /wt/pick_up_and_transport → /mm/mill → /sm/transport → /dm/cylindrical_drill → /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store`

**WF_1107** (15 steps, 50% main; 1 alternative with `/mm/mill` + `/pm/punch_recesses`):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport → /ov/burn → /wt/pick_up_and_transport → /mm/transport_from_to → /sm/transport → /pm/punch_ribbing → /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store`

### 4.3 Early Exit Points

| Variant | Early exit probability | Exit after (activity → prob.) |
|---|---|---|
| WF_101 | 66.7% | `/hw/human_review` (75%), `/vgr/pick_up_and_transport` (25%) |
| WF_102 | 60.0% | `/hw/human_review` (33%), `/vgr/pick_up_and_transport` failure (33%), `/hbw/unload` failure (33%) |
| WF_103 | 100% | `/hw/human_review` (80%), `/ov/burn` (20%) |
| WF_104 | 60.0% | `/hw/human_review` (33%), `/ov/burn` (33%), `/hbw/unload` failure (33%) |
| WF_105 | 50.0% | `/sm/sort` (100%) |
| WF_108 | 33.3% | `/hw/human_review` (100%) |
| WF_109 | 100% | `/hw/human_review` (100%) |
| WF_1106 | 50.0% | `/hw/human_review` (50%), `/dm/cylindrical_drill` (50%) |
| WF_1107 | 0% | — |

### 4.4 Optional Steps

- `/hbw/store_empty_bucket`: Present in 50% of WF_102 and WF_104 complete cases (conditional storage step)
- `/mm/mill` vs `/mm/transport_from_to`: Variant in WF_1106 and WF_1107 (routing alternatives)
- `/pm/punch_ribbing` vs `/pm/punch_recesses`: Variant in WF_1107

## 5. Control Logic

### 5.1 Queue Discipline

| Resource Class | Best Rule | FIFO Agreement | Decision |
|---|---|---|---|
| **hbw** | case_age (98.5%) / activity_priority (97%) | **50%** — REJECTED | Priority queue with order: `/hbw/store` > `/hbw/get_empty_bucket` > `/hbw/store_empty_bucket` > `/hbw/unload` |
| **vgr** | FIFO (100%) | 100% | FIFO |

**hbw priority rationale:** The high-bay warehouse prioritizes completion-related activities (`/hbw/store`, `/hbw/get_empty_bucket`) over new arrivals (`/hbw/unload`). This is consistent with a "finish-before-start" policy. The dominant overtaking pattern is `/hbw/store_empty_bucket` chosen over waiting `/hbw/unload` (110 occurrences).

### 5.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| hbw | 144.8 | 28.4% | **29.3%** | 42.3% |
| vgr | 23.0 | 55.6% | 0% | 44.4% |
| All others | 1.9–6.1 | 0% | 0% | 100% |

**Key findings:**
- **hbw**: 29% of waiting is due to prioritization (later-enabled steps overtaking). This confirms the non-FIFO queue discipline.
- **vgr**: 55.6% contention (true queueing), 44.4% extraneous (hand-off delays).
- **All other resources**: 100% extraneous waiting — delays are not caused by resource contention but by hand-off/transport/release control.

### 5.3 Release Control

| Metric | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Max WIP | 9 |
| Time-averaged WIP | 5.92 |
| WIP at release (mean ± std) | 5.0 ± 2.3 |
| Number of bursts | 14 |
| Mean burst size | 2.7 |
| Burst IAT (mean) | 2.4 s |
| Gap IAT (mean) | 394.7 s |
| Completion-triggered (within 30s) | 28.9% (lift 1.7x over chance) |

**Interpretation:** Arrivals come in bursts of 2–9 cases spaced ~2.4 s apart, with long gaps (~395 s) between bursts. While 28.9% of releases occur within 30 s of a completion (suggesting some completion-triggered behavior), the overall pattern is best modeled as open bursty arrivals.

### 5.4 Intra-Case Concurrency

| Metric | Value |
|---|---|
| Cases with overlap | 68.4% |
| Steps with overlap | 8.0% |
| Overlapping steps per completed case | 1.57 |

**Top overlapping pairs:**

| Previous Activity | Next Activity | Count | Mean Overlap (s) |
|---|---|---|---|
| `/hbw/store_empty_bucket` | `/ov/burn` | 12 | 35.8 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 11 | 26.5 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 6 | 32.6 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 24.8 |
| `/hbw/store_empty_bucket` | `/wt/pick_up_and_transport` | 3 | 22.8 |

**Interpretation:** The next step is often requested before the previous step releases its resource. This is physically plausible: while the high-bay warehouse stores a bucket, the oven can already start heating. Model these as concurrent SimPy processes.

## 6. Summary of Spec Decisions

| Decision | Value | Evidence Source |
|---|---|---|
| Terminal activity | `/hbw/store` | detect_censoring |
| First activity | `/hbw/unload` | detect_censoring |
| Resources | 15 concrete resources, 9 classes | discover_variant_routings |
| Variants | 9 variants with probabilities from all cases | discover_variant_routings |
| Early exits | Modeled per variant | discover_variant_routings |
| hbw queue | Priority (case_age/activity_priority) | test_dispatching_rules (FIFO 50%) |
| vgr queue | FIFO | test_dispatching_rules (FIFO 100%) |
| Release rule | Open (bursty) | detect_release_control |
| Concurrency | 5 concurrent pairs | detect_intra_case_concurrency |
| Initial WIP | 0 | detect_censoring |

## 7. Assumptions

1. Failure/rework is modeled as retry-on-same-resource with a delay (per context file guidance).
2. Truncated cases (e.g. WF_102_16 single event) are excluded from routing estimation; only cases terminating immediately after a failure with no recovery are excluded.
3. Storage steps (`get_empty_bucket` → `store`) are conditional/optional but captured in variant sequences where observed.
4. Variants WF_103 and WF_109 have 100% early exit probability (no complete cases observed); their sequences are the longest observed partial paths.
5. Arrivals follow a bursty pattern: 14 bursts with mean size 2.7, burst IAT ~2.4 s, gap IAT ~395 s.
6. hbw resource class uses priority queue discipline (case_age/activity_priority) with order: `/hbw/store` > `/hbw/get_empty_bucket` > `/hbw/store_empty_bucket` > `/hbw/unload`.
7. vgr resource class uses FIFO queue discipline (100% agreement).
8. Intra-case concurrency exists for 5 activity pairs; next steps may be requested before previous steps release their resource.
