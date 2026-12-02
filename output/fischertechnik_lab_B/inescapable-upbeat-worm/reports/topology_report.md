# Topology & Control-Logic Discovery Report
**Fischertechnik Lab B — Phase 2**

---

## 1. Simulation Window

| Parameter | Value |
|---|---|
| Window start (t₀) | 2021-06-30T15:24:34.013477+00:00 |
| Horizon | 5,943.7 s (~99 min) |
| First activity | `/hbw/unload` |
| Terminal activity | `/hbw/store` |

---

## 2. Resources

15 concrete resources across 9 resource classes. All have capacity 1.

| Resource | Class | Capacity | Role |
|---|---|---|---|
| `hbw_1` | hbw | 1 | Hot bed welder (station 1) |
| `hbw_2` | hbw | 1 | Hot bed welder (station 2) |
| `vgr_1` | vgr | 1 | Vacuum gripper robot (1) |
| `vgr_2` | vgr | 1 | Vacuum gripper robot (2) |
| `ov_1` | ov | 1 | Oven (station 1) |
| `ov_2` | ov | 1 | Oven (station 2) |
| `wt_1` | wt | 1 | Water tank (station 1) |
| `wt_2` | wt | 1 | Water tank (station 2) |
| `mm_1` | mm | 1 | Milling machine (station 1) |
| `mm_2` | mm | 1 | Milling machine (station 2) |
| `sm_1` | sm | 1 | Sorting machine (station 1) |
| `sm_2` | sm | 1 | Sorting machine (station 2) |
| `pm_1` | pm | 1 | Punching machine |
| `dm_2` | dm | 1 | Drilling machine |
| `hw_1` | hw | 1 | Human workstation |

**Key structural pattern:** Most resource classes have two stations (1 and 2). Station 2 handles early process steps (unload, burn, initial milling/drilling), while station 1 handles later steps (finishing, deburring, final transport). The two vacuum gripper robots (`vgr_1`, `vgr_2`) bridge between stations.

---

## 3. Product Variants (9 observed)

### 3.1 Variant Summary

| Variant | Cases | Share | Completed | Early Exit Prob. | Main Seq. Length |
|---|---|---|---|---|---|
| WF_101 | 6 | 15.8% | 2 | 66.7% | 16 steps |
| WF_102 | 5 | 13.2% | 2 | 60.0% | 13 steps |
| WF_103 | 5 | 13.2% | 0 | 100% | 13 steps |
| WF_104 | 5 | 13.2% | 2 | 60.0% | 19 steps |
| WF_105 | 4 | 10.5% | 2 | 50.0% | 14 steps |
| WF_108 | 3 | 7.9% | 2 | 33.3% | 15 steps |
| WF_109 | 4 | 10.5% | 0 | 100% | 13 steps |
| WF_1106 | 4 | 10.5% | 2 | 50.0% | 14 steps |
| WF_1107 | 2 | 5.3% | 2 | 0.0% | 15 steps |

### 3.2 Variant Routing Details

#### WF_101 (15.8%, 16 steps)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/sort
→ /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport
→ /vgr/pick_up_and_transport → /hbw/store
```
- **Early exits:** 75% after `/hw/human_review` (step 12), 25% after `/vgr/pick_up_and_transport` (step 15)
- **Alternate sequences:** None observed

#### WF_102 (13.2%, 13 steps main)
```
/hbw/unload → /vgr/pick_up_and_transport → /ov/burn → /wt/pick_up_and_transport → /mm/drill
→ /sm/transport → /dm/lower → /vgr/pick_up_and_transport → /hw/human_review
→ /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store
```
- **Alternate sequence** (1 case): Includes `/hbw/store_empty_bucket` after first transport
- **Early exits:** 33% at `/hbw/unload` (failure), 33% at `/vgr/pick_up_and_transport` (failure), 33% at `/hw/human_review`
- **Failed attempts:** 3 (failure/rework events)

#### WF_103 (13.2%, 13 steps, no complete cases)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/transport
→ /pm/punch_recesses → /vgr/pick_up_and_transport → /hw/human_review
```
- **Early exits:** 100% — 80% after `/hw/human_review`, 20% after `/ov/burn`
- **Note:** No cases reach `/hbw/store`; longest observed sequence used as main routing

