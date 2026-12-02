# Topology Report — Fischertechnik Lab C

## 1. Observation Window

| Property | Value |
|---|---|
| Start (t₀) | 2021-07-01T18:48:23.227456+00:00 |
| Horizon | 5 461.5 s (~91 min) |
| End | 2021-07-01T20:19:24.734000+00:00 |
| Total cases | 37 |
| Complete cases | 13 |
| Incomplete (interior) cases | 24 |
| Right-censored | 0 |
| Left-censored (initial WIP) | 0 |

## 2. Censoring Summary

- **No edge censoring**: All 37 cases start and end within the observation window.
- **24 incomplete interior cases**: These cases stop mid-process well inside the window (not truncated by window edges). They represent genuine early exits (scrap, abandonment, rework loops).
- **13 complete cases**: Used for routing and variant-mix estimation.
- **Initial WIP = 0**: No cases were in progress at window start.

### Variant Mix

| Variant | All Cases (n) | All Cases (%) | Complete Cases (n) | Complete Cases (%) |
|---|---|---|---|---|
| WF_1106 | 6 | 16.2% | 1 | 7.7% |
| WF_102 | 5 | 13.5% | 2 | 15.4% |
| WF_103 | 5 | 13.5% | 2 | 15.4% |
| WF_101 | 4 | 10.8% | 2 | 15.4% |
| WF_105 | 4 | 10.8% | 2 | 15.4% |
| WF_1107 | 4 | 10.8% | 1 | 7.7% |
| WF_104 | 3 | 8.1% | 0 | — |
| WF_108 | 3 | 8.1% | 1 | 7.7% |
| WF_109 | 3 | 8.1% | 2 | 15.4% |

> **Note**: Routing and step presence are estimated from complete cases only. The variant mix for simulation uses the overall (all cases) proportions.

## 3. Resources

### 3.1 Resource Inventory

| Resource | Class | Capacity | Track | Role |
|---|---|---|---|---|
| hbw_1 | hbw | 1 | Track 1 (outbound) | Horizontal bucket warehouse — outbound operations |
| hbw_2 | hbw | 1 | Track 2 (inbound) | Horizontal bucket warehouse — inbound operations |
| vgr_1 | vgr | 1 | Shared (Track 1 focus) | Vertical gripper robot — transport |
| vgr_2 | vgr | 1 | Shared (Track 2 focus) | Vertical gripper robot — transport |
| ov_1 | ov | 1 | Track 1 | Oven — burn/temper |
| ov_2 | ov | 1 | Track 2 | Oven — burn |
| mm_1 | mm | 1 | Track 1 | Milling machine — mill/deburr/transport |
| mm_2 | mm | 1 | Track 2 | Milling machine — drill/deburr/transport |
| wt_1 | wt | 1 | Track 1 | Water treatment — pick up and transport |
| wt_2 | wt | 1 | Track 2 | Water treatment — pick up and transport |
| sm_1 | sm | 1 | Track 1 | Sorting machine — sort/transport |
| sm_2 | sm | 1 | Track 2 | Sorting machine — sort/transport |
| pm_1 | pm | 1 | Shared (Track 1) | Punching machine — punch_gill/punch_recesses/punch_ribbing |
| dm_2 | dm | 1 | Track 2 | Drilling machine — drill/lower/cylindrical_drill |
| hw_1 | hw | 1 | Shared | Human workstation — human review |

### 3.2 Resource Architecture

The system comprises **two parallel production tracks** linked by workpiece exchange:

- **Track 1**: ov_1, mm_1, wt_1, sm_1 (plus shared pm_1, hw_1)
- **Track 2**: ov_2, mm_2, wt_2, sm_2 (plus shared dm_2)

**Shared resources**:
- `pm_1` (punching machine): shop-floor-1 only, single instance
- `hw_1` (human workstation): shared, single instance
- `dm_2` (drilling machine): shop-floor-2 only, single instance
- `vgr_1`, `vgr_2`: inter-track transport robots (vgr_2 handles Track 2 inbound, vgr_1 handles Track 1 and post-processing)
- `hbw_1`, `hbw_2`: bucket warehouse (hbw_2 for inbound, hbw_1 for outbound)

## 4. Variant Routings

### 4.1 WF_101 (10.8% — 4 cases, 2 complete)

**Track**: 1 | **Steps**: 16 | **Early exit**: 50% (at /hbw/unload failure)

```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket
  → /vgr/pick_up_and_transport (concurrent) → /ov/burn → /ov/temper
  → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/sort
  → /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket
  → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store
```

