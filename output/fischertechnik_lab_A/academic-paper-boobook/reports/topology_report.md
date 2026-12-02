# Topology Report — Fischertechnik Lab A

## 1. Observation Window

| Parameter | Value |
|---|---|
| Window start (`t0`) | 2021-07-06T15:08:27.914751+00:00 |
| Horizon | 3183.2 s (~53 min) |
| First activity | `/hbw/unload` |
| Terminal activity | `/hbw/store` |
| Total cases | 18 |
| Activity instances | 192 |
| Success rate | 184/192 = 95.8% (8 failures: 7× 418, 1× 401) |

## 2. Censoring Summary

| Category | Count | Cases |
|---|---|---|
| Complete (reached `/hbw/store`) | 3 | WF_101_30, WF_102_31, WF_1106_20 |
| Right-censored (cut by window end) | 3 | WF_104_21, WF_108_18, WF_109_16 |
| Incomplete interior (stopped mid-process) | 12 | WF_101_31, WF_102_32, WF_103_29, WF_103_30, WF_104_20, WF_105_21, WF_105_22, WF_108_17, WF_109_15, WF_1106_21, WF_1107_16, WF_1107_17 |
| Initial WIP at window start | 0 | — |

**Context override:** The 12 incomplete-interior cases are attributed to time-window truncation (missing terminal warehouse-return sequence), not early exits. The canonical terminal sequence (`/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`) is enforced for all variants. The 8 failure events (418/401) are modeled as retryable (operation retries and eventually succeeds).

**Excluded from routing inference:** WF_104_21, WF_108_18, WF_109_16, WF_1107_17 (right-censored + one interior case per context).

## 3. Resources

| Resource | Class | Capacity | Role |
|---|---|---|---|
| `hbw_1` | hbw | 1 | Finished-goods warehouse (store, get_empty_bucket) |
| `hbw_2` | hbw | 1 | Raw-material warehouse (unload, store_empty_bucket) |
| `vgr_1` | vgr | 1 | VGR — subsequent transports (after first) |
| `vgr_2` | vgr | 1 | VGR — first transport from hbw_2 |
| `ov_1` | ov | 1 | Laser cutter — line 1 (burn, temper) |
| `ov_2` | ov | 1 | Laser cutter — line 2 (burn) |
| `mm_1` | mm | 1 | Milling machine — line 1 (mill, deburr) |
| `mm_2` | mm | 1 | Milling machine — line 2 (drill, deburr, transport_from_to) |
| `sm_1` | sm | 1 | Sorting machine — line 1 (sort, transport) |
| `sm_2` | sm | 1 | Sorting machine — line 2 (sort, transport) |
| `pm_1` | pm | 1 | Punch machine — line 1 (punch_recesses, punch_gill, punch_ribbing) |
| `dm_2` | dm | 1 | Drill machine — line 2 (lower, cylindrical_drill) |
| `wt_1` | wt | 1 | Water table — line 1 (pick_up_and_transport) |
| `wt_2` | wt | 1 | Water table — line 2 (pick_up_and_transport) |
| `hw_1` | hw | 1 | Human workstation (human_review) |

**VGR role assignment:** `vgr_2` performs the first transport (from `hbw_2`), `vgr_1` performs all subsequent transports. Exceptions: WF_104 and WF_108 use `vgr_2` for intermediate cross-line transport.

## 4. Variant Routing

All 9 variants have equal probability (1/9 ≈ 0.1111). Each variant has 2 cases in the observation window.

### 4.1 Line 1 Variants

#### WF_101 (15 steps) — Complete ✓
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket → [vgr_1/transport || concurrent]
→ ov_1/burn → ov_1/temper → mm_1/mill → mm_1/deburr → sm_1/sort → vgr_1/transport
→ hw_1/human_review → vgr_1/transport → [hbw_1/get_empty_bucket || concurrent]
→ vgr_1/transport → hbw_1/store
```

#### WF_102 (13 steps) — Complete ✓
```
hbw_2/unload → vgr_2/transport → wt_2/transport → mm_2/drill → sm_2/transport → dm_2/lower
→ hbw_2/store_empty_bucket → [vgr_1/transport || concurrent] → hw_1/human_review
→ vgr_1/transport → [hbw_1/get_empty_bucket || concurrent] → vgr_1/transport → hbw_1/store
```

#### WF_103 (17 steps) — Truncated
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket → [vgr_1/transport || concurrent]
→ ov_1/burn → ov_1/temper → wt_1/transport → mm_1/mill → mm_1/deburr → sm_1/transport
→ pm_1/punch_recesses → vgr_1/transport → hw_1/human_review → vgr_1/transport
→ [hbw_1/get_empty_bucket || concurrent] → vgr_1/transport → hbw_1/store
```

