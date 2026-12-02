# Topology Report — Fischertechnik Lab A

## 1. Observation Window

| Parameter | Value |
|-----------|-------|
| Start (t₀) | 2021-07-06T15:08:27.914751+00:00 |
| Horizon | 3183.2 s (~53 min) |
| First activity | `/hbw/unload` |
| Terminal activity | `/hbw/store` |

## 2. Resources

| Resource | Class | Capacity | Queue Discipline | Notes |
|----------|-------|----------|------------------|-------|
| `hbw_1` | hbw | 1 | **Priority** | Return-sequence warehouse |
| `hbw_2` | hbw | 1 | **Priority** | Raw-material warehouse |
| `vgr_1` | vgr | 1 | FIFO | Returns workpieces to hbw_1 |
| `vgr_2` | vgr | 1 | FIFO | First transport from hbw_2 |
| `ov_1` | ov | 1 | FIFO | Laser burner, line 1 |
| `ov_2` | ov | 1 | FIFO | Laser burner, line 2 |
| `mm_1` | mm | 1 | FIFO | Milling machine, line 1 |
| `mm_2` | mm | 1 | FIFO | Milling/drilling, line 2 |
| `wt_1` | wt | 1 | FIFO | Water tank, line 1 |
| `wt_2` | wt | 1 | FIFO | Water tank, line 2 |
| `sm_1` | sm | 1 | FIFO | Sorting/transport, line 1 |
| `sm_2` | sm | 1 | FIFO | Sorting/transport, line 2 |
| `pm_1` | pm | 1 | FIFO | Punching machine, line 1 |
| `dm_2` | dm | 1 | FIFO | Drilling machine, line 2 |
| `hw_1` | hw | 1 | FIFO | Human workstation (review) |

**HBW Priority Order** (activity_priority rule, 97.1% agreement):
1. `/hbw/store` (highest)
2. `/hbw/store_empty_bucket`
3. `/hbw/get_empty_bucket`
4. `/hbw/unload` (lowest)

## 3. Variant Routing

All 9 variants have equal probability (1/9 ≈ 0.1111). Each variant was observed with 2 cases.

### 3.1 Line 1 Variants (hbw_2 → line 1 resources → hbw_1)

**WF_101** (15 steps) — Full line 1 processing
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket → vgr_1/transport →
ov_1/burn → ov_1/temper → mm_1/mill → mm_1/deburr → sm_1/sort → vgr_1/transport →
hw_1/human_review → vgr_1/transport → hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```
- Early exit: 50% at `/hw/human_review` (rejection after 12 steps)

**WF_102** (13 steps) — Line 2 with water tank and drilling
```
hbw_2/unload → vgr_2/transport → wt_2/transport → mm_2/drill → sm_2/transport →
dm_2/lower → hbw_2/store_empty_bucket → vgr_1/transport →
hw_1/human_review → vgr_1/transport → hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```
- Early exit: 50% at `/hw/human_review` (rejection after 10 steps)

**WF_103** (17 steps) — Line 1 with punching
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket → vgr_1/transport →
ov_1/burn → ov_1/temper → wt_1/transport → mm_1/mill → mm_1/deburr → sm_1/transport →
pm_1/punch_recesses → vgr_1/transport → hw_1/human_review → vgr_1/transport →
hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```
- No early exits (canonical ending added per topology context)

**WF_105** (14 steps) — Line 1 simplified
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket → vgr_1/transport →
ov_1/burn → wt_1/transport → mm_1/deburr → sm_1/sort → vgr_1/transport →
hw_1/human_review → vgr_1/transport → hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```
- Early exit: 50% at `/hw/human_review` (rejection after 10 steps)

**WF_109** (17 steps) — Line 1 with ribbing
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket → vgr_1/transport →
ov_1/burn → ov_1/temper → wt_1/transport → mm_1/mill → mm_1/deburr → sm_1/transport →
pm_1/punch_ribbing → vgr_1/transport → hw_1/human_review → vgr_1/transport →
hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```
- No early exits (canonical ending added per topology context)

**WF_1107** (15 steps) — Line 1 with drilling and ribbing
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket → vgr_1/transport →
ov_1/burn → wt_1/transport → mm_1/drill → sm_1/transport → pm_1/punch_ribbing →
vgr_1/transport → hw_1/human_review → vgr_1/transport → hbw_1/get_empty_bucket →
vgr_1/transport → hbw_1/store
```
- No early exits (canonical ending added per topology context)

### 3.2 Line 2 Variants (hbw_2 → line 2 resources → hbw_1)

**WF_108** (15 steps) — Line 2 with drilling
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket → ov_2/burn →
wt_2/transport → mm_2/drill → mm_2/deburr → sm_2/sort → vgr_2/transport →
vgr_1/transport → hw_1/human_review → vgr_1/transport → hbw_1/get_empty_bucket →
vgr_1/transport → hbw_1/store
```
- No early exits (canonical ending added per topology context)

**WF_1106** (14 steps) — Line 2 with cylindrical drilling
```
hbw_2/unload → vgr_2/transport → ov_2/burn → wt_2/transport →
hbw_1/get_empty_bucket → mm_2/transport_from_to → sm_2/transport → dm_2/cylindrical_drill →
vgr_1/transport → hw_1/human_review → vgr_1/transport → hbw_1/get_empty_bucket →
vgr_1/transport → hbw_1/store
```
- No early exits (canonical ending added per topology context)

### 3.3 Cross-Line Variant