**Resources**: hbw_2 → vgr_2 → hbw_2 → vgr_1 → ov_1 → ov_1 → wt_1 → mm_1 → mm_1 → sm_1 → vgr_1 → hw_1 → hbw_1 → vgr_1 → vgr_1 → hbw_1

### 4.2 WF_102 (13.5% — 5 cases, 2 complete)

**Track**: 2 | **Steps**: 14 | **Early exit**: 60% (at /vgr or /mm/drill)

```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket
  → /ov/burn (concurrent) → /wt/pick_up_and_transport → /mm/drill
  → /sm/transport → /dm/lower → /vgr/pick_up_and_transport
  → /hw/human_review → /hbw/get_empty_bucket
  → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store
```

**Resources**: hbw_2 → vgr_2(60%)/vgr_1(40%) → hbw_2 → ov_2 → wt_2 → mm_2 → sm_2 → dm_2 → vgr_1 → hw_1 → hbw_1 → vgr_1 → vgr_1 → hbw_1

### 4.3 WF_103 (13.5% — 5 cases, 2 complete)

**Track**: 1 | **Steps**: 17 | **Early exit**: 60% (at /hw, /vgr, or /vgr)

```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket
  → /vgr/pick_up_and_transport (concurrent) → /ov/burn → /ov/temper
  → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/transport
  → /pm/punch_recesses (optional, 50%) → /vgr/pick_up_and_transport
  → /hw/human_review → /hbw/get_empty_bucket
  → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store
```

**Resources**: hbw_2 → vgr_2 → hbw_2 → vgr_1 → ov_1 → ov_1 → wt_1 → mm_1 → mm_1 → sm_1 → pm_1 → vgr_1 → hw_1 → hbw_1 → vgr_1 → vgr_1 → hbw_1

### 4.4 WF_104 (8.1% — 3 cases, 0 complete)

**Track**: 2→1 (rework loop) | **Steps**: 23 | **Early exit**: 100%

> **Quality rework loop**: Failed human review → reprocessed. No complete cases; routing derived from longest partial sequence.

```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket
  → /ov/burn (concurrent) → /wt/pick_up_and_transport → /sm/sort
  → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport
  → /wt/pick_up_and_transport → /mm/deburr → /sm/transport
  → /pm/punch_gill → /vgr/pick_up_and_transport → /hw/human_review
  → /vgr/pick_up_and_transport → /hbw/store_empty_bucket
  → /ov/burn (concurrent) → /wt/pick_up_and_transport → /mm/mill
  → /sm/sort → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport
  → /vgr/pick_up_and_transport
```

### 4.5 WF_105 (10.8% — 4 cases, 2 complete)

**Track**: 1 | **Steps**: 14 | **Early exit**: 50% (at /sm/sort)

```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket
  → /vgr/pick_up_and_transport (concurrent) → /ov/burn
  → /wt/pick_up_and_transport → /mm/deburr → /sm/sort
  → /vgr/pick_up_and_transport → /hw/human_review
  → /vgr/pick_up_and_transport → /hbw/get_empty_bucket
  → /vgr/pick_up_and_transport → /hbw/store
```

### 4.6 WF_108 (8.1% — 3 cases, 1 complete)

**Track**: 2 | **Steps**: 15 | **Early exit**: 66.7% (at /vgr or /sm/sort)

```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket
  → /ov/burn (concurrent) → /wt/pick_up_and_transport → /mm/drill
  → /mm/deburr → /sm/sort → /vgr/pick_up_and_transport
  → /vgr/pick_up_and_transport → /hw/human_review
  → /vgr/pick_up_and_transport → /hbw/get_empty_bucket
  → /vgr/pick_up_and_transport → /hbw/store
```

### 4.7 WF_109 (8.1% — 3 cases, 2 complete)

**Track**: 1 | **Steps**: 17 | **Early exit**: 33.3% (at /mm/deburr)

```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket
  → /vgr/pick_up_and_transport (concurrent) → /ov/burn → /ov/temper
  → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/transport
  → /pm/punch_ribbing → /vgr/pick_up_and_transport → /hw/human_review
  → /hbw/get_empty_bucket → /vgr/pick_up_and_transport
  → /vgr/pick_up_and_transport → /hbw/store
```

### 4.8 WF_1106 (16.2% — 6 cases, 1 complete)

**Track**: 2 | **Steps**: 14 | **Early exit**: 83.3% (at /dm/drill or /dm/cylindrical_drill)

> **Conditional routing**: Single process model with dm/drill vs dm/cylindrical_drill as terminal machining step.

