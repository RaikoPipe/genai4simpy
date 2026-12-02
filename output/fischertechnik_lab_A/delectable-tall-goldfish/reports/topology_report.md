# Topology Report — Fischertechnik Lab A

## 1. Observation Window

| Parameter | Value |
|---|---|
| Start (t0) | 2021-07-06T15:08:27.914751+00:00 |
| Horizon | 3183.2 s (~53 min) |
| First activity | `/hbw/unload` |
| Terminal activity | `/hbw/store` |

## 2. Censoring Summary

| Category | Count | Cases |
|---|---|---|
| Complete (full lifecycle) | 3 | WF_101_31, WF_102_32, WF_1106_21 |
| Right-censored (cut by window end) | 3 | WF_104_21, WF_108_18, WF_109_16 |
| Incomplete interior | 12 | All remaining cases |
| Left-censored | 0 | — |

**Key decision**: Per the authoritative context, the end-of-process warehouse-return sequence (`hbw_1/get_empty_bucket` → vgr transport → `hbw_1/store`) is canonical for every variant. Cases that appear to stop before this sequence are attributed to time-window truncation, not early exits or scrap. This overrides the tool evidence which flags 12 interior-incomplete cases as potential early exits.

**Excluded from routing inference**: WF_104_21, WF_108_18, WF_109_16, WF_1107_17 (right-censored or incomplete).

## 3. Resources

| Resource | Class | Capacity | Role |
|---|---|---|---|
| hbw_1 | hbw | 1 | High-bay warehouse (line 1, storage) |
| hbw_2 | hbw | 1 | High-bay warehouse (line 2, raw material) |
| vgr_1 | vgr | 1 | VGR — subsequent transports (line 1) |
| vgr_2 | vgr | 1 | VGR — first transport from hbw_2 |
| ov_1 | ov | 1 | Laser cutter (line 1) |
| ov_2 | ov | 1 | Laser cutter (line 2) |
| mm_1 | mm | 1 | Milling machine (line 1) |
| mm_2 | mm | 1 | Milling/drilling machine (line 2) |
| sm_1 | sm | 1 | Sorting machine (line 1) |
| sm_2 | sm | 1 | Sorting machine (line 2) |
| pm_1 | pm | 1 | Punching machine (line 1) |
| dm_2 | dm | 1 | Drilling machine (line 2) |
| wt_1 | wt | 1 | Water tank (line 1) |
| wt_2 | wt | 1 | Water tank (line 2) |
| hw_1 | hw | 1 | Human workstation (shared) |

**VGR role assignment**: vgr_2 performs the first transport (from hbw_2), vgr_1 performs all subsequent transports. Cross-line variants (WF_104, WF_108) use vgr_2 for line-2 transports and vgr_1 for line-1 transports.

## 4. Variant Routing

All 9 variants have uniform probability (1/9 ≈ 0.1111). Each variant follows a distinct routing through the two processing lines.

### 4.1 Line 1 Variants

**WF_101** (15 steps) — Full line 1 processing with tempering
```
hbw_2/unload → vgr_2 → hbw_2/store_empty_bucket → [vgr_1 || concurrent]
→ ov_1/burn → ov_1/temper → mm_1/mill → mm_1/deburr → sm_1/sort
→ vgr_1 → hw_1/human_review → vgr_1 → hbw_1/get_empty_bucket → vgr_1 → hbw_1/store
```

**WF_103** (16 steps) — Line 1 with punching (recesses)
```
hbw_2/unload → vgr_2 → hbw_2/store_empty_bucket → [vgr_1 || concurrent]
→ ov_1/burn → ov_1/temper → wt_1 → mm_1/mill → mm_1/deburr → sm_1/transport
→ pm_1/punch_recesses → vgr_1 → hw_1/human_review → vgr_1
→ hbw_1/get_empty_bucket → vgr_1 → hbw_1/store
```

**WF_105** (13 steps) — Line 1 simplified (no milling, no tempering)
```
hbw_2/unload → vgr_2 → hbw_2/store_empty_bucket → [vgr_1 || concurrent]
→ ov_1/burn → wt_1 → mm_1/deburr → sm_1/sort → vgr_1
→ hw_1/human_review → vgr_1 → hbw_1/get_empty_bucket → vgr_1 → hbw_1/store
```

**WF_109** (16 steps) — Line 1 with tempering and punching (ribbing)
```
hbw_2/unload → vgr_2 → hbw_2/store_empty_bucket → [vgr_1 || concurrent]
→ ov_1/burn → ov_1/temper → wt_1 → mm_1/mill → mm_1/deburr → sm_1/transport
→ pm_1/punch_ribbing → vgr_1 → hw_1/human_review → vgr_1
→ hbw_1/get_empty_bucket → vgr_1 → hbw_1/store
```

**WF_1107** (15 steps) — Line 1 with drilling and punching (ribbing)
```
hbw_2/unload → vgr_2 → hbw_2/store_empty_bucket → [vgr_1 || concurrent]
→ ov_1/burn → wt_1 → mm_1/drill → sm_1/transport → pm_1/punch_ribbing
→ vgr_1 → hw_1/human_review → vgr_1 → hbw_1/get_empty_bucket → vgr_1 → hbw_1/store
```

### 4.2 Line 2 Variants

