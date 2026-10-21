# Topology Report — Fischertechnik Lab B

## 1. Observation Window

| Parameter | Value |
|-----------|-------|
| Start (t0) | 2021-06-30T15:24:34.013477+00:00 |
| Horizon | 5,943.7 s (~99 min) |
| First activity | `/hbw/unload` |
| Terminal activity | `/hbw/store` |
| Total cases | 38 |
| Complete cases | 14 |
| Incomplete (interior) | 24 |
| Initial WIP | 0 |

## 2. Censoring Summary

- **Right-censored**: 0 cases
- **Left-censored**: 0 cases
- **Incomplete interior**: 24 cases (end inside window without terminal activity)
- **No initial WIP** at window start

All 24 incomplete cases are classified as **early exits** (not window truncation). They terminate at activities like `/hw/human_review`, `/ov/burn`, `/sm/sort`, or `/dm/cylindrical_drill` — well inside the observation window. Per key context, these represent real process exits (scrap, abandonment, or early release after review).

> **Note**: `WF_102_16` is a single-event truncation artifact and is excluded from estimation.

## 3. Resources

| Resource | Class | Capacity | Role |
|----------|-------|----------|------|
| `hbw_1` | hbw | 1 | Loading/unloading station 1 |
| `hbw_2` | hbw | 1 | Loading/unloading station 2 |
| `vgr_1` | vgr | 1 | Vertical gripper 1 |
| `vgr_2` | vgr | 1 | Vertical gripper 2 |
| `ov_1` | ov | 1 | Oven 1 |
| `ov_2` | ov | 1 | Oven 2 |
| `wt_1` | wt | 1 | Water tank 1 |
| `wt_2` | wt | 1 | Water tank 2 |
| `mm_1` | mm | 1 | Milling machine 1 |
| `mm_2` | mm | 1 | Milling machine 2 |
| `sm_1` | sm | 1 | Sorting machine 1 |
| `sm_2` | sm | 1 | Sorting machine 2 |
| `pm_1` | pm | 1 | Punching machine 1 |
| `dm_2` | dm | 1 | Drilling machine 2 |
| `hw_1` | hw | 1 | Human workstation 1 |

**Resource classes**: 9 (hbw, vgr, ov, wt, mm, sm, pm, dm, hw)

## 4. Variants and Routing

9 process variants observed. Variant mix from all 38 cases:

| Variant | Share | Cases | Completed | Early Exit Prob. | Main Steps |
|---------|-------|-------|-----------|------------------|------------|
| WF_101 | 15.8% | 6 | 2 | 66.7% | 16 steps |
| WF_102 | 13.2% | 5 | 2 | 60.0% | 13 steps |
| WF_103 | 13.2% | 5 | 0 | 100% | 13 steps* |
| WF_104 | 13.2% | 5 | 2 | 60.0% | 19 steps |
| WF_105 | 10.5% | 4 | 2 | 50.0% | 14 steps |
| WF_108 | 7.9% | 3 | 2 | 33.3% | 15 steps |
| WF_109 | 10.5% | 4 | 0 | 100% | 13 steps* |
| WF_1106 | 10.5% | 4 | 2 | 50.0% | 14 steps |
| WF_1107 | 5.3% | 2 | 2 | 0% | 15 steps |

*WF_103 and WF_109 have no complete cases; main sequences are longest observed partial sequences.

### Common Routing Pattern

All variants share a common backbone:
1. **Unload** (`/hbw/unload` on `hbw_2`)
2. **Transport** (`/vgr/pick_up_and_transport` on `vgr_2`)
3. **Store empty bucket** (`/hbw/store_empty_bucket` on `hbw_2`) — optional in some variants
4. **Transport** (`/vgr/pick_up_and_transport` on `vgr_1`)
5. **Burn** (`/ov/burn` on `ov_1` or `ov_2`)
6. Variant-specific processing (mill, drill, deburr, sort, punch, temper, etc.)
7. **Human review** (`/hw/human_review` on `hw_1`)
8. **Get empty bucket** (`/hbw/get_empty_bucket` on `hbw_1`) — conditional
9. **Store** (`/hbw/store` on `hbw_1`) — terminal

### Variant-Specific Activities

| Variant | Unique Activities |
|---------|-------------------|
| WF_101 | `/ov/temper`, `/mm/mill`, `/mm/deburr`, `/sm/sort` |
| WF_102 | `/mm/drill`, `/sm/transport`, `/dm/lower` |
| WF_103 | `/ov/temper`, `/mm/mill`, `/mm/deburr`, `/sm/transport`, `/pm/punch_recesses` |
| WF_104 | `/mm/mill`, `/sm/sort`, `/mm/deburr`, `/sm/transport`, `/pm/punch_gill` |
| WF_105 | `/mm/deburr`, `/sm/sort` |
| WF_108 | `/mm/drill`, `/mm/deburr`, `/sm/sort` |
| WF_109 | `/ov/temper`, `/mm/mill`, `/mm/deburr`, `/sm/transport`, `/pm/punch_ribbing` |
| WF_1106 | `/mm/mill`, `/sm/transport`, `/dm/cylindrical_drill` |
| WF_1107 | `/mm/transport_from_to` or `/mm/mill`, `/sm/transport`, `/pm/punch_ribbing` or `/pm/punch_recesses` |

### Early Exit Points

