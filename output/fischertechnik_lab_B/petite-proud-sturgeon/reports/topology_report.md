# Topology Report — Fischertechnik Lab B

## 1. Observation Window

| Parameter | Value |
|---|---|
| Start (t₀) | 2021-06-30T15:24:34.013477+00:00 |
| Horizon | 5,943.7 s (~99 min) |
| First activity | `/hbw/unload` |
| Terminal activity | `/hbw/store` |
| Total cases | 38 |
| Complete cases | 14 |
| Incomplete (interior) | 24 |
| Initial WIP | 0 |

## 2. Resource Topology

15 concrete resources across 9 resource classes. All have capacity 1.

| Resource | Class | Shop Floor | Activity Count |
|---|---|---|---|
| `vgr_1` | vgr | 1 | 255 |
| `vgr_2` | vgr | 2 | 126 |
| `hbw_1` | hbw | 1 | 90 |
| `hbw_2` | hbw | 2 | 222 |
| `mm_1` | mm | 1 | 111 |
| `mm_2` | mm | 2 | 51 |
| `ov_1` | ov | 1 | 105 |
| `ov_2` | ov | 2 | 36 |
| `wt_1` | wt | 1 | 81 |
| `wt_2` | wt | 2 | 42 |
| `sm_1` | sm | 1 | 69 |
| `sm_2` | sm | 2 | 42 |
| `pm_1` | pm | 1 | 39 |
| `dm_2` | dm | 2 | 24 |
| `hw_1` | hw | 1 | 90 |

**Resource class summary:**

| Class | Instances | Description |
|---|---|---|
| vgr | 2 | Vertical Guide Rail (transport) |
| hbw | 2 | High Bay Warehouse (storage) |
| mm | 2 | Milling Machine (machining) |
| ov | 2 | Oven (heat treatment) |
| wt | 2 | Wheel Transporter (transport) |
| sm | 2 | Sorting Machine (sorting/transport) |
| pm | 1 | Punching Machine (punching) |
| dm | 1 | Drill Machine (drilling) |
| hw | 1 | Human Workstation (quality review) |

## 3. Variant Routing

9 product variants discovered. Routing estimated from 14 complete cases.

### 3.1 Variant Mix

| Variant | Cases | Share | Completed | Early Exit Prob. |
|---|---|---|---|---|
| WF_101 | 6 | 15.8% | 2 | 66.7% |
| WF_102 | 5 | 13.2% | 2 | 60.0% |
| WF_103 | 5 | 13.2% | 0 | 100% |
| WF_104 | 5 | 13.2% | 2 | 60.0% |
| WF_105 | 4 | 10.5% | 2 | 50.0% |
| WF_108 | 3 | 7.9% | 2 | 33.3% |
| WF_109 | 4 | 10.5% | 0 | 100% |
| WF_1106 | 4 | 10.5% | 2 | 50.0% |
| WF_1107 | 2 | 5.3% | 2 | 0% |

### 3.2 Routing Sequences (Main Sequences from Complete Cases)

**WF_101** (16 steps, shop floor 1 focused):
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` → `/ov/burn` → `/ov/temper` → `/wt/pick_up_and_transport` → `/mm/mill` → `/mm/deburr` → `/sm/sort` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/vgr/pick_up_and_transport` → `/hbw/store`

**WF_102** (13 steps, shop floor 2 focused):
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/ov/burn` → `/wt/pick_up_and_transport` → `/mm/drill` → `/sm/transport` → `/dm/lower` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`