**WF_104** (18 steps) — Two-stage cross-line design (intentional)
```
vgr_2/transport → hbw_2/store_empty_bucket → ov_2/burn → wt_2/transport →
mm_2/mill → sm_2/sort → vgr_2/transport → vgr_1/transport → wt_1/transport →
mm_1/deburr → sm_1/transport → pm_1/punch_gill → vgr_1/transport →
hw_1/human_review → vgr_1/transport → hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```
- Stage 1: line 2 resources (ov_2, wt_2, mm_2, sm_2)
- Stage 2: line 1 resources (wt_1, mm_1, sm_1, pm_1)
- No early exits (canonical ending added per topology context)

## 4. Censoring Summary

| Category | Count | Cases |
|----------|-------|-------|
| Complete (canonical ending) | 3 | WF_101_31, WF_102_32, WF_1106_21 |
| Right-censored (window end) | 3 | WF_104_21, WF_108_18, WF_109_16 |
| Incomplete interior | 12 | All other cases |

**Excluded from routing estimation**: WF_104_21, WF_108_18, WF_109_16, WF_1107_17 (4 cases per topology context).

**Key decision**: Cases missing the return sequence (`/hbw/get_empty_bucket` → `/vgr/transport` → `/hbw/store`) are treated as time-window truncation, not early exits. Only rejections at `/hw/human_review` are modeled as real early exits.

## 5. Control Logic

### 5.1 Queue Discipline

| Resource Class | Discipline | Evidence |
|----------------|------------|----------|
| hbw | **Activity Priority** | FIFO agreement: 55.9%; Activity priority: 97.1% (34 decisions) |
| vgr | FIFO | 100% agreement (10 decisions) |
| mm, ov, wt, sm, pm, dm, hw | FIFO | No contention observed (100% extraneous waiting) |

### 5.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|----------------|---------------|------------|----------------|------------|
| hbw | 289.0 | 18.1% | 17.6% | 64.3% |
| vgr | 26.4 | 45.6% | 0.0% | 54.4% |
| mm | 6.2 | 0.0% | 0.0% | 100% |
| ov | 6.2 | 0.0% | 0.0% | 100% |
| wt | 5.5 | 0.0% | 0.0% | 100% |
| sm | 2.7 | 0.0% | 0.0% | 100% |
| pm | 3.2 | 0.0% | 0.0% | 100% |
| dm | 4.1 | 0.0% | 0.0% | 100% |
| hw | 3.9 | 0.0% | 0.0% | 100% |

**Overall**: 20.2% contention, 15.4% prioritization, 64.4% extraneous (hand-off/transport delays).

### 5.3 Release Control

- **Verdict**: Open (bursty releases)
- **Bursts**: 7 observed, mean burst size 2.57
- **Gap IAT**: mean 377.5 s (between bursts)
- **Burst IAT**: mean 1.59 s (within bursts)
- **Max WIP**: 12; Time-averaged WIP: 7.09
- **Completion-triggered**: 0% (no evidence)

### 5.4 Intra-Case Concurrency

- 50% of cases show overlapping steps (0.722 overlapping steps per case)
- **Top concurrent pairs**:
  - `/hbw/store_empty_bucket` → `/ov/burn`: 4 occurrences, mean overlap 38.7 s
  - `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport`: 3 occurrences, mean overlap 35.1 s
- **Interpretation**: Next step is requested before the previous step releases its resource (e.g., VGR is called while HBW still processes). Model as concurrent processes.

## 6. Failure Handling

- **8 failure events** observed (HTTP 418 precondition, 401 auth)
- **Modeling**: Retryable — operations retry and eventually succeed; workpiece continues through the process
- Failures are NOT modeled as early exits or scrap

## 7. Stochastic Elements

| Element | Distribution | Source |
|---------|-------------|--------|
| Variant mix | Uniform over 9 variants (p=1/9 each) | 2 cases per variant |
| Sorting ejection position | Uniform over {1, 2, 3} | Topology context |
| Early exit at human_review | Variant-specific (0%, 50%) | Observed rejection rates |

## 8. Deviations from Evidence (Justified)

| Variant | Evidence early_exit | Spec early_exit | Justification |
|---------|--------------------|-----------------|---------------|
| WF_103 | 1.00 | 0.00 | Missing return sequence = window truncation per topology context |
| WF_104 | 1.00 | 0.00 | Missing return sequence = window truncation per topology context |
| WF_105 | 1.00 | 0.50 | One case rejected at human_review (real early exit); one truncated |
| WF_108 | 1.00 | 0.00 | Missing return sequence = window truncation per topology context |
| WF_109 | 1.00 | 0.00 | Missing return sequence = window truncation per topology context |
| WF_1106 | 0.50 | 0.00 | Failure case is retryable per context; complete case observed |
| WF_1107 | 1.00 | 0.00 | Missing return sequence = window truncation per topology context |

## 9. Modelling Assumptions

1. Failure events (HTTP 418/401) are retryable; operations retry and eventually succeed.
2. Role-based VGR assignment: vgr_2 performs first transport from hbw_2; vgr_1 performs all subsequent transports.
3. Sorting machine ejection position is stochastic: uniform over {1, 2, 3}.
4. Canonical case completion includes return sequence: hbw_1/get_empty_bucket → vgr transport → hbw_1/store.
5. WF_104 uses intentional two-stage cross-line routing (line 2 → line 1).
6. Early exits at /hw/human_review represent real workpiece rejection.
7. Intra-case concurrency at /hbw/store_empty_bucket → /ov/burn and /hbw/store_empty_bucket → /vgr/pick_up_and_transport.
8. Release pattern: open with bursty arrivals (7 bursts, mean size 2.57).
9. HBW uses activity-based priority queue; all other resources use FIFO.