#### WF_105 (14 steps) — Truncated
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket → [vgr_1/transport || concurrent]
→ ov_1/burn → wt_1/transport → mm_1/deburr → sm_1/sort → vgr_1/transport
→ hw_1/human_review → vgr_1/transport → [hbw_1/get_empty_bucket || concurrent]
→ vgr_1/transport → hbw_1/store
```

#### WF_109 (17 steps) — Truncated
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket → [vgr_1/transport || concurrent]
→ ov_1/burn → ov_1/temper → wt_1/transport → mm_1/mill → mm_1/deburr → sm_1/transport
→ pm_1/punch_ribbing → vgr_1/transport → hw_1/human_review → vgr_1/transport
→ [hbw_1/get_empty_bucket || concurrent] → vgr_1/transport → hbw_1/store
```

#### WF_1107 (17 steps) — Truncated
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket → [vgr_1/transport || concurrent]
→ ov_1/burn → wt_1/transport → mm_1/drill → sm_1/transport → pm_1/punch_ribbing
→ vgr_1/transport → hw_1/human_review → vgr_1/transport
→ [hbw_1/get_empty_bucket || concurrent] → vgr_1/transport → hbw_1/store
```

### 4.2 Line 2 Variants

#### WF_1106 (14 steps) — Complete ✓
```
hbw_2/unload → vgr_2/transport → ov_2/burn → wt_2/transport → hbw_1/get_empty_bucket
→ mm_2/transport_from_to → sm_2/transport → dm_2/cylindrical_drill → vgr_1/transport
→ hw_1/human_review → vgr_1/transport → [hbw_1/get_empty_bucket || concurrent]
→ vgr_1/transport → hbw_1/store
```

#### WF_108 (15 steps) — Truncated
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket → [ov_2/burn || concurrent]
→ wt_2/transport → mm_2/drill → mm_2/deburr → sm_2/sort → vgr_2/transport
→ vgr_1/transport → hw_1/human_review → vgr_1/transport
→ [hbw_1/get_empty_bucket || concurrent] → vgr_1/transport → hbw_1/store
```

### 4.3 Cross-Line Variant