#### WF_104 (13.2%, 19 steps main)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn → /wt/pick_up_and_transport
→ /mm/mill → /sm/sort → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /wt/pick_up_and_transport
→ /mm/deburr → /sm/transport → /pm/punch_gill → /vgr/pick_up_and_transport → /hw/human_review
→ /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store
```
- **Alternate sequence** (1 case): Skips `/hbw/store_empty_bucket`
- **Early exits:** 33% at `/hbw/unload` (failure), 33% at `/ov/burn`, 33% at `/hw/human_review`
- **Failed attempts:** 4 (failure/rework events)

#### WF_105 (10.5%, 14 steps main)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /wt/pick_up_and_transport → /mm/deburr → /sm/sort → /vgr/pick_up_and_transport
→ /hw/human_review → /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport
→ /hbw/store
```
- **Alternate sequence** (1 case): Different transport ordering before store
- **Early exits:** 100% after `/sm/sort` (step 8)

#### WF_108 (7.9%, 15 steps)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn → /wt/pick_up_and_transport
→ /mm/drill → /mm/deburr → /sm/sort → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport
→ /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport
→ /hbw/store
```
- **Early exits:** 100% after `/hw/human_review` (step 10)
- **Alternate sequences:** None

#### WF_109 (10.5%, 13 steps, no complete cases)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/transport
→ /pm/punch_ribbing → /vgr/pick_up_and_transport → /hw/human_review
```
- **Early exits:** 100% after `/hw/human_review` (step 13)
- **Failed attempts:** 1
- **Note:** No cases reach `/hbw/store`

#### WF_1106 (10.5%, 14 steps main)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn → /wt/pick_up_and_transport
→ /mm/mill → /sm/transport → /dm/cylindrical_drill → /vgr/pick_up_and_transport → /hw/human_review
→ /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store
```
- **Alternate sequence** (1 case): Uses `/mm/transport_from_to` instead of `/mm/mill`
- **Early exits:** 50% after `/dm/cylindrical_drill`, 50% after `/hw/human_review`

#### WF_1107 (5.3%, 15 steps main)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /wt/pick_up_and_transport → /mm/transport_from_to → /sm/transport → /pm/punch_ribbing
→ /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport
→ /vgr/pick_up_and_transport → /hbw/store
```
- **Alternate sequence** (1 case): Uses `/mm/mill` + `/pm/punch_recesses` instead of `/mm/transport_from_to` + `/pm/punch_ribbing`
- **Early exits:** None (both cases complete)

### 3.3 Common Routing Patterns

All variants share a common backbone:
1. **Start:** `/hbw/unload` → `/vgr/pick_up_and_transport` (always on station 2 resources)
2. **Optional storage:** `/hbw/store_empty_bucket` (present in most variants, conditional)
3. **Processing:** `/ov/burn` is universal; followed by variant-specific machining (mill, drill, deburr, sort, punch)
4. **Quality gate:** `/hw/human_review` appears in all variants (major early exit point)
5. **Packaging:** `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store` (terminal)

---

## 4. Censoring Analysis

| Metric | Value |
|---|---|
| Total cases | 38 |
| Complete cases (reach `/hbw/store`) | 14 |
| Right-censored (cut by window end) | 0 |
| Left-censored (started before window) | 0 |
| Incomplete interior cases | 24 |
| Initial WIP at window start | 0 |

**Key finding:** 24 cases end inside the window without reaching `/hbw/store`. These are NOT window truncation artifacts — they are genuine early exits (scrap, rejection after human review, or process abandonment). Only `WF_102_16` is a single-event truncation artifact and is excluded.

**Early exit hotspots:**
- `/hw/human_review` — dominant early exit point across all variants (quality rejection)
- `/ov/burn` — some cases exit after burning
- `/sm/sort` — WF_105 cases exit after sorting
- `/dm/cylindrical_drill` — WF_1106 cases exit after drilling

---

## 5. Control Logic

### 5.1 Queue Discipline

| Resource Class | Best Rule | Agreement | FIFO Agreement | FIFO Rejected? |
|---|---|---|---|---|
| **hbw** | case_age | 98.5% | 50.0% | **Yes** |
| **vgr** | FIFO | 100.0% | 100.0% | No |

**hbw priority order** (learned from overtaking patterns):
1. `/hbw/store` (highest priority — completed cases exit first)
2. `/hbw/get_empty_bucket`
3. `/hbw/store_empty_bucket`
4. `/hbw/unload` (lowest priority — new cases wait)

