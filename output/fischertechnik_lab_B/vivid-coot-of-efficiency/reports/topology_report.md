# Topology Report — Fischertechnik Lab B

**Generated from**: `eventlog_cleaned.parquet` (1,383 rows, 461 activity instances, 38 cases)
**Observation window**: 2021-06-30 15:24:34 → 17:03:18 UTC (~5,944 s ≈ 99 min)

---

## 1 Dataset Summary

| Attribute | Value |
|---|---|
| Cases (workpieces) | 38 |
| Activity instances | 461 |
| Distinct activities | 20 |
| Distinct resources | 15 (9 resource classes) |
| Product variants | 9 |
| Success rate | 452/461 = 98.05% |
| Failure count | 9 |
| Complete cases (reach `/hbw/store`) | 14 |
| Incomplete interior cases | 24 |
| Right-censored cases | 0 |
| Left-censored cases | 0 |
| Initial WIP at window start | 0 |

---

## 2 Resources

15 concrete resources across 9 resource classes. All have capacity 1.

| Resource | Class | Activities Performed |
|---|---|---|
| `dm_2` | dm | `/dm/lower`, `/dm/cylindrical_drill` |
| `hbw_1` | hbw | `/hbw/get_empty_bucket`, `/hbw/store` |
| `hbw_2` | hbw | `/hbw/unload`, `/hbw/store_empty_bucket` |
| `hw_1` | hw | `/hw/human_review` |
| `mm_1` | mm | `/mm/mill`, `/mm/deburr`, `/mm/transport_from_to` |
| `mm_2` | mm | `/mm/mill`, `/mm/deburr`, `/mm/drill` |
| `ov_1` | ov | `/ov/burn`, `/ov/temper` |
| `ov_2` | ov | `/ov/burn` |
| `pm_1` | pm | `/pm/punch_gill`, `/pm/punch_recesses`, `/pm/punch_ribbing` |
| `sm_1` | sm | `/sm/sort`, `/sm/transport` |
| `sm_2` | sm | `/sm/sort`, `/sm/transport` |
| `vgr_1` | vgr | `/vgr/pick_up_and_transport` |
| `vgr_2` | vgr | `/vgr/pick_up_and_transport` |
| `wt_1` | wt | `/wt/pick_up_and_transport` |
| `wt_2` | wt | `/wt/pick_up_and_transport` |

### Resource Class Summary

| Class | Instances | Role |
|---|---|---|
| dm | 1 | Drilling / lowering |
| hbw | 2 | Bucket handling (unload, store, get_empty_bucket, store_empty_bucket) |
| hw | 1 | Human workstation (review) |
| mm | 2 | Machining (mill, deburr, drill, transport) |
| ov | 2 | Oven (burn, temper) |
| pm | 1 | Punching machine (gill, recesses, ribbing) |
| sm | 2 | Sorting / transport |
| vgr | 2 | AGV transport |
| wt | 2 | Water treatment transport |

---

## 3 Variant Routings

All 9 variants start at `/hbw/unload` and (when complete) end at `/hbw/store`.
Routings are derived from **complete cases only** (14 of 38).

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

### 3.2 Routing Details per Variant

#### WF_101 (16 steps, 100% main sequence)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/sort
→ /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport
→ /vgr/pick_up_and_transport → /hbw/store
```
- **Early exits**: 75% after step 12 (`/hw/human_review`), 25% after step 15 (last `/vgr/pick_up_and_transport`)
- **Resources**: hbw_2 → vgr_2 → hbw_2 → vgr_1 → ov_1 → ov_1 → wt_1 → mm_1 → mm_1 → sm_1 → vgr_1 → hw_1 → hbw_1 → vgr_1 → vgr_1 → hbw_1

#### WF_102 (13 steps main, 14 steps alternate)
```
Main: /hbw/unload → /vgr/pick_up_and_transport → /ov/burn → /wt/pick_up_and_transport
→ /mm/drill → /sm/transport → /dm/lower → /vgr/pick_up_and_transport → /hw/human_review
→ /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store
```
- **Alternate** (1 case): includes `/hbw/store_empty_bucket` after first transport
- **Early exits**: 33% at step 0 (`/hbw/unload` failure), 33% at step 8 (`/hw/human_review`), 33% at step 10 (`/vgr/pick_up_and_transport` failure)
- **Failed attempts**: 3 (including `/hbw/unload` failure, `/vgr/pick_up_and_transport` failure)

#### WF_103 (13 steps, no complete cases)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/transport
→ /pm/punch_recesses → /vgr/pick_up_and_transport → /hw/human_review
```
- **Early exits**: 100% — 80% after step 13 (`/hw/human_review`), 20% after step 5 (`/ov/burn`)
- **Note**: No complete cases; routing is longest observed partial sequence

