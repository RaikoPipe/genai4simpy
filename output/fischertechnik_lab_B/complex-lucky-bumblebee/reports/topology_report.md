# Topology Report — Phase 2: Topology & Control-Logic Discovery

**Dataset**: `eventlog_cleaned.parquet` | **Cases**: 38 | **Activity instances**: 461 | **Time span**: ~99 min

---

## 1. Observation Window & Censoring

| Parameter | Value |
|---|---|
| Window start (t₀) | 2021-06-30T15:24:34.013477+00:00 |
| Horizon | 5 943.7 s (~99 min) |
| Inferred first activity | `/hbw/unload` |
| Inferred terminal activity | `/hbw/store` |
| Complete cases | 14 / 38 (36.8%) |
| Right-censored | 0 |
| Left-censored | 0 |
| Incomplete interior | 24 cases |
| Initial WIP at t₀ | 0 |

**Key finding**: 24 cases end inside the window without reaching `/hbw/store`. These are **not** window truncation artifacts — they are genuine early exits (scrap, abandonment after human review, or unrecovered failures). Routing and variant-mix estimates use the 14 complete cases only.

---

## 2. Resources

15 concrete resources across 9 resource classes. All have capacity 1.

| Resource | Class | Capacity | Role |
|---|---|---|---|
| `hbw_1` | hbw | 1 | Handling base unit 1 (store, get_empty_bucket) |
| `hbw_2` | hbw | 1 | Handling base unit 2 (unload, store_empty_bucket) |
| `vgr_1` | vgr | 1 | Vertical gripper 1 (pick_up_and_transport) |
| `vgr_2` | vgr | 1 | Vertical gripper 2 (pick_up_and_transport) |
| `ov_1` | ov | 1 | Oven 1 (burn, temper) |
| `ov_2` | ov | 1 | Oven 2 (burn) |
| `mm_1` | mm | 1 | Milling machine 1 (mill, deburr, transport_from_to) |
| `mm_2` | mm | 1 | Milling machine 2 (mill, drill) |
| `sm_1` | sm | 1 | Sorting machine 1 (sort, transport) |
| `sm_2` | sm | 1 | Sorting machine 2 (sort, transport) |
| `wt_1` | wt | 1 | Wheel transport 1 |
| `wt_2` | wt | 1 | Wheel transport 2 |
| `pm_1` | pm | 1 | Punch machine (punch_gill, punch_recesses, punch_ribbing) |
| `dm_2` | dm | 1 | Drill machine (lower, cylindrical_drill) |
| `hw_1` | hw | 1 | Human workstation (human_review) |

---

## 3. Product Variants & Routing

9 variants observed. Probabilities based on all 38 released cases.

### Variant Summary

| Variant | Probability | Cases | Completed | Steps (main) | Early Exit P | Key Early Exit Points |
|---|---|---|---|---|---|---|
| **WF_101** | 0.158 | 6 | 2 | 16 | 0.667 | /hw/human_review (75%), /vgr/pick_up_and_transport (25%) |
| **WF_102** | 0.132 | 5 | 2 | 13 | 0.600 | /hw/human_review, /vgr (failure), /hbw/unload (failure) |
| **WF_103** | 0.132 | 5 | 0 | 13 | 1.000 | /hw/human_review (80%), /ov/burn (20%) |
| **WF_104** | 0.132 | 5 | 2 | 19 | 0.600 | /hw/human_review, /ov/burn, /hbw/unload (failure) |
| **WF_105** | 0.105 | 4 | 2 | 14 | 0.500 | /sm/sort (100%) |
| **WF_108** | 0.079 | 3 | 2 | 15 | 0.333 | /hw/human_review (100%) |
| **WF_109** | 0.105 | 4 | 0 | 13 | 1.000 | /hw/human_review (100%) |
| **WF_1106** | 0.105 | 4 | 2 | 14 | 0.500 | /hw/human_review (50%), /dm/cylindrical_drill (50%) |
| **WF_1107** | 0.053 | 2 | 2 | 15 | 0.000 | — |

### Routing Patterns

All variants share a common backbone:
1. **Entry**: `/hbw/unload` → `/vgr/pick_up_and_transport` → (optional `/hbw/store_empty_bucket`)
2. **Processing**: variant-specific sequence through `ov`, `mm`, `sm`, `pm`, `dm` resources
3. **Quality gate**: `/hw/human_review` (present in all variants)
4. **Exit**: `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`

**Conditional step**: `/hbw/store_empty_bucket` appears in ~50% of variants at position 3 (after initial transport). It is optional and variant-dependent.

**Non-deterministic routing**: Some variants have alternative sequences:
- **WF_102**: 1 case includes `/hbw/store_empty_bucket` at position 3 (vs. main sequence without it)
- **WF_104**: 1 case omits `/hbw/store_empty_bucket` at position 3
- **WF_105**: 1 case has different vgr transport ordering near exit
- **WF_1106**: 1 case uses `/mm/transport_from_to` instead of `/mm/mill`
- **WF_1107**: 1 case uses `/mm/mill` + `/pm/punch_recesses` vs. main `/mm/transport_from_to` + `/pm/punch_ribbing`

### Early Exits (Scrap/Abandonment)

