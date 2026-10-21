# Topology Report — Fischertechnik Lab C

## 1. Observation Window

| Parameter | Value |
|---|---|
| Window start (t₀) | 2021-07-01T18:48:23.227456+00:00 |
| Horizon | 5,461.5 s (~91 min) |
| Terminal activity | `/hbw/store` |
| First activity | `/hbw/unload` |

## 2. Censoring Summary

| Metric | Value |
|---|---|
| Total cases | 37 |
| Complete cases | 13 |
| Right-censored | 0 |
| Left-censored | 0 |
| Incomplete interior | 24 |
| Initial WIP at window start | 0 |

**Key finding:** 24 cases end inside the window without reaching `/hbw/store`. These are NOT window truncation — they are early exits (scrap, abandonment, or rework loops). Only 13 cases are complete and used for routing estimation.

## 3. Resources (15 concrete resources, 9 resource classes)

| Resource | Class | Capacity | Track | Notes |
|---|---|---|---|---|
| `hbw_1` | hbw | 1 | Track 1 | High Bay Warehouse, priority queue |
| `hbw_2` | hbw | 1 | Track 2 | High Bay Warehouse, priority queue |
| `vgr_1` | vgr | 1 | Shared | Vertical Gripper, FIFO |
| `vgr_2` | vgr | 1 | Shared | Vertical Gripper, FIFO |
| `ov_1` | ov | 1 | Track 1 | Oven |
| `ov_2` | ov | 1 | Track 2 | Oven |
| `mm_1` | mm | 1 | Track 1 | Milling Machine |
| `mm_2` | mm | 1 | Track 2 | Milling Machine |
| `wt_1` | wt | 1 | Track 1 | Workpiece Transporter |
| `wt_2` | wt | 1 | Track 2 | Workpiece Transporter |
| `sm_1` | sm | 1 | Track 1 | Sorting Machine |
| `sm_2` | sm | 1 | Track 2 | Sorting Machine |
| `hw_1` | hw | 1 | Shared | Human Workstation (shop-floor-1 only) |
| `pm_1` | pm | 1 | Shared | Punching Machine (shop-floor-1 only) |
| `dm_2` | dm | 1 | Track 2 | Drill Mill (shop-floor-2 only) |

**Two parallel tracks:**
- **Track 1:** `ov_1`, `mm_1`, `wt_1`, `sm_1`
- **Track 2:** `ov_2`, `mm_2`, `wt_2`, `sm_2`
- **Shared:** `vgr_1`, `vgr_2`, `hw_1`, `pm_1`
- **Single-instance exceptions:** `pm_1` (shop-floor-1 only), `dm_2` (shop-floor-2 only)

## 4. Variant Routing (9 variants)

### Variant Mix (all cases)

| Variant | Share | Cases | Completed | Early Exit Prob. |
|---|---|---|---|---|
| WF_1106 | 16.2% | 6 | 1 | 83.3% |
| WF_102 | 13.5% | 5 | 2 | 60.0% |
| WF_103 | 13.5% | 5 | 2 | 60.0% |
| WF_101 | 10.8% | 4 | 2 | 50.0% |
| WF_105 | 10.8% | 4 | 2 | 50.0% |
| WF_1107 | 10.8% | 4 | 1 | 75.0% |
| WF_104 | 8.1% | 3 | 0 | 100% |
| WF_108 | 8.1% | 3 | 1 | 66.7% |
| WF_109 | 8.1% | 3 | 2 | 33.3% |

### Routing Sequences (from complete cases)

#### WF_101 (Track 1 — standard milling path)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket
→ /vgr/pick_up_and_transport → /ov/burn → /ov/temper
→ /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/sort
→ /vgr/pick_up_and_transport → /hw/human_review
→ /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store
```
- **Early exit:** 50% fail at `/hbw/unload` (failure state)

#### WF_102 (Track 2 — drill + dm path)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket
→ /ov/burn → /wt/pick_up_and_transport → /mm/drill → /sm/transport → /dm/lower
→ /vgr/pick_up_and_transport → /hw/human_review
→ /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store
```
- **Early exit:** 60% (at `/vgr/pick_up_and_transport` or `/mm/drill`)