#### WF_104 (19 steps main, 18 steps alternate)
```
Main: /hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn
→ /wt/pick_up_and_transport → /mm/mill → /sm/sort → /vgr/pick_up_and_transport
→ /vgr/pick_up_and_transport → /wt/pick_up_and_transport → /mm/deburr → /sm/transport
→ /pm/punch_gill → /vgr/pick_up_and_transport → /hw/human_review → /vgr/pick_up_and_transport
→ /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store
```
- **Alternate** (1 case): omits `/hbw/store_empty_bucket` after first transport
- **Early exits**: 33% at step 0 (`/hbw/unload` failure), 33% at step 4 (`/ov/burn`), 33% at step 14 (`/hw/human_review`)
- **Failed attempts**: 4

#### WF_105 (14 steps main, 14 steps alternate)
```
Main: /hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /wt/pick_up_and_transport → /mm/deburr → /sm/sort → /vgr/pick_up_and_transport
→ /hw/human_review → /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport
→ /hbw/store
```
- **Alternate** (1 case): different vgr transport ordering near end
- **Early exits**: 100% after step 8 (`/sm/sort`) — 2 of 4 cases exit here

#### WF_108 (15 steps, 100% main sequence)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn
→ /wt/pick_up_and_transport → /mm/drill → /mm/deburr → /sm/sort → /vgr/pick_up_and_transport
→ /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport
→ /vgr/pick_up_and_transport → /hbw/store
```
- **Early exits**: 33% after step 10 (`/hw/human_review`)

#### WF_109 (13 steps, no complete cases)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/transport
→ /pm/punch_ribbing → /vgr/pick_up_and_transport → /hw/human_review
```
- **Early exits**: 100% after step 13 (`/hw/human_review`)
- **Failed attempts**: 1
- **Note**: No complete cases; routing is longest observed partial sequence

#### WF_1106 (14 steps main, 14 steps alternate)
```
Main: /hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn
→ /wt/pick_up_and_transport → /mm/mill → /sm/transport → /dm/cylindrical_drill
→ /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport
→ /vgr/pick_up_and_transport → /hbw/store
```
- **Alternate** (1 case): uses `/mm/transport_from_to` instead of `/mm/mill`
- **Early exits**: 50% after step 8 (`/dm/cylindrical_drill`), 50% after step 10 (`/hw/human_review`)

#### WF_1107 (15 steps main, 15 steps alternate)
```
Main: /hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /wt/pick_up_and_transport → /mm/transport_from_to → /sm/transport → /pm/punch_ribbing
→ /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport
→ /vgr/pick_up_and_transport → /hbw/store
```
- **Alternate** (1 case): uses `/mm/mill` + `/pm/punch_recesses` instead of `/mm/transport_from_to` + `/pm/punch_ribbing`
- **Early exits**: 0% — both cases complete
- **Failed attempts**: 1

### 3.3 Common Routing Patterns

All variants share a common structure:
1. **Entry**: `/hbw/unload` (hbw_2) → `/vgr/pick_up_and_transport` (vgr_2)
2. **Optional bucket storage**: `/hbw/store_empty_bucket` (hbw_2) — present in most variants
3. **Processing phase**: variant-specific machining (burn, temper, mill, deburr, drill, punch, sort)
4. **Quality gate**: `/hw/human_review` (hw_1) — universal step before completion
5. **Exit**: `/hbw/get_empty_bucket` (hbw_1) → `/vgr/pick_up_and_transport` (vgr_1) → `/hbw/store` (hbw_1)

