# Topology Report — Fischertechnik Lab A

## 1. Observation Window

| Parameter | Value |
|---|---|
| Start (t0) | 2021-07-06T15:08:27.914751+00:00 |
| Horizon | 3183.2 s (~53 min) |
| First activity | `/hbw/unload` |
| Terminal activity | `/hbw/store` |
| Total cases | 18 |
| Complete cases | 3 (WF_101, WF_102, WF_1106) |
| Right-censored | 3 (WF_104_21, WF_108_18, WF_109_16) |
| Incomplete interior | 12 |
| Initial WIP | 0 |

**Censoring note:** Only 3/18 cases reach `/hbw/store` within the window. 12 cases end inside the window without the terminal activity. Per context-file guidance, these are attributed to window truncation (not real scrap/abandonment), and the end-of-process warehouse-return sequence is canonical for every variant.

## 2. Resources

| Resource | Class | Capacity | Notes |
|---|---|---|---|
| hbw_1 | hbw | 1 | Finished-goods warehouse (line 1) |
| hbw_2 | hbw | 1 | Raw-material warehouse (line 2) |
| hw_1 | hw | 1 | Human workstation |
| mm_1 | mm | 1 | Milling machine (line 1) |
| mm_2 | mm | 1 | Milling/drilling machine (line 2) |
| ov_1 | ov | 1 | Oven (line 1) |
| ov_2 | ov | 1 | Oven (line 2) |
| pm_1 | pm | 1 | Punch machine (line 1) |
| sm_1 | sm | 1 | Sorting machine (line 1) |
| sm_2 | sm | 1 | Sorting machine (line 2) |
| vgr_1 | vgr | 1 | VGR transporter (post-sorting) |
| vgr_2 | vgr | 1 | VGR transporter (first transport) |
| wt_1 | wt | 1 | Transport trolley (line 1) |
| wt_2 | wt | 1 | Transport trolley (line 2) |
| dm_2 | dm | 1 | Drilling machine (line 2) |

**VGR role-based assignment:** `vgr_2` performs the first transport from `hbw_2`; `vgr_1` performs all subsequent transports. Exceptions exist for WF_104 and WF_108 cross-line handoffs.

## 3. Variant Routing

9 variants, uniform mix (1/9 each). All variants share the canonical end-of-process sequence: `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`.

### 3.1 Variant Summary

| Variant | Probability | Steps | Line | Key Activities |
|---|---|---|---|---|
| WF_101 | 0.1111 | 15 | 1 | burn → temper → mill → deburr → sort → review |
| WF_102 | 0.1111 | 13 | 2 | transport → drill → transport → lower → review |
| WF_103 | 0.1111 | 16 | 1 | burn → temper → transport → mill → deburr → punch_recesses → review |
| WF_104 | 0.1111 | 18 | 2→1 | burn (line 2) → mill (line 2) → deburr (line 1) → punch_gill (line 1) → review |
| WF_105 | 0.1111 | 13 | 1 | burn → transport → deburr → sort → review |
| WF_108 | 0.1111 | 15 | 2 | burn → transport → drill → deburr → sort → review |
| WF_109 | 0.1111 | 16 | 1 | burn → temper → transport → mill → deburr → punch_ribbing → review |
| WF_1106 | 0.1111 | 14 | 2 | burn → transport → get_empty_bucket → transport → transport → cylindrical_drill → review |
| WF_1107 | 0.1111 | 15 | 1 | burn → transport → drill → transport → punch_ribbing → review |

### 3.2 Detailed Routing (per variant)

#### WF_101 (Line 1 — burn/temper/mill/deburr/sort)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket
→ [vgr_1/transport || concurrent] → ov_1/burn → ov_1/temper
→ mm_1/mill → mm_1/deburr → sm_1/sort
→ vgr_1/transport → hw_1/human_review → vgr_1/transport
→ hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```

#### WF_102 (Line 2 — drill/lower)
```
hbw_2/unload → vgr_2/transport → wt_2/transport → mm_2/drill
→ sm_2/transport → dm_2/lower → hbw_2/store_empty_bucket
→ [vgr_1/transport || concurrent] → hw_1/human_review → vgr_1/transport
→ hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```

#### WF_103 (Line 1 — burn/temper/mill/deburr/punch_recesses)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket
→ [vgr_1/transport || concurrent] → ov_1/burn → ov_1/temper
→ wt_1/transport → mm_1/mill → mm_1/deburr → sm_1/transport
→ pm_1/punch_recesses → vgr_1/transport → hw_1/human_review
→ hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```

#### WF_104 (Cross-line: Line 2 → Line 1)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket
→ [ov_2/burn || concurrent] → wt_2/transport → mm_2/mill → sm_2/sort
→ vgr_2/transport → vgr_1/transport → wt_1/transport → mm_1/deburr
→ sm_1/transport → pm_1/punch_gill → vgr_1/transport → hw_1/human_review
→ hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```

#### WF_105 (Line 1 — burn/deburr/sort)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket
→ [vgr_1/transport || concurrent] → ov_1/burn → wt_1/transport
→ mm_1/deburr → sm_1/sort → vgr_1/transport → hw_1/human_review
→ hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```