#### WF_103 (Track 1 — milling + punch_recesses)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket
→ /vgr/pick_up_and_transport → /ov/burn → /ov/temper
→ /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/transport
→ /pm/punch_recesses → /vgr/pick_up_and_transport → /hw/human_review
→ /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store
```
- **Early exit:** 60% (at `/hw/human_review`, `/vgr/pick_up_and_transport`)

#### WF_104 (Rework loop variant — no complete cases)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket
→ /ov/burn → /wt/pick_up_and_transport → /sm/sort
→ /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /wt/pick_up_and_transport
→ /mm/deburr → /sm/transport → /pm/punch_gill → /vgr/pick_up_and_transport → /hw/human_review
→ /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn
→ /wt/pick_up_and_transport → /mm/mill → /sm/sort
→ /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport
```
- **Note:** Quality rework loop (failed human review → reprocessed). No complete cases observed.
- **Early exit:** 100% (at various points: `/vgr/pick_up_and_transport`, `/sm/sort`)

#### WF_105 (Track 1 — short milling path)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket
→ /vgr/pick_up_and_transport → /ov/burn → /wt/pick_up_and_transport
→ /mm/deburr → /sm/sort → /vgr/pick_up_and_transport → /hw/human_review
→ /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store
```
- **Early exit:** 50% (at `/sm/sort`)

#### WF_108 (Track 2 — drill + deburr)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket
→ /ov/burn → /wt/pick_up_and_transport → /mm/drill → /mm/deburr → /sm/sort
→ /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hw/human_review
→ /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store
```
- **Early exit:** 66.7% (at `/vgr/pick_up_and_transport`, `/sm/sort`)

#### WF_109 (Track 1 — milling + punch_ribbing)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket
→ /vgr/pick_up_and_transport → /ov/burn → /ov/temper
→ /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/transport
→ /pm/punch_ribbing → /vgr/pick_up_and_transport → /hw/human_review
→ /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store
```
- **Early exit:** 33.3% (at `/mm/deburr`)

#### WF_1106 (Track 2 — conditional routing: drill vs cylindrical_drill)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket
→ /ov/burn → /wt/pick_up_and_transport → /mm/transport_from_to → /sm/transport → /dm/drill
→ /vgr/pick_up_and_transport → /hw/human_review
→ /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store
```
- **Early exit:** 83.3% (at `/dm/drill` [60%] or `/dm/cylindrical_drill` [40%])
- **Note:** Single process model with conditional routing between `/dm/drill` and `/dm/cylindrical_drill`

