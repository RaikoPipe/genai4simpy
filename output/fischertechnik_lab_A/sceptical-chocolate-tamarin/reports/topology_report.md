# Topology Report — Fischertechnik Lab A

## 1. Observation Window

| Parameter | Value |
|---|---|
| Start (t₀) | 2021-07-06T15:08:27.914751+00:00 |
| Horizon | 3 183.2 s (~53 min) |
| Total rows | 576 (3 lifecycle rows per activity instance) |
| Activity instances | 192 |
| Cases (workpieces) | 18 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 |
| Outcomes | 184 success, 8 failure |

## 2. Censoring Summary

| Category | Count | Cases |
|---|---|---|
| **Complete** | 3 | WF_101_30, WF_102_32, WF_1106_21 |
| **Right-censored** (cut by window end) | 3 | WF_104_21, WF_108_18, WF_109_16 |
| **Incomplete interior** (early exits) | 12 | WF_101_31, WF_102_32, WF_103_29, WF_103_30, WF_104_20, WF_105_21, WF_105_22, WF_108_17, WF_109_15, WF_1106_21, WF_1107_16, WF_1107_17 |
| **Initial WIP** | 0 | — |

- **Inferred first activity**: `/hbw/unload`
- **Inferred terminal activity**: `/hbw/store`
- Only 3/18 cases reach `/hbw/store`. Routing estimates from complete cases are thin; incomplete interior cases represent genuine early exits (scrap/abandonment), not window truncation.
- 3 right-censored cases are excluded from routing/variant-mix estimation.

## 3. Resources

15 concrete resources across 9 resource classes. All have capacity 1.

| Resource | Class | Capacity | Activities served |
|---|---|---|---|
| `dm_2` | dm | 1 | `/dm/lower`, `/dm/cylindrical_drill` |
| `hbw_1` | hbw | 1 | `/hbw/get_empty_bucket`, `/hbw/store` |
| `hbw_2` | hbw | 1 | `/hbw/unload`, `/hbw/store_empty_bucket` |
| `hw_1` | hw | 1 | `/hw/human_review` |
| `mm_1` | mm | 1 | `/mm/mill`, `/mm/deburr`, `/mm/transport_from_to` |
| `mm_2` | mm | 1 | `/mm/drill`, `/mm/mill`, `/mm/deburr` |
| `ov_1` | ov | 1 | `/ov/burn`, `/ov/temper` |
| `ov_2` | ov | 1 | `/ov/burn` |
| `pm_1` | pm | 1 | `/pm/punch_recesses`, `/pm/punch_gill`, `/pm/punch_ribbing` |
| `sm_1` | sm | 1 | `/sm/sort`, `/sm/transport` |
| `sm_2` | sm | 1 | `/sm/transport`, `/sm/sort` |
| `vgr_1` | vgr | 1 | `/vgr/pick_up_and_transport` |
| `vgr_2` | vgr | 1 | `/vgr/pick_up_and_transport` |
| `wt_1` | wt | 1 | `/wt/pick_up_and_transport` |
| `wt_2` | wt | 1 | `/wt/pick_up_and_transport` |

**Shop-floor pattern**: Suffix `_1` and `_2` denote two shop-floor zones. Early process steps (unload, initial transport, first machining) tend to use `_2` resources; later steps (review, final transport, storage) tend to use `_1` resources.

## 4. Variant Routing

9 product variants, each with ~11.1% share of released cases. Only 3 variants (WF_101, WF_102, WF_1106) have complete cases.

### 4.1 Complete Variants (from complete cases)

**WF_101** (probability: 0.1333, 15 steps, early exit: 50% after step 12 `/hw/human_review`)