**Evidence:** 66 decision points at hbw resources. The dominant overtaking pattern is `/hbw/store_empty_bucket` chosen over waiting `/hbw/unload` (110 overtakes). This means completed cases are prioritized for storage over new case unloading.

### 5.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| hbw | 144.8 | 27.5% | **28.3%** | 44.2% |
| vgr | 23.0 | 49.5% | 0.0% | 50.5% |
| All others | <7.0 | 0.0% | 0.0% | 100.0% |

**Key findings:**
- **hbw:** 28% of waiting is caused by later-enabled steps overtaking (non-FIFO queue discipline confirmed)
- **vgr:** 50% of waiting is extraneous (resource idle while case waits — hand-off/transport delay)
- **All other resources:** 100% extraneous waiting — delays are caused by upstream hand-off, not resource contention

### 5.3 Release Control

| Metric | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Max WIP | 9 |
| Time-averaged WIP | 5.91 |
| Number of bursts | 14 |
| Mean burst size | 2.7 |
| Burst IAT (within burst) | 2.4 s (median 1.4 s) |
| Gap IAT (between bursts) | 394.7 s (median 294.1 s) |
| Completion-triggered share (within 30s) | 23.7% (lift 1.39 over chance) |

**Interpretation:** Arrivals come in bursts of 1-9 cases (mean 2.7), with long gaps (mean 395s) between bursts. Releases are NOT strictly completion-triggered (only slight lift over chance). Model as open bursty arrivals.

### 5.4 Intra-Case Concurrency

| Metric | Value |
|---|---|
| Cases with overlap | 68.4% |
| Steps with overlap | 8.0% |
| Overlapping steps per completed case | 1.57 |

**Top 5 overlapping activity pairs:**

| Previous Activity | Next Activity | Count | Mean Overlap (s) |
|---|---|---|---|
| `/hbw/store_empty_bucket` | `/ov/burn` | 12 | 34.5 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 11 | 25.3 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 6 | 31.4 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 20.7 |
| `/hbw/store_empty_bucket` | `/wt/pick_up_and_transport` | 3 | 21.7 |

**Interpretation:** The next step is often scheduled before the previous step completes. This is physically plausible: while a part is being stored in the hot bed welder, the oven or next transport is already being prepared. Model these as concurrent SimPy processes.

---

## 6. Failure/Rework Events

| Metric | Value |
|---|---|
| Total activity instances | 461 |
| Successful completions | 452 |
| Failed completions | 9 |
| Failure rate | 1.95% |

Failed attempts observed in variants WF_102 (3 failures), WF_104 (4 failures), and WF_1107 (1 failure). Per context semantics, failures are modeled as **retry-on-same-resource with a delay**.

---

## 7. Spec Sections Written

| Section | Status |
|---|---|
| `window` | ✅ Written (t₀, horizon, terminal/first activity) |
| `resources` | ✅ Written (15 resources, 9 classes, capacity 1 each) |
| `variants` | ✅ Written (9 variants with full routing, probabilities, early exits) |
| `control_policies` | ✅ Written (hbw priority, vgr FIFO, bursty release, concurrency) |
| `initial_state` | ✅ Written (0 WIP at start, no excluded cases) |
| `assumptions` | ✅ Written (12 modeling assumptions) |

---

## 8. Deviations from Evidence

No deviations detected. All spec sections are consistent with the discovery tool evidence (`check_spec_against_evidence` returned zero deviations).

---

## 9. Key Modeling Decisions

1. **Priority queue for hbw:** Implemented as `simpy.PriorityResource` with activity-based priority order. This matches the 98.5% case_age agreement and explains the 28% prioritization share in waiting times.

2. **Early exits modeled:** Cases that stop mid-process (after human review, burn, sort, or drill) are modeled as early exits with variant-specific probabilities. These are NOT window truncation artifacts.

3. **Bursty arrivals:** Release pattern modeled as open bursty arrivals (14 bursts, mean size 2.7, gap IAT 395s, burst IAT 2.4s).

4. **Intra-case concurrency:** 5 concurrent activity pairs modeled where next step starts before previous completes.

5. **Non-deterministic routing:** Alternate sequences captured as separate sub-types within variants (e.g., WF_102 with/without `/hbw/store_empty_bucket`).

6. **Failure/rework:** Modeled as retry-on-same-resource with delay per context semantics.

7. **WF_102_16 excluded:** Single-event truncation artifact excluded from estimation.