#### WF_1107 (Track 1 — punch_gill path)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket
→ /vgr/pick_up_and_transport → /ov/burn → /mm/transport_from_to → /sm/transport
→ /pm/punch_gill → /vgr/pick_up_and_transport → /hw/human_review
→ /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store
```
- **Early exit:** 75% (at `/pm/punch_gill`, `/vgr/pick_up_and_transport`, `/hbw/unload`)

## 5. Control Logic

### 5.1 Queue Discipline

| Resource Class | Best Rule | Agreement | FIFO Rejected? | Priority Order |
|---|---|---|---|---|
| **hbw** | case_age | 98.9% | **Yes** (37.9%) | `/hbw/store_empty_bucket` > `/hbw/store` > `/hbw/get_empty_bucket` > `/hbw/unload` |
| **mm** | FIFO | 100% | No | — |
| **vgr** | FIFO | 68.0% | No | — |

**Key finding:** HBW resources use a priority queue where storage operations (`store_empty_bucket`, `store`, `get_empty_bucket`) are prioritized over new unloads. This is physically plausible: the warehouse must clear space before accepting new workpieces.

### 5.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| hbw | 177.9 | 23.5% | 26.1% | 50.5% |
| vgr | 19.4 | 52.9% | 0.0% | 47.1% |
| ov | 5.0 | 0.0% | 0.0% | 100% |
| wt | 6.5 | 0.0% | 0.0% | 100% |
| mm | 4.8 | 0.0% | 0.0% | 100% |
| sm | 2.5 | 0.0% | 0.0% | 100% |
| dm | 3.0 | 0.0% | 0.0% | 100% |
| pm | 3.2 | 0.0% | 0.0% | 100% |
| hw | 3.1 | 0.0% | 0.0% | 100% |

**Key findings:**
- **HBW** is the main bottleneck: mean wait 177.9s, with 26% due to prioritization (non-FIFO overtaking) and 50% extraneous (hand-off/transport delays).
- **VGR** has moderate contention (53%) but no prioritization.
- All other resources have 100% extraneous waiting (delays are caused by upstream hand-offs, not resource contention).

### 5.3 Release Control

| Metric | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Max WIP | 9 |
| Time-averaged WIP | 6.07 |
| Mean WIP at release | 5.03 |
| Burst size (mean) | 3.1 |
| Burst IAT (mean) | 2.0 s |
| Gap IAT (mean) | 418.8 s |
| Number of bursts | 12 |

**Key finding:** Arrivals come in bursts of ~3 workpieces spaced ~2s apart, with gaps of ~419s between bursts. This is NOT completion-triggered or WIP-capped. Model as a bursty arrival process.

### 5.4 Intra-Case Concurrency

| Overlapping Pair | Count | Mean Overlap (s) |
|---|---|---|
| `/hbw/store_empty_bucket` → `/ov/burn` | 17 | 35.5 |
| `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` | 13 | 28.8 |
| `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` | 5 | 17.2 |
| `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` | 4 | 22.3 |

**Key finding:** 81.1% of cases have at least one overlapping step pair. The most material overlaps are:
1. `/hbw/store_empty_bucket` overlaps with `/ov/burn` (35.5s mean overlap) — the oven starts heating while the bucket is still being stored.
2. `/hbw/store_empty_bucket` overlaps with `/vgr/pick_up_and_transport` (28.8s mean overlap) — transport is initiated before storage completes.

These must be modelled as concurrent processes, not strictly sequential steps.

## 6. Early Exits (Scrap/Abandonment)

| Variant | Early Exit Prob. | Exit Points |
|---|---|---|
| WF_104 | 100% | `/vgr/pick_up_and_transport` (failure), `/sm/sort`, `/vgr/pick_up_and_transport` |
| WF_1106 | 83.3% | `/dm/drill` (60%), `/dm/cylindrical_drill` (40%) |
| WF_1107 | 75% | `/pm/punch_gill`, `/vgr/pick_up_and_transport` (failure), `/hbw/unload` |
| WF_108 | 66.7% | `/vgr/pick_up_and_transport`, `/sm/sort` |
| WF_102 | 60% | `/vgr/pick_up_and_transport`, `/mm/drill` |
| WF_103 | 60% | `/hw/human_review`, `/vgr/pick_up_and_transport` (failure) |
| WF_101 | 50% | `/hbw/unload` (failure) |
| WF_105 | 50% | `/sm/sort` |
| WF_109 | 33.3% | `/mm/deburr` |

**Note:** High early exit rates are driven by the short observation window (~91 min) relative to full process durations. Many cases are still in progress at window end. These are modelled as real scrap/abandonment events based on `lifecycle:state` outcomes.

## 7. Modelling Assumptions

1. **WF_104 rework loop:** Treated as a quality rework loop (failed human review → reprocessed). The long sequence with repeated `/ov/burn` and `/sm/sort` steps reflects rework cycles.
2. **Truncated cases:** 1–2 activity stubs ending on non-terminal activity with no complete/failure are dropped as missing data; short sequences ending on a failure state are kept as real scrap.
3. **WF_1106 variability:** Modelled as a single process model with conditional routing (`/dm/drill` vs `/dm/cylindrical_drill`).
4. **Two parallel production tracks:** `ov_1/mm_1/wt_1/sm_1` (track 1) and `ov_2/mm_2/wt_2/sm_2` (track 2) are separate capacity pools linked only for workpiece exchange.
5. **Single-instance exceptions:** `pm_1` and `hw_1` are shop-floor-1 only; `dm_2` is shop-floor-2 only.
6. **HBW priority queue:** Storage operations are prioritized over new unloads (case_age rule, 98.9% agreement).
7. **Bursty arrivals:** Model as burst process (mean burst size 3.1, gap IAT 419s, burst IAT 2s).
8. **Intra-case concurrency:** `/hbw/store_empty_bucket` runs concurrently with `/ov/burn` and `/vgr/pick_up_and_transport`.

## 8. Evidence Files

| Analysis | Evidence File |
|---|---|
| Censoring | `reports/evidence/detect_censoring.json` |
| Variant routings | `reports/evidence/discover_variant_routings.json` |
| Dispatching rules | `reports/evidence/test_dispatching_rules.json` |
| Waiting time decomposition | `reports/evidence/decompose_waiting_times.json` |
| Release control | `reports/evidence/detect_release_control.json` |
| Intra-case concurrency | `reports/evidence/detect_intra_case_concurrency.json` |