#### WF_108 (Line 2 — burn/drill/deburr/sort)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket
→ [ov_2/burn || concurrent] → wt_2/transport → mm_2/drill → mm_2/deburr
→ sm_2/sort → vgr_2/transport → vgr_1/transport → hw_1/human_review
→ vgr_1/transport → hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```

#### WF_109 (Line 1 — burn/temper/mill/deburr/punch_ribbing)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket
→ [vgr_1/transport || concurrent] → ov_1/burn → ov_1/temper
→ wt_1/transport → mm_1/mill → mm_1/deburr → sm_1/transport
→ pm_1/punch_ribbing → vgr_1/transport → hw_1/human_review
→ hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```

#### WF_1106 (Line 2 — burn/transport/cylindrical_drill)
```
hbw_2/unload → vgr_2/transport → ov_2/burn → wt_2/transport
→ hbw_1/get_empty_bucket → mm_2/transport_from_to → sm_2/transport
→ dm_2/cylindrical_drill → vgr_1/transport → hw_1/human_review
→ vgr_1/transport → hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```

#### WF_1107 (Line 1 — burn/drill/punch_ribbing)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket
→ [vgr_1/transport || concurrent] → ov_1/burn → wt_1/transport
→ mm_1/drill → sm_1/transport → pm_1/punch_ribbing
→ vgr_1/transport → hw_1/human_review → vgr_1/transport
→ hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```

## 4. Control Logic

### 4.1 Queue Discipline

| Resource Class | Discipline | Evidence |
|---|---|---|
| **hbw** | **Priority** (activity-based) | FIFO agreement: 55.9% (rejected). Best rule: activity_priority at 97.1% over 34 decisions. Priority order: `/hbw/store` > `/hbw/store_empty_bucket` > `/hbw/get_empty_bucket` > `/hbw/unload`. |
| **vgr** | FIFO | FIFO agreement: 100% over 10 decisions. |
| All others | FIFO (default) | No contention observed (0 decision points). |

### 4.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| hbw | 289.0 | 19.1% | 18.1% | 62.8% |
| vgr | 26.4 | 51.6% | 0.0% | 48.4% |
| All others | ≤6.8 | 0.0% | 0.0% | 100% |

**Key finding:** 63% of hbw waiting occurs while the resource is idle (extraneous), indicating hand-off/transport delays dominate. VGR contention (51.6%) is the primary bottleneck for transport resources.

### 4.3 Release Control

| Parameter | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Max WIP | 12 |
| Time-averaged WIP | 6.88 |
| Burst size (mean) | 2.83 |
| Burst IAT (mean) | 1.6 s |
| Gap IAT (mean) | 453.0 s |
| Completion-triggered | 0% (no lift over chance) |

Releases come in bursts of ~3 cases spaced ~1.6 s apart, with gaps of ~453 s between bursts. Not completion-triggered.

### 4.4 Intra-Case Concurrency

| Overlapping Pair | Count | Mean Overlap (s) |
|---|---|---|
| `/hbw/store_empty_bucket` → `/ov/burn` | 4 | 39.8 |
| `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` | 3 | 35.8 |
| `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` | 2 | 30.5 |
| `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` | 1 | 28.2 |
| `/hbw/get_empty_bucket` → `/mm/transport_from_to` | 1 | 34.4 |
| `/hbw/store_empty_bucket` → `/wt/pick_up_and_transport` | 1 | 31.3 |

50% of cases show at least one overlapping step pair. The dominant pattern is that the next processing step (burn, transport) begins before the previous hbw step fully completes. Modelled as concurrent pairs:
- `/hbw/store_empty_bucket` || `/ov/burn`
- `/hbw/store_empty_bucket` || `/vgr/pick_up_and_transport`

## 5. Modelling Assumptions

1. **Canonical end-of-process:** The warehouse-return sequence (`hbw_1/get_empty_bucket` → `vgr_1/transport` → `hbw_1/store`) is present in every variant. Absence in data is window truncation.
2. **WF_104 cross-line routing:** Two-stage design — first stage on line 2, second on line 1. Intentional per context.
3. **VGR role assignment:** `vgr_2` does first transport; `vgr_1` does all subsequent transports.
4. **Stochastic sorting:** Ejection position at `sm/sort` is uniform over {1, 2, 3}.
5. **Retryable failures:** 8 failure events (error codes 418/401) are modelled as retries that eventually succeed.
6. **Uniform variant mix:** 1/9 probability per variant (overriding thin complete-case sample of n=3).
7. **No early exits:** Cases stopping mid-process are attributed to observation window truncation per context-file guidance.
8. **Bursty arrivals:** Release pattern uses burst/gap decomposition (burst_size ~2.83, gap IAT ~453 s, burst IAT ~1.6 s).

## 6. Excluded Cases

The following cases are excluded from routing/parameter estimation:
- **Right-censored (window end):** WF_104_21, WF_108_18, WF_109_16
- **Context-file exclusions:** WF_1107_17

## 7. Spec Sections Written

| Section | File |
|---|---|
| resources | `spec/resources.yaml` (15 resources, 9 classes) |
| variants | `spec/variants.yaml` (9 variants, uniform mix) |
| control_policies | `spec/control_policies.yaml` (hbw priority, vgr FIFO, bursty release) |
| initial_state | `spec/initial_state.yaml` (WIP=0, 4 excluded cases) |
| assumptions | `spec/assumptions.yaml` (8 modelling assumptions) |