| Step | Activity | Resource |
|---|---|---|
| 1 | `/hbw/unload` | hbw_2 |
| 2 | `/vgr/pick_up_and_transport` | vgr_2 |
| 3 | `/hbw/store_empty_bucket` | hbw_2 |
| 4 | `/vgr/pick_up_and_transport` | vgr_1 |
| 5 | `/ov/burn` | ov_1 |
| 6 | `/ov/temper` | ov_1 |
| 7 | `/mm/mill` | mm_1 |
| 8 | `/mm/deburr` | mm_1 |
| 9 | `/sm/sort` | sm_1 |
| 10 | `/vgr/pick_up_and_transport` | vgr_1 |
| 11 | `/hw/human_review` | hw_1 |
| 12 | `/vgr/pick_up_and_transport` | vgr_1 |
| 13 | `/hbw/get_empty_bucket` | hbw_1 |
| 14 | `/vgr/pick_up_and_transport` | vgr_1 |
| 15 | `/hbw/store` | hbw_1 |

**WF_102** (probability: 0.1333, 13 steps, early exit: 50% after step 10 `/hw/human_review`)

| Step | Activity | Resource |
|---|---|---|
| 1 | `/hbw/unload` | hbw_2 |
| 2 | `/vgr/pick_up_and_transport` | vgr_2 |
| 3 | `/wt/pick_up_and_transport` | wt_2 |
| 4 | `/mm/drill` | mm_2 |
| 5 | `/sm/transport` | sm_2 |
| 6 | `/dm/lower` | dm_2 |
| 7 | `/hbw/store_empty_bucket` | hbw_2 |
| 8 | `/vgr/pick_up_and_transport` | vgr_1 |
| 9 | `/hw/human_review` | hw_1 |
| 10 | `/vgr/pick_up_and_transport` | vgr_1 |
| 11 | `/hbw/get_empty_bucket` | hbw_1 |
| 12 | `/vgr/pick_up_and_transport` | vgr_1 |
| 13 | `/hbw/store` | hbw_1 |

**WF_1106** (probability: 0.1333, 14 steps, early exit: 50% after step 9 `/vgr/pick_up_and_transport`)

| Step | Activity | Resource |
|---|---|---|
| 1 | `/hbw/unload` | hbw_2 |
| 2 | `/vgr/pick_up_and_transport` | vgr_2 |
| 3 | `/ov/burn` | ov_2 |
| 4 | `/wt/pick_up_and_transport` | wt_2 |
| 5 | `/hbw/get_empty_bucket` | hbw_1 |
| 6 | `/mm/transport_from_to` | mm_2 |
| 7 | `/sm/transport` | sm_2 |
| 8 | `/dm/cylindrical_drill` | dm_2 |
| 9 | `/vgr/pick_up_and_transport` | vgr_1 |
| 10 | `/hw/human_review` | hw_1 |
| 11 | `/vgr/pick_up_and_transport` | vgr_1 |
| 12 | `/hbw/get_empty_bucket` | hbw_1 |
| 13 | `/vgr/pick_up_and_transport` | vgr_1 |
| 14 | `/hbw/store` | hbw_1 |

### 4.2 Incomplete Variants (longest observed partial sequences)

| Variant | Probability | Steps | Early exit probability | Early exit after |
|---|---|---|---|---|
| WF_103 | 0.1333 | 14 | 100% | Step 13 (50%), Step 14 (50%) |
| WF_104 | 0.0667 | 15 | 100% | Step 15 (100%) |
| WF_105 | 0.1333 | 12 | 100% | Step 9 (50%), Step 12 (50%) |
| WF_108 | 0.0667 | 13 | 100% | Step 13 (100%) |
| WF_109 | 0.0667 | 14 | 100% | Step 14 (100%) |
| WF_1107 | 0.1333 | 13 | 100% | Step 3 (50%), Step 13 (50%) |

All incomplete variants share a common pattern: they start at `/hbw/unload` (except WF_104 which starts mid-process), proceed through machining operations, and terminate before reaching `/hbw/store`. Early exits occur at `/hw/human_review` (quality rejection), `/vgr/pick_up_and_transport` (transport failure), or `/hbw/get_empty_bucket` (bucket handling).

### 4.3 Common Routing Structure

All variants follow a three-phase structure:
1. **Phase 1 (Setup)**: `/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` (or direct to machining)
2. **Phase 2 (Machining)**: Variant-specific sequence of operations (burn, temper, mill, deburr, drill, sort, punch, etc.)
3. **Phase 3 (Completion)**: `/hw/human_review` → `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`