```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket
  → /ov/burn (concurrent) → /wt/pick_up_and_transport
  → /mm/transport_from_to → /sm/transport → /dm/drill
  → /vgr/pick_up_and_transport → /hw/human_review
  → /vgr/pick_up_and_transport → /hbw/get_empty_bucket
  → /vgr/pick_up_and_transport → /hbw/store
```

### 4.9 WF_1107 (10.8% — 4 cases, 1 complete)

**Track**: 1 | **Steps**: 14 | **Early exit**: 75% (at /pm/punch_gill, /vgr, or /hbw/unload)

```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket
  → /vgr/pick_up_and_transport (concurrent) → /ov/burn
  → /mm/transport_from_to → /sm/transport → /pm/punch_gill
  → /vgr/pick_up_and_transport → /hw/human_review
  → /hbw/get_empty_bucket → /vgr/pick_up_and_transport
  → /vgr/pick_up_and_transport → /hbw/store
```

## 5. Control Logic

### 5.1 Queue Disciplines

| Resource Class | Discipline | Evidence | Decision Points |
|---|---|---|---|
| **hbw** | **Priority** (case_age) | FIFO: 37.9% agreement; case_age: 98.9% | 87 |
| vgr | FIFO | 68.0% agreement | 25 |
| mm | FIFO | 100% agreement | 3 |
| ov | FIFO | — (no contention) | — |
| wt | FIFO | — (no contention) | — |
| sm | FIFO | — (no contention) | — |
| dm | FIFO | — (no contention) | — |
| pm | FIFO | — (no contention) | — |
| hw | FIFO | — (no contention) | — |

**hbw Priority Order** (learned from overtaking patterns):
1. `/hbw/store_empty_bucket` (highest priority)
2. `/hbw/store`
3. `/hbw/get_empty_bucket`
4. `/hbw/unload` (lowest priority)

**Top overtaking patterns at hbw**:
- `store_empty_bucket` chosen over waiting `unload`: 122 occurrences
- `store` chosen over waiting `unload`: 36 occurrences
- `get_empty_bucket` chosen over waiting `unload`: 34 occurrences

### 5.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | P90 Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|---|
| hbw | 177.9 | 643.4 | 23.5% | 26.1% | 50.5% |
| vgr | 19.4 | 58.4 | 52.9% | 0% | 47.1% |
| mm | 4.8 | 5.3 | 0% | 0% | 100% |
| ov | 5.0 | 5.8 | 0% | 0% | 100% |
| wt | 6.5 | 8.4 | 0% | 0% | 100% |
| sm | 2.5 | 3.3 | 0% | 0% | 100% |
| dm | 3.0 | 4.5 | 0% | 0% | 100% |
| pm | 3.2 | 5.3 | 0% | 0% | 100% |
| hw | 3.1 | 4.9 | 0% | 0% | 100% |

**Key findings**:
- **hbw**: 26% of waiting is caused by later-enabled steps overtaking (non-FIFO). 50% of waiting is extraneous (resource idle while case waits — hand-off/transport delay).
- **vgr**: 53% contention (resource busy), 47% extraneous. FIFO-consistent.
- **All other resources**: 100% extraneous waiting — delays are not caused by resource contention but by hand-off/transport/release control.

### 5.3 Release Control

| Property | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Total releases | 37 |
| Max WIP | 9 |
| Time-averaged WIP | 6.07 |
| WIP at release (mean ± std) | 5.03 ± 1.91 |
| Burst count | 12 |
| Mean burst size | 3.08 |
| Mean gap IAT | 418.8 s |
| Mean burst IAT | 1.97 s |

Releases come in **bursts** of ~3 cases spaced ~2 s apart, with gaps of ~419 s between bursts. Not completion-triggered (only 10.8% within 5s of completion, though 3.3× lift over chance).

### 5.4 Intra-Case Concurrency

| Metric | Value |
|---|---|
| Cases with overlap | 81.1% (30/37) |
| Overlapping steps per completed case | 1.46 |
| Share of steps overlapping | 10.3% |

**Top overlapping pairs**:

| Previous Activity | Next Activity | Count | Mean Overlap (s) |
|---|---|---|---|
| /hbw/store_empty_bucket | /ov/burn | 17 | 35.5 |
| /hbw/store_empty_bucket | /vgr/pick_up_and_transport | 13 | 28.8 |
| /vgr/pick_up_and_transport | /hbw/get_empty_bucket | 5 | 17.2 |
| /hbw/get_empty_bucket | /vgr/pick_up_and_transport | 4 | 22.3 |