**WF_103** (13 steps, no complete cases — longest partial):
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` → `/ov/burn` → `/ov/temper` → `/wt/pick_up_and_transport` → `/mm/mill` → `/mm/deburr` → `/sm/transport` → `/pm/punch_recesses` → `/vgr/pick_up_and_transport` → `/hw/human_review`

**WF_104** (19 steps, longest variant):
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/ov/burn` → `/wt/pick_up_and_transport` → `/mm/mill` → `/sm/sort` → `/vgr/pick_up_and_transport` → `/vgr/pick_up_and_transport` → `/wt/pick_up_and_transport` → `/mm/deburr` → `/sm/transport` → `/pm/punch_gill` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`

**WF_105** (14 steps):
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` → `/ov/burn` → `/wt/pick_up_and_transport` → `/mm/deburr` → `/sm/sort` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`

**WF_108** (15 steps):
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/ov/burn` → `/wt/pick_up_and_transport` → `/mm/drill` → `/mm/deburr` → `/sm/sort` → `/vgr/pick_up_and_transport` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/vgr/pick_up_and_transport` → `/hbw/store`

**WF_109** (13 steps, no complete cases — longest partial):
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` → `/ov/burn` → `/ov/temper` → `/wt/pick_up_and_transport` → `/mm/mill` → `/mm/deburr` → `/sm/transport` → `/pm/punch_ribbing` → `/vgr/pick_up_and_transport` → `/hw/human_review`

**WF_1106** (14 steps):
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/ov/burn` → `/wt/pick_up_and_transport` → `/mm/mill` → `/sm/transport` → `/dm/cylindrical_drill` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/vgr/pick_up_and_transport` → `/hbw/store`

**WF_1107** (15 steps):
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` → `/ov/burn` → `/wt/pick_up_and_transport` → `/mm/transport_from_to` → `/sm/transport` → `/pm/punch_ribbing` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/vgr/pick_up_and_transport` → `/hbw/store`

### 3.3 Common Structural Patterns

All variants share a common backbone:
1. **Start**: `/hbw/unload` at `hbw_2` (retrieve from warehouse)
2. **Transport**: `/vgr/pick_up_and_transport` at `vgr_2`
3. **Processing**: variant-specific machining/heat treatment steps
4. **Quality gate**: `/hw/human_review` at `hw_1`
5. **End**: `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store` at `hbw_1`

Shop floor 1 resources (`*_1`) dominate the second half of processing; shop floor 2 resources (`*_2`) dominate the first half.

### 3.4 Early Exits

| Variant | Exit Probability | Exit Points |
|---|---|---|
| WF_101 | 66.7% | After `/hw/human_review` (75%), after `/vgr/pick_up_and_transport` (25%) |
| WF_102 | 60.0% | After `/hbw/unload` failure (33%), after `/hw/human_review` (33%), after `/vgr/pick_up_and_transport` failure (33%) |
| WF_103 | 100% | After `/ov/burn` (20%), after `/hw/human_review` (80%) |
| WF_104 | 60.0% | After `/hbw/unload` failure (33%), after `/ov/burn` (33%), after `/hw/human_review` (33%) |
| WF_105 | 50.0% | After `/sm/sort` (100%) |
| WF_108 | 33.3% | After `/hw/human_review` (100%) |
| WF_109 | 100% | After `/hw/human_review` (100%) |
| WF_1106 | 50.0% | After `/dm/cylindrical_drill` (50%), after `/hw/human_review` (50%) |
| WF_1107 | 0% | — |

Early exits at `/hw/human_review` are interpreted as quality gate rejections (scrap after review). Early exits at step 0 represent pre-condition failures at `/hbw/unload`.

## 4. Queue Disciplines

### 4.1 hbw (High Bay Warehouse) — **PRIORITY**

- **FIFO agreement**: 50% (rejected over 66 decision points)
- **Best rule**: `case_age` (98.5% agreement), equivalent to `activity_priority` (97%)
- **Learned priority order**: `/hbw/store` > `/hbw/get_empty_bucket` > `/hbw/store_empty_bucket` > `/hbw/unload`
- **Top overtaking**: `/hbw/store_empty_bucket` chosen over waiting `/hbw/unload` (110 occurrences)
- **Waiting decomposition**: 28% prioritization (overtaking), 27.5% contention, 44.2% extraneous

### 4.2 vgr (Vertical Guide Rail) — **FIFO**