## 5. Early Exits

Early exits are modelled for all variants. Key patterns:

| Variant | Early exit probability | Exit point(s) |
|---|---|---|
| WF_101 | 50% | After `/hw/human_review` (step 12) |
| WF_102 | 50% | After `/hw/human_review` (step 10) |
| WF_103 | 100% | After `/vgr/pick_up_and_transport` (step 13, 50%) or `/hbw/get_empty_bucket` (step 14, 50%) |
| WF_104 | 100% | After `/vgr/pick_up_and_transport` (step 15) |
| WF_105 | 100% | After `/vgr/pick_up_and_transport` (step 9, 50%) or `/hw/human_review` (step 12, 50%) |
| WF_108 | 100% | After `/hbw/get_empty_bucket` (step 13) |
| WF_109 | 100% | After `/hbw/get_empty_bucket` (step 14) |
| WF_1106 | 50% | After `/vgr/pick_up_and_transport` (step 9) |
| WF_1107 | 100% | After `/hbw/store_empty_bucket` (step 3, 50%) or `/hbw/get_empty_bucket` (step 13, 50%) |

Early exits represent cases that do not reach `/hbw/store` (final storage). These are genuine process terminations (scrap, quality rejection, or abandonment), not observation-window truncation.

## 6. Queue Disciplines

### 6.1 hbw (Horizontal Band Transport) — **Activity Priority**

- **FIFO agreement**: 55.9% (34 decision points)
- **Best rule**: activity_priority (97.1% agreement)
- **FIFO rejected**: Yes
- **Learned priority order**: `/hbw/store` > `/hbw/store_empty_bucket` > `/hbw/get_empty_bucket` > `/hbw/unload`
- **Top overtakes**: `/hbw/store_empty_bucket` chosen over waiting `/hbw/unload` (55 occurrences)

The hbw resources serve multiple activity types. Completion-phase activities (`/hbw/store`, `/hbw/get_empty_bucket`) are prioritized over setup activities (`/hbw/unload`). This prevents completed workpieces from blocking the storage system.

**Modeling**: Use `simpy.PriorityResource` for hbw with priority order: `/hbw/store` (highest), `/hbw/store_empty_bucket`, `/hbw/get_empty_bucket`, `/hbw/unload` (lowest).

### 6.2 vgr (Vertical Gantry Robot) — **FIFO**

- **FIFO agreement**: 100% (10 decision points)
- **FIFO rejected**: No
- Only one activity type (`/vgr/pick_up_and_transport`), so no mixed-activity overtaking.

**Modeling**: Standard FIFO queue for vgr resources.

### 6.3 Other Resource Classes

No contention observed at dm, hw, mm, ov, pm, sm, wt resources (all waiting is extraneous — resource idle while case waits). FIFO is the default assumption.

## 7. Waiting Time Decomposition

| Resource class | N steps | Mean wait (s) | P90 wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|---|---|
| hbw | 46 | 289.0 | 923.6 | 18.1% | 17.6% | 64.3% |
| vgr | 55 | 26.4 | 78.7 | 45.6% | 0.0% | 54.4% |
| mm | 21 | 6.2 | 8.9 | 0.0% | 0.0% | 100.0% |
| ov | 18 | 6.2 | 9.5 | 0.0% | 0.0% | 100.0% |
| wt | 14 | 5.5 | 6.8 | 0.0% | 0.0% | 100.0% |
| hw | 14 | 3.9 | 7.5 | 0.0% | 0.0% | 100.0% |
| sm | 15 | 2.7 | 3.0 | 0.0% | 0.0% | 100.0% |
| pm | 5 | 3.2 | 4.7 | 0.0% | 0.0% | 100.0% |
| dm | 4 | 4.1 | 5.4 | 0.0% | 0.0% | 100.0% |

**Key findings**:
- **hbw**: 64% of waiting is extraneous (resource idle while case waits). This is hand-off/transport delay, not resource contention. The 17.6% prioritization share confirms non-FIFO queue discipline.
- **vgr**: 46% contention (resource busy with earlier cases), 54% extraneous. vgr is the main bottleneck for transport.
- **All other resources**: 100% extraneous waiting. Cases wait for hand-off signals while the resource is idle. This is characteristic of a sequential workflow engine where each step must be explicitly triggered.