### 3.4 Optional Steps

- `/hbw/store_empty_bucket`: Present in most variants but absent in some WF_102 and WF_104 alternate routings (50% step presence in complete cases for those variants)
- `/mm/transport_from_to`: Alternate to `/mm/mill` in WF_1106 and WF_1107

---

## 4 Control Logic

### 4.1 Queue Discipline

| Resource Class | Decision Points | Best Rule | Agreement | FIFO Rejected? |
|---|---|---|---|---|
| **hbw** | 66 | case_age (≈ activity_priority) | 98.5% | **Yes** (FIFO: 50%) |
| **vgr** | 21 | FIFO | 100% | No |

**hbw priority order** (learned from overtaking patterns):
1. `/hbw/store` (highest priority — completed workpieces exit first)
2. `/hbw/get_empty_bucket`
3. `/hbw/store_empty_bucket`
4. `/hbw/unload` (lowest priority — new workpieces enter last)

**Top overtaking pattern**: `/hbw/store_empty_bucket` chosen over waiting `/hbw/unload` (110 occurrences). This means the HBW prioritizes storing empty buckets over unloading new workpieces.

**Implementation**: Use `simpy.PriorityResource` for hbw class with the learned priority order. Use standard FIFO for vgr.

### 4.2 Waiting Time Decomposition

| Resource Class | Steps | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|---|
| hbw | 104 | 144.8 | 27.5% | **28.3%** | 44.2% |
| vgr | 127 | 23.0 | 49.5% | 0% | 50.5% |
| mm | 54 | 4.9 | 0% | 0% | 100% |
| ov | 47 | 5.0 | 0% | 0% | 100% |
| wt | 41 | 4.7 | 0% | 0% | 100% |
| sm | 37 | 2.3 | 0% | 0% | 100% |
| hw | 30 | 2.9 | 0% | 0% | 100% |
| dm | 8 | 2.3 | 0% | 0% | 100% |
| pm | 13 | 1.9 | 0% | 0% | 100% |

**Key findings**:
- **hbw** is the main bottleneck: mean wait 144.8s, with 28% caused by prioritization (non-FIFO overtaking) and 27.5% by contention
- **vgr** has moderate contention (49.5%) but no prioritization — pure FIFO queueing
- All other resources show 100% extraneous waiting — delays are due to hand-off/transport, not resource contention

### 4.3 Release Control

| Metric | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Max WIP | 9 |
| Time-averaged WIP | 5.91 |
| WIP at release (mean ± std) | 5.0 ± 2.3 |
| Release bursts | 14 |
| Mean burst size | 2.7 |
| Mean burst IAT | 2.4 s |
| Mean gap IAT | 394.7 s |
| Completion-triggered (within 30s) | 23.7% (lift 1.39 over chance) |

Releases come in **bursts** (mean 2.7 cases per burst, spaced ~2.4s apart) separated by long gaps (mean ~395s). There is mild evidence of completion-triggered release (23.7% within 30s of a completion, lift 1.39), but the dominant pattern is bursty open release.

**Modeling guidance**: Use a two-regime arrival process — gap process between bursts and burst-size arrivals per burst.

### 4.4 Intra-Case Concurrency

| Metric | Value |
|---|---|
| Cases with overlapping steps | 68.4% (26/38) |
| Overlapping steps per case (all) | 0.974 |
| Overlapping steps per completed case | 1.571 |
| Share of steps overlapping | 8.0% |

**Top overlapping activity pairs**:

| Previous Activity | Next Activity | Count | Mean Overlap (s) |
|---|---|---|---|
| `/hbw/store_empty_bucket` | `/ov/burn` | 12 | 34.5 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 11 | 25.3 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 6 | 31.4 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 20.7 |
| `/hbw/store_empty_bucket` | `/wt/pick_up_and_transport` | 3 | 21.7 |