**Modeling implication**: The next step is requested before the previous one releases its resource. Model `/hbw/store_empty_bucket` as concurrent with `/ov/burn` and `/vgr/pick_up_and_transport` (request next resource before releasing current).

## 6. Early Exits (Scrap/Abandonment)

| Variant | Early Exit Probability | Exit Points |
|---|---|---|
| WF_101 | 50% | /hbw/unload (failure) |
| WF_102 | 60% | /vgr/pick_up_and_transport, /mm/drill |
| WF_103 | 60% | /hw/human_review, /vgr/pick_up_and_transport |
| WF_104 | 100% | /vgr/pick_up_and_transport, /sm/sort (rework loop) |
| WF_105 | 50% | /sm/sort |
| WF_108 | 66.7% | /vgr/pick_up_and_transport, /sm/sort |
| WF_109 | 33.3% | /mm/deburr |
| WF_1106 | 83.3% | /dm/drill, /dm/cylindrical_drill |
| WF_1107 | 75% | /pm/punch_gill, /vgr/pick_up_and_transport, /hbw/unload |

> **Note**: Early exits represent genuine process termination (scrap, abandonment, rework) inside the observation window, not window truncation.

## 7. Activities Inventory

| Activity | Resource Class | Description |
|---|---|---|
| /hbw/unload | hbw_2 | Unload workpiece from bucket |
| /hbw/store_empty_bucket | hbw_2 | Store empty bucket |
| /hbw/get_empty_bucket | hbw_1 | Get empty bucket for finished workpiece |
| /hbw/store | hbw_1 | Store finished workpiece |
| /vgr/pick_up_and_transport | vgr_1/vgr_2 | Vertical gripper robot transport |
| /ov/burn | ov_1/ov_2 | Oven burn process |
| /ov/temper | ov_1 | Oven temper process |
| /wt/pick_up_and_transport | wt_1/wt_2 | Water treatment transport |
| /mm/mill | mm_1 | Milling |
| /mm/deburr | mm_1/mm_2 | Deburring |
| /mm/drill | mm_2 | Drilling |
| /mm/transport_from_to | mm_1/mm_2 | Milling machine transport |
| /sm/sort | sm_1/sm_2 | Sorting |
| /sm/transport | sm_1/sm_2 | Sorting machine transport |
| /pm/punch_gill | pm_1 | Punch gill pattern |
| /pm/punch_recesses | pm_1 | Punch recesses |
| /pm/punch_ribbing | pm_1 | Punch ribbing pattern |
| /dm/lower | dm_2 | Drilling machine lower operation |
| /dm/drill | dm_2 | Drilling machine drill |
| /dm/cylindrical_drill | dm_2 | Drilling machine cylindrical drill |
| /hw/human_review | hw_1 | Human quality review |

## 8. Key Modelling Decisions

1. **hbw priority queue**: FIFO rejected (37.9% agreement). Using `simpy.PriorityResource` with activity priority: store_empty_bucket > store > get_empty_bucket > unload.
2. **Intra-case concurrency**: `/hbw/store_empty_bucket` overlaps with `/ov/burn` (17 cases, 35.5s) and `/vgr/pick_up_and_transport` (13 cases, 28.8s). Modelled as concurrent resource requests.
3. **Bursty arrivals**: 12 bursts of mean size 3.1, separated by mean gap 418.8s. Modelled as open (bursty) release.
4. **Early exits**: Modelled as probabilistic termination at specific steps per variant.
5. **WF_104 rework loop**: Treated as quality rework (failed human review → reprocessed). No complete cases; routing from longest partial sequence.
6. **WF_1106 conditional routing**: Single process model with dm/drill vs dm/cylindrical_drill as terminal machining step.
7. **Two-track architecture**: Track 1 (ov_1/mm_1/wt_1/sm_1) and Track 2 (ov_2/mm_2/wt_2/sm_2) are separate capacity pools. pm_1 and hw_1 are shared; dm_2 is Track 2 only.

## 9. Evidence Sources

| Finding | Tool | Evidence File |
|---|---|---|
| Censoring | detect_censoring | evidence/detect_censoring.json |
| Variant routings | discover_variant_routings | evidence/discover_variant_routings.json |
| Queue disciplines | test_dispatching_rules | evidence/test_dispatching_rules.json |
| Waiting causes | decompose_waiting_times | evidence/decompose_waiting_times.json |
| Release control | detect_release_control | evidence/detect_release_control.json |
| Concurrency | detect_intra_case_concurrency | evidence/detect_intra_case_concurrency.json |