**WF_102** (13 steps) — Line 2 with drilling and lowering
```
hbw_2/unload → vgr_2 → wt_2 → mm_2/drill → sm_2/transport → dm_2/lower
→ hbw_2/store_empty_bucket → [vgr_1 || concurrent]
→ hw_1/human_review → vgr_1 → hbw_1/get_empty_bucket → vgr_1 → hbw_1/store
```

**WF_108** (15 steps) — Line 2 cross-line with drilling
```
hbw_2/unload → vgr_2 → hbw_2/store_empty_bucket → [ov_2 || concurrent]
→ ov_2/burn → wt_2 → mm_2/drill → mm_2/deburr → sm_2/sort
→ vgr_2 → vgr_1 → hw_1/human_review → vgr_1
→ hbw_1/get_empty_bucket → vgr_1 → hbw_1/store
```

**WF_1106** (14 steps) — Line 2 with cylindrical drilling (no store_empty_bucket)
```
hbw_2/unload → vgr_2 → ov_2/burn → wt_2 → hbw_1/get_empty_bucket
→ mm_2/transport_from_to → sm_2/transport → dm_2/cylindrical_drill
→ vgr_1 → hw_1/human_review → vgr_1 → hbw_1/get_empty_bucket → vgr_1 → hbw_1/store
```

### 4.3 Cross-Line Variant

**WF_104** (18 steps) — Two-stage design: line 2 → line 1
```
hbw_2/unload → vgr_2 → hbw_2/store_empty_bucket → [ov_2 || concurrent]
→ ov_2/burn → wt_2 → mm_2/mill → sm_2/sort → vgr_2 → vgr_1
→ wt_1 → mm_1/deburr → sm_1/transport → pm_1/punch_gill
→ vgr_1 → hw_1/human_review → vgr_1 → hbw_1/get_empty_bucket → vgr_1 → hbw_1/store
```

## 5. Control Logic

### 5.1 Queue Disciplines

| Resource Class | Discipline | Evidence |
|---|---|---|
| hbw | **Activity priority** | FIFO agreement: 55.9% (rejected). Best rule: activity_priority at 97.1% over 34 decisions. Priority order: `/hbw/store` > `/hbw/store_empty_bucket` > `/hbw/get_empty_bucket` > `/hbw/unload` |
| vgr | **FIFO** | FIFO agreement: 100% over 10 decisions |
| All others | FIFO (default) | No contention observed (0% contention share) |

### 5.2 Release Control

| Parameter | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Max WIP | 12 |
| Time-averaged WIP | 7.1 |
| Release pattern | Two-regime: bursts (mean IAT 1.6 s, burst size 2.6) separated by gaps (mean 377 s) |
| Completion-triggered | No (0% within 5 s of completion) |

Releases come in bursts of 1-8 cases, with long gaps between bursts. Not completion-triggered.

### 5.3 Intra-Case Concurrency

| Overlapping Pair | Count | Mean Overlap |
|---|---|---|
| `/hbw/store_empty_bucket` → `/ov/burn` | 4 | 39.8 s |
| `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` | 3 | 35.8 s |
| `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` | 2 | 30.5 s |

50% of cases exhibit at least one overlapping step pair. The dominant pattern is the next step being requested while `/hbw/store_empty_bucket` is still running. Modeled as `concurrent_with_previous=true` for the step immediately following `/hbw/store_empty_bucket`.

### 5.4 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| hbw | 289.0 | 19.1% | 18.1% | 62.8% |
| vgr | 26.4 | 51.6% | 0% | 48.4% |
| All others | ≤ 6.8 | 0% | 0% | 100% |

63% of hbw waiting occurs while the resource is idle (hand-off/transport delays). VGR contention (51.6%) is the only material queueing bottleneck.

### 5.5 Failure Handling

8 failure events observed (7× HTTP 418, 1× HTTP 401). Modeled as retryable: the operation retries and eventually succeeds, the workpiece continues its routing.

### 5.6 Sorting Ejection Position

Modeled as stochastic: uniform distribution over {1, 2, 3}.

## 6. Spec-Evidence Deviations

All deviations are justified by the authoritative context file:

| Deviation | Evidence | Justification |
|---|---|---|
| early_exit_probability = 0 for all variants | 12/18 cases stop mid-window | Context: warehouse-return sequence is canonical; absence is time-window truncation |
| Uniform variant mix (1/9 each) | Complete-case mix: WF_101/WF_102/WF_1106 only | Context: 9 variants with equal probability; complete-case evidence is too thin (n=3) |
| WF_104 starts with `/hbw/unload` | Observed data starts at `/vgr/pick_up_and_transport` | Context: canonical first activity for all variants |
| Warehouse-return ending added to 6 variants | Not observed in incomplete cases | Context: canonical ending for every variant |

## 7. Open Questions

1. **WF_104 missing `/hbw/unload`**: The observed data for WF_104_20 starts at `/vgr/pick_up_and_transport`. We added `/hbw/unload` as canonical first step. Confirm this is correct for the two-stage design.
2. **WF_1106 dual `/hbw/get_empty_bucket`**: This variant has two `/hbw/get_empty_bucket` calls (one mid-process, one at end). Confirm this is intentional.
3. **Burst release parameters**: The gap process (mean 377 s) and burst size (mean 2.6) should be validated against operational knowledge before use in simulation.
4. **hbw priority queue**: The learned priority order (`/hbw/store` > `/hbw/store_empty_bucket` > `/hbw/get_empty_bucket` > `/hbw/unload`) should be confirmed as intentional system behavior.