**Interpretation**: The next step is often requested before the previous one completes. This is physically plausible — e.g., while the HBW stores an empty bucket, the oven burn process is already being initiated. Model these as concurrent SimPy processes.

**Concurrent pairs to model**:
1. `/hbw/store_empty_bucket` || `/ov/burn`
2. `/hbw/store_empty_bucket` || `/vgr/pick_up_and_transport`
3. `/hbw/get_empty_bucket` || `/vgr/pick_up_and_transport`
4. `/vgr/pick_up_and_transport` || `/hbw/get_empty_bucket`
5. `/hbw/store_empty_bucket` || `/wt/pick_up_and_transport`

---

## 5 Censoring and Data Quality

### 5.1 Window Edge Analysis

- **Right-censored**: 0 cases (no cases cut by window end)
- **Left-censored**: 0 cases (no cases started before window)
- **Initial WIP**: 0 cases in progress at window start

### 5.2 Incomplete Interior Cases

24 of 38 cases end inside the window without reaching `/hbw/store`. These are classified as **early exits** (scrap, abandonment, or rejection after quality review), NOT window truncation.

**Early exit patterns by variant**:
- WF_103: 100% early exit (no complete cases) — exits at `/hw/human_review` or `/ov/burn`
- WF_109: 100% early exit (no complete cases) — exits at `/hw/human_review`
- WF_101: 66.7% early exit — mostly after `/hw/human_review`
- WF_102: 60% early exit — includes failures at `/hbw/unload` and `/vgr/pick_up_and_transport`
- WF_104: 60% early exit — includes failures at `/hbw/unload`

### 5.3 Failure Handling

9 activity instances have `lifecycle:state = "failure"`. These are genuine factory failures:
- Some cases terminate immediately after failure (early exit due to scrap)
- Some cases retry after failure (rework on same resource)
- Per context: model failures as retry-on-same-resource with delay; exclude only cases that terminate immediately after failure with no recovery

### 5.4 Truncation Artifacts

Per context: `WF_102_16` single event is a truncation artifact. Only cases that terminate immediately after a failure with no recovery are excluded from routing estimation.

---

## 6 Spec Sections Written

The following spec sections have been written to the simulation spec:

| Section | Status |
|---|---|
| `window` | ✅ Written (t0, horizon, terminal/first activity) |
| `resources` | ✅ Written (15 resources, 9 classes, capacity 1 each) |
| `variants` | ✅ Written (9 variants with full routings, probabilities, early exits) |
| `control_policies` | ✅ Written (hbw priority queue, vgr FIFO, bursty release, concurrency) |
| `initial_state` | ✅ Written (WIP=0, no excluded cases) |

### 6.1 Deviations from Evidence

**None**. The spec matches all discovery tool findings without deviation.

---

## 7 Assumptions and Decisions

1. **Early exits are modeled**: Cases stopping mid-process (after `/hw/human_review`, `/ov/burn`, etc.) are modeled as early exits with variant-specific probabilities, not as window truncation.

2. **hbw uses priority queue**: The HBW resource class uses activity-based priority (`/hbw/store` > `/hbw/get_empty_bucket` > `/hbw/store_empty_bucket` > `/hbw/unload`) instead of FIFO, based on 98.5% agreement with case_age/activity_priority rules.

3. **vgr uses FIFO**: The AGV resource class uses strict FIFO queueing (100% agreement).

4. **Intra-case concurrency**: 5 concurrent step pairs are modeled where the next step starts before the previous completes (observed in 68.4% of cases).

5. **Bursty release**: Arrivals follow a two-regime burst/gap pattern rather than a simple Poisson process.

6. **Optional `/hbw/store_empty_bucket`**: This step is conditional (present in most but not all variant instances). It is captured in the routing with appropriate step presence probabilities.

7. **WF_103 and WF_109 have no complete cases**: Their routings are based on the longest observed partial sequences. Early exit probability is set to 1.0 for these variants.

8. **Failure/rework modeled as retry**: Per context instructions, failures are modeled as retry-on-same-resource with delay. Only cases terminating immediately after failure with no recovery are excluded.