Early exits are genuine process terminations (not window truncation):
- **After `/hw/human_review`**: Most common exit point — cases rejected after quality inspection
- **After `/hbw/unload` (failure)**: Cases that fail at entry and never recover (WF_102, WF_104)
- **After `/vgr/pick_up_and_transport` (failure)**: Transport failures with no recovery (WF_102)
- **After `/sm/sort`**: Cases exit after sorting (WF_105)
- **After `/dm/cylindrical_drill`**: Mid-process exit (WF_1106)

---

## 4. Control Logic

### 4.1 Queue Discipline

| Resource Class | Best Rule | Agreement | FIFO Rejected? | Priority Order |
|---|---|---|---|---|
| **hbw** | case_age / activity_priority | 98.5% / 97% | **Yes** (50%) | `/hbw/store` > `/hbw/get_empty_bucket` > `/hbw/store_empty_bucket` > `/hbw/unload` |
| **vgr** | FIFO | 100% | No | — |
| Other classes | — | — | No contention | FIFO (default) |

**Finding**: The `hbw` resource class uses a **priority queue** where completion-related activities (`/hbw/store`, `/hbw/get_empty_bucket`) are served before entry activities (`/hbw/unload`). This is consistent with a "clear the line" policy — finished products are stored before new ones are unloaded.

**Evidence**: 66 decision points at hbw resources. The dominant overtaking pattern is `/hbw/store_empty_bucket` chosen over waiting `/hbw/unload` (110 overtakes).

### 4.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| **hbw** | 144.8 | 27.5% | **28.3%** | 44.2% |
| **vgr** | 23.0 | 49.5% | 0% | 50.5% |
| All others | ≤6.3 | 0% | 0% | 100% |

**Key findings**:
- **hbw**: 28% of waiting is due to prioritization (later-enabled steps overtaking earlier ones). This confirms the non-FIFO queue discipline.
- **vgr**: 50% of waiting is extraneous (resource idle while case waits) — likely hand-off/transport delays.
- **All other resources**: 100% extraneous waiting — no contention, delays are purely hand-off/transport.

### 4.3 Release Control

| Parameter | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Max WIP | 9 |
| Time-averaged WIP | 5.91 |
| Release pattern | Two-regime: bursts + gaps |
| Burst size (mean) | 2.7 |
| Burst IAT (mean) | 2.4 s |
| Gap IAT (mean) | 394.7 s |
| Completion-triggered share (within 30s) | 23.7% (lift 1.39 over chance) |

**Finding**: Releases come in bursts (mean 2.7 cases per burst, spaced ~2.4s apart), separated by long gaps (mean ~395s). This is NOT completion-triggered or WIP-capped. Model as an open arrival stream with burst/gap structure.

### 4.4 Intra-Case Concurrency

| Overlapping Pair | Count | Mean Overlap (s) |
|---|---|---|
| `/hbw/store_empty_bucket` → `/ov/burn` | 12 | 34.5 |
| `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` | 11 | 25.3 |
| `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` | 6 | 31.4 |
| `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` | 5 | 20.7 |
| `/hbw/store_empty_bucket` → `/wt/pick_up_and_transport` | 3 | 21.7 |

**Finding**: 68.4% of cases have at least one overlapping step pair. The dominant pattern is that the next step is requested while the previous step is still running (e.g., `/ov/burn` is scheduled while `/hbw/store_empty_bucket` is still executing). This is physically plausible — the system pre-schedules downstream resources to reduce idle time.

**Modeling**: These 4 pairs are modelled as concurrent steps (`concurrent_with_previous: true`) in the variant definitions.

---

## 5. Failure Handling

9 failure events observed across 461 activity instances (success rate: 98.0%).

- Failures at `/hbw/unload` and `/vgr/pick_up_and_transport` result in case termination (no recovery observed)
- These are modelled as **early exits** in the variant definitions
- No retry-on-same-resource pattern was observed in the data

---

## 6. Spec Sections Written

The following sections have been written to the simulation spec:

- **window**: t₀, horizon, terminal/first activities
- **resources**: 15 resources, 9 classes, all capacity 1
- **variants**: 9 variants with full routing, resource assignments, early exits, and concurrency flags
- **control_policies**: hbw priority queue, vgr FIFO, open bursty release, 4 concurrent pairs
- **initial_state**: 0 WIP at start
- **assumptions**: 13 modelling assumptions documented

No deviations from evidence were found (`check_spec_against_evidence` returned empty).

---

## 7. Modelling Notes

1. **WF_103 and WF_109** have 100% early exit probability — no complete cases were observed. Their main sequences are the longest observed partial paths. These variants always exit at `/hw/human_review` (quality rejection) or earlier.

2. **Variant probabilities** use all 38 released cases (not just 14 complete) to avoid truncation bias in the mix estimate.

3. **The `/hbw/store_empty_bucket` step** is conditional — present in some variants at position 3, absent in others. It is captured in the main sequence where observed.

4. **hbw priority queue** must be implemented with `simpy.PriorityResource` using the learned activity priority order.

5. **Bursty arrivals** should model both the gap process (between bursts) and burst size distribution, not just the overall mean inter-arrival time.