#### WF_104 (19 steps) — Truncated (two-stage design)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket → [ov_2/burn || concurrent]
→ wt_2/transport → mm_2/mill → sm_2/sort → vgr_2/transport → vgr_1/transport
→ wt_1/transport → mm_1/deburr → sm_1/transport → pm_1/punch_gill → vgr_1/transport
→ hw_1/human_review → vgr_1/transport → [hbw_1/get_empty_bucket || concurrent]
→ vgr_1/transport → hbw_1/store
```

WF_104 is the only cross-line variant: first stage on line 2 (ov_2, wt_2, mm_2, sm_2), second stage on line 1 (wt_1, mm_1, sm_1, pm_1).

### 4.4 Routing Summary

| Variant | Steps | Line | Complete? | Unique Activities |
|---|---|---|---|---|
| WF_101 | 15 | 1 | ✓ | burn, temper, mill, deburr, sort |
| WF_102 | 13 | 2 | ✓ | wt_transport, drill, sm_transport, lower |
| WF_103 | 17 | 1 | truncated | burn, temper, wt_transport, mill, deburr, punch_recesses |
| WF_104 | 19 | cross | truncated | burn (ov_2), mill (mm_2), sort (sm_2), deburr (mm_1), punch_gill |
| WF_105 | 14 | 1 | truncated | burn, wt_transport, deburr, sort |
| WF_108 | 15 | 2 | truncated | burn (ov_2), wt_transport, drill, deburr, sort |
| WF_109 | 17 | 1 | truncated | burn, temper, wt_transport, mill, deburr, punch_ribbing |
| WF_1106 | 14 | 2 | ✓ | burn (ov_2), wt_transport, transport_from_to, cylindrical_drill |
| WF_1107 | 17 | 1 | truncated | burn, wt_transport, drill, punch_ribbing |

## 5. Control Logic

### 5.1 Queue Discipline

| Resource Class | Discipline | Evidence |
|---|---|---|
| `hbw` | **Activity priority** | FIFO agreement: 55.9% (rejected). Activity priority: 97.1% over 34 decision points. Priority order: `/hbw/store` > `/hbw/store_empty_bucket` > `/hbw/get_empty_bucket` > `/hbw/unload` |
| `vgr` | **FIFO** | FIFO agreement: 100% over 10 decision points |
| All others | FIFO (default) | No contention observed (0% contention share) |

### 5.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| `hbw` | 289.0 | 19.1% | 18.1% | 62.8% |
| `vgr` | 26.4 | 51.6% | 0.0% | 48.4% |
| `ov` | 6.2 | 0.0% | 0.0% | 100% |
| `mm` | 6.2 | 0.0% | 0.0% | 100% |
| `wt` | 5.5 | 0.0% | 0.0% | 100% |
| `sm` | 2.7 | 0.0% | 0.0% | 100% |
| `pm` | 3.2 | 0.0% | 0.0% | 100% |
| `dm` | 4.1 | 0.0% | 0.0% | 100% |
| `hw` | 3.9 | 0.0% | 0.0% | 100% |

**Key finding:** 62.5% of all waiting is "extraneous" (resource idle while case waits), indicating hand-off/transport delays dominate. Only `hbw` (19.1%) and `vgr` (51.6%) show material contention. The high extraneous share at `hbw` (62.8%) reflects transport time between resources.

### 5.3 Release Control

| Parameter | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Max WIP | 12 |
| Time-averaged WIP | 7.1 |
| WIP at release (mean ± std) | 5.5 ± 2.99 |
| Number of bursts | 7 |
| Mean burst size | 2.57 |
| Mean burst IAT | 1.59 s |
| Mean gap IAT | 377.46 s |
| Completion-triggered share | 0% |

Releases come in bursts (7 bursts, mean size 2.57) separated by long gaps (mean 377 s). No completion-triggered release pattern detected.

### 5.4 Intra-Case Concurrency

| Overlapping Pair | Count | Mean Overlap (s) |
|---|---|---|
| `/hbw/store_empty_bucket` → `/ov/burn` | 4 | 39.8 |
| `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` | 3 | 35.8 |
| `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` | 2 | 30.5 |
| `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` | 1 | 28.2 |
| `/hbw/get_empty_bucket` → `/mm/transport_from_to` | 1 | 34.4 |
| `/hbw/store_empty_bucket` → `/wt/pick_up_and_transport` | 1 | 31.3 |
| `/wt/pick_up_and_transport` → `/hbw/get_empty_bucket` | 1 | 7.6 |

50% of cases exhibit at least one overlapping step pair. 6.8% of steps overlap. The model uses `concurrent_with_previous=true` for three canonical pairs:
1. `/hbw/store_empty_bucket` → `/ov/burn` (material: 4 cases, 39.8 s mean overlap)
2. `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` (material: 3 cases, 35.8 s mean overlap)
3. `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` (material: 2 cases, 30.5 s mean overlap)

## 6. Modelling Assumptions

1. **Terminal sequence canonical:** The end-of-process warehouse-return sequence (`hbw_1/get_empty_bucket`, `hbw_1/store`, associated vgr transports) is enforced for every variant. Absence in observed data is attributed to time-window truncation, not optionality.
2. **WF_104 cross-line routing:** Two-stage design (line 2 → line 1) is intentional. Added `/hbw/unload` at start (case was in `missing_first_activity`).
3. **VGR role assignment:** `vgr_2` performs first transport from `hbw_2`, `vgr_1` performs all subsequent transports. Exceptions for WF_104 and WF_108 intermediate cross-line transport.
4. **Sorting ejection position:** Stochastic, uniform over {1, 2, 3}.
5. **Retryable failures:** 8 failure events (response_status_code 418/401) are modeled as retryable — operation retries and eventually succeeds, workpiece continues.
6. **No early exits:** Cases that stop mid-process are attributed to window truncation (missing terminal sequence), not scrap/abandonment.
7. **Uniform variant mix:** All 9 variants have equal probability (1/9) based on equal case counts (2 per variant).
8. **Bursty arrivals:** Open release with burst pattern (7 bursts, mean size 2.57, mean gap 377 s).
9. **HBW priority queue:** Activity-based priority (not FIFO) with order: `/hbw/store` > `/hbw/store_empty_bucket` > `/hbw/get_empty_bucket` > `/hbw/unload`.

## 7. Deviations from Raw Evidence

| Deviation | Evidence | Spec Decision | Justification |
|---|---|---|---|
| Early exits set to 0 | 12/18 cases end without `/hbw/store` | No early exits | Context: terminal sequence absence = truncation |
| Variant probabilities = 1/9 | Tool inferred 0.1333/0.0667 (censored-excluded) | Uniform 1/9 | All 9 variants have 2 cases each in full dataset |
| Terminal sequence added to 6 variants | Observed sequences truncated before `/hbw/store` | Canonical terminal enforced | Context: warehouse-return is canonical for all variants |
| `/hbw/unload` added to WF_104 | Observed WF_104 starts with `/vgr/pick_up_and_transport` | Added initial unload | Case in `missing_first_activity`; consistent with all other variants |
| `release_rule: "open"` | Tool detected bursty pattern | Open (burst details in evidence) | Burst parameters recorded in control_policies.evidence |