## 8. Release Control

- **Verdict**: Open (bursty releases)
- **Total releases**: 17
- **Max WIP**: 12
- **Time-averaged WIP**: 6.87
- **WIP at release**: mean 5.41, median 5.0, range [0, 11]
- **Completion-triggered**: 0% of releases within 5s/30s of a completion (no lift over chance)

**Burst/gap regime**:
- **Burst IAT**: mean 1.59 s (cases within a burst arrive ~1.6 s apart)
- **Gap IAT**: mean 453.0 s (gaps between bursts average ~7.5 min)
- **Burst size**: mean 2.83 (range: 1–8)
- **Number of bursts**: 6

Cases arrive in bursts of 1–8 cases spaced ~1.6 s apart, with long gaps (~7.5 min) between bursts. No WIP cap or completion-triggered release mechanism detected.

**Modeling**: Use an open arrival stream with a burst/gap process. Do not use the mixed mean IAT (142.6 s); model the two regimes separately.

## 9. Intra-Case Concurrency

- **Cases with overlap**: 50% (9/18)
- **Overlapping steps per case**: 0.722 (all cases), 1.667 (completed cases)
- **Share of overlapping steps**: 6.8%

**Top overlapping pairs**:

| Previous activity | Next activity | Count | Mean overlap (s) |
|---|---|---|---|
| `/hbw/store_empty_bucket` | `/ov/burn` | 4 | 38.7 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 3 | 35.1 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 2 | 26.5 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 1 | 27.4 |
| `/hbw/get_empty_bucket` | `/mm/transport_from_to` | 1 | 31.2 |
| `/hbw/store_empty_bucket` | `/wt/pick_up_and_transport` | 1 | 30.1 |
| `/wt/pick_up_and_transport` | `/hbw/get_empty_bucket` | 1 | 4.6 |

**Interpretation**: The next step of a case is requested before the previous step releases its resource. The dominant pattern is `/hbw/store_empty_bucket` overlapping with subsequent activities (`/ov/burn`, `/vgr/pick_up_and_transport`). This is physically plausible: the workflow engine triggers the next activity while the current one is still running (pipelining).

**Modeling**: Model `/hbw/store_empty_bucket` → `/ov/burn` and `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` as concurrent steps (request next resource before releasing current one).

## 10. Spec Sections Written

The following spec sections have been written to the simulation spec:

- **resources**: 15 concrete resources, 9 classes, all capacity 1
- **variants**: 9 variants with full routing sequences, per-step resource assignments, early exit probabilities, and concurrent step flags
- **control_policies**: hbw priority queue, vgr FIFO, open bursty release, intra-case concurrency rules
- **initial_state**: 0 WIP at start, 3 right-censored cases excluded from estimation
- **window**: t₀, horizon, terminal/first activities

No deviations from the discovery evidence remain (verified via `check_spec_against_evidence`).

## 11. Assumptions and Caveats

1. **Low complete-case count**: Only 3/18 cases are complete. Routing for WF_101, WF_102, and WF_1106 is based on single complete cases each. Incomplete variant routings are the longest observed partial sequences and may not represent the full intended routing.
2. **Uniform variant mix**: All 9 variants have equal probability (1/9 ≈ 0.111) in the full dataset. The complete-case mix (WF_101: 33%, WF_102: 33%, WF_1106: 33%) is biased by censoring.
3. **Extraneous waiting**: 100% of waiting at most resources is extraneous (resource idle). This reflects the workflow engine's sequential triggering, not physical transport delays. Service time distributions should be estimated from observed `operation_end_time − time:timestamp(start)`.
4. **Failure handling**: 8 failed activity instances (4.2%) are observed. Retries appear as new activity instances. The spec models the successful routing; failure/retry logic is not captured in the topology.
5. **Bursty arrivals**: The release pattern shows 6 bursts over the observation window. The burst/gap parameters should be used for arrival modeling, not a single Poisson process.