- **FIFO agreement**: 100% over 21 decision points
- **Waiting decomposition**: 49.5% contention, 0% prioritization, 50.5% extraneous

### 4.3 Other Resource Classes

All other classes (dm, hw, mm, ov, pm, sm, wt) show 0% contention and 0% prioritization. Waiting is entirely extraneous (hand-off/transport delays). FIFO is the default assumption.

## 5. Waiting Time Decomposition

| Resource Class | N Steps | Mean Wait (s) | P90 Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|---|---|
| hbw | 104 | 144.8 | 525.3 | 27.5% | 28.3% | 44.2% |
| vgr | 127 | 23.0 | 65.0 | 49.5% | 0% | 50.5% |
| wt | 41 | 4.7 | 5.7 | 0% | 0% | 100% |
| mm | 54 | 4.9 | 5.9 | 0% | 0% | 100% |
| ov | 47 | 5.0 | 6.3 | 0% | 0% | 100% |
| hw | 30 | 2.9 | 4.7 | 0% | 0% | 100% |
| sm | 37 | 2.3 | 3.0 | 0% | 0% | 100% |
| dm | 8 | 2.3 | 2.8 | 0% | 0% | 100% |
| pm | 13 | 1.9 | 2.4 | 0% | 0% | 100% |

**Key finding**: `hbw` is the only bottleneck with material contention (27.5%) and prioritization (28.3%). Mean wait at `/hbw/unload` is 385.6s — the longest in the system.

## 6. Release Control

- **Verdict**: Open (bursty releases)
- **Max WIP**: 9
- **Time-averaged WIP**: 5.91
- **Release pattern**: Two-regime (bursts + gaps)
  - **14 bursts** observed, mean burst size 2.7 (range: 1–9)
  - **Burst IAT**: mean 2.4s (within-burst spacing)
  - **Gap IAT**: mean 394.7s (between-burst spacing)
- **Completion-triggered**: Only 2.6% of releases within 5s of completion (no lift over chance)
- **WIP at release**: mean 5.0, std 2.3, range 0–8

Cases arrive in bursts of 1–9 cases spaced ~2.4s apart, with long gaps (~395s) between bursts. No evidence of WIP-cap or completion-triggered release control.

## 7. Intra-Case Concurrency

- **68.4%** of cases have at least one overlapping step pair
- **8%** of all steps overlap with another step of the same case
- **Mean overlapping steps per completed case**: 1.57

### Top Overlapping Pairs

| Previous Activity | Next Activity | Count | Mean Overlap (s) |
|---|---|---|---|
| `/hbw/store_empty_bucket` | `/ov/burn` | 12 | 34.5 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 11 | 25.3 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 6 | 31.4 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 20.7 |
| `/hbw/store_empty_bucket` | `/wt/pick_up_and_transport` | 3 | 21.7 |

These overlaps are physically plausible: the next resource is requested while the current activity still runs (e.g., oven preheats while bucket is being stored). Modelled as concurrent steps in the spec.

## 8. Data Quality Notes

- **Success rate**: 98.0% (452/461 activity instances)
- **Failures**: 9 instances (1.9%), all with HTTP 418 (precondition not met) or 401 (unauthorized)
- **No missing values** in retained columns
- **No duplicate rows**
- **Lifecycle balance**: exactly 461 rows each for scheduled/start/complete transitions

## 9. Spec Sections Written

| Section | Status |
|---|---|
| `window` | ✅ Written (t₀, horizon, terminal/first activity) |
| `resources` | ✅ Written (15 resources, 9 classes, capacity 1 each) |
| `variants` | ✅ Written (9 variants with routing, resources, early exits, concurrency) |
| `control_policies` | ✅ Written (hbw priority, vgr FIFO, bursty release, concurrency pairs) |
| `initial_state` | ✅ Written (WIP=0, no excluded cases) |
| `assumptions` | ✅ Written (14 modelling assumptions) |

No deviations between spec and evidence detected (`check_spec_against_evidence` returned empty).