| Variant | Exit Activity | Probability |
|---------|--------------|-------------|
| WF_101 | `/hw/human_review` | 75% |
| WF_101 | `/vgr/pick_up_and_transport` | 25% |
| WF_102 | `/hw/human_review` | 33% |
| WF_102 | `/vgr/pick_up_and_transport` (failure) | 33% |
| WF_102 | `/hbw/unload` (failure) | 33% |
| WF_103 | `/hw/human_review` | 80% |
| WF_103 | `/ov/burn` | 20% |
| WF_104 | `/hw/human_review` | 33% |
| WF_104 | `/ov/burn` | 33% |
| WF_104 | `/hbw/unload` (failure) | 33% |
| WF_105 | `/sm/sort` | 100% |
| WF_108 | `/hw/human_review` | 100% |
| WF_109 | `/hw/human_review` | 100% |
| WF_1106 | `/hw/human_review` | 50% |
| WF_1106 | `/dm/cylindrical_drill` | 50% |

### Failure/Rework

9 failures observed across 461 activity instances (1.95% failure rate). Per key context, failures are modeled as **retry-on-same-resource with a delay**. Failed attempts observed in:
- WF_102: 3 failures (at `/vgr/pick_up_and_transport`, `/hbw/unload`)
- WF_104: 4 failures (at `/hbw/unload`, `/ov/burn`)
- WF_109: 1 failure

## 5. Control Logic

### 5.1 Queue Discipline

| Resource Class | Best Rule | FIFO Agreement | Decision |
|---------------|-----------|---------------|----------|
| **hbw** | case_age (98.5%) | 50% | **Priority queue** |
| **vgr** | FIFO (100%) | 100% | FIFO |

**hbw priority order** (learned from overtaking patterns):
1. `/hbw/store` (highest priority)
2. `/hbw/get_empty_bucket`
3. `/hbw/store_empty_bucket`
4. `/hbw/unload` (lowest priority)

Evidence: 66 decision points at hbw, with `/hbw/store_empty_bucket` overtaking `/hbw/unload` 110 times. The `case_age` rule (oldest case first) and `activity_priority` rule are equivalent (both ~97-98% agreement).

### 5.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---------------|---------------|------------|----------------|------------|
| hbw | 144.8 | 27.5% | 28.3% | 44.2% |
| vgr | 23.0 | 49.5% | 0% | 50.5% |
| All others | <7 | 0% | 0% | 100% |

- **hbw**: 28% of waiting is caused by later-enabled steps overtaking (non-FIFO behavior). 44% is extraneous (resource idle while case waits).
- **vgr**: 50% contention (resource busy), 50% extraneous (hand-off/transport delays).
- All other resources: 100% extraneous waiting (delays are not caused by resource contention).

### 5.3 Release Control

- **Verdict**: Open (bursty releases)
- **Max WIP**: 9
- **Time-averaged WIP**: 5.91
- **Burst pattern**: 14 bursts, mean burst size 2.7 (range: 1–9)
- **Burst IAT**: mean 2.4 s (within burst)
- **Gap IAT**: mean 394.7 s (between bursts)
- **Completion-triggered**: Only 2.6% of releases within 5s of completion (no significant lift over chance)

Releases come in bursts rather than being completion-triggered or WIP-capped. Model with a burst/gap arrival process.

### 5.4 Intra-Case Concurrency

68.4% of cases exhibit overlapping steps (0.97 overlapping steps per case). Top concurrent pairs:

| Previous Activity | Next Activity | Overlap Count | Mean Overlap (s) |
|-------------------|---------------|---------------|------------------|
| `/hbw/store_empty_bucket` | `/ov/burn` | 12 | 34.5 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 11 | 25.3 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 6 | 31.4 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 20.7 |
| `/hbw/store_empty_bucket` | `/wt/pick_up_and_transport` | 3 | 21.7 |

These overlaps are physically plausible: while one resource is still processing, the next resource is already being requested (pipelined hand-off). Model these as concurrent SimPy processes.

## 6. Key Modelling Decisions

1. **Priority queue for hbw**: Using `simpy.PriorityResource` with activity-based priority order.
2. **FIFO for vgr**: Standard FIFO queue discipline.
3. **Bursty arrivals**: Model with gap/burst process (not Poisson).
4. **Intra-case concurrency**: 5 concurrent step pairs modeled as parallel processes.
5. **Early exits**: Modeled as probabilistic termination at specific activities.
6. **Failure/rework**: Modeled as retry-on-same-resource with delay.
7. **Optional storage**: `/hbw/get_empty_bucket` → `/hbw/store` captured as conditional steps.
8. **Non-deterministic routing**: All 9 variants modeled as separate sub-types with their own routing sequences.

## 7. Evidence Sources

| Finding | Tool | Evidence File |
|---------|------|---------------|
| Censoring | `detect_censoring` | `evidence/detect_censoring.json` |
| Variant routings | `discover_variant_routings` | `evidence/discover_variant_routings.json` |
| Queue discipline | `test_dispatching_rules` | `evidence/test_dispatching_rules.json` |
| Waiting causes | `decompose_waiting_times` | `evidence/decompose_waiting_times.json` |
| Release control | `detect_release_control` | `evidence/detect_release_control.json` |
| Concurrency | `detect_intra_case_concurrency` | `evidence/detect_intra_case_concurrency.json` |
