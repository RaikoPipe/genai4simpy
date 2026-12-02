# Topology Report — Fischertechnik Lab C

## 1. Observation Window

| Parameter | Value |
|---|---|
| Start (t0) | 2021-07-01T18:48:23.227456+00:00 |
| Horizon | 5,461.5 s (~91 min) |
| First activity | `/hbw/unload` |
| Terminal activity | `/hbw/store` |

## 2. Censoring Summary

| Metric | Value |
|---|---|
| Total cases | 37 |
| Complete cases | 13 |
| Right-censored | 0 |
| Left-censored | 0 |
| Incomplete interior | 24 |
| Initial WIP at window start | 0 |

**Key finding:** 24 of 37 cases end inside the window without reaching `/hbw/store`. These are classified as early exits (real scrap/abandonment or rework loops), not window truncation. Routing estimation uses the 13 complete cases only.

## 3. Resources

| Resource | Class | Capacity | Zone |
|---|---|---|---|
| `hbw_1` | hbw | 1 | Output zone (shop-floor-1) |
| `hbw_2` | hbw | 1 | Input zone (shop-floor-2) |
| `vgr_1` | vgr | 1 | Output-side transport |
| `vgr_2` | vgr | 1 | Input-side transport |
| `ov_1` | ov | 1 | Track 1 (shop-floor-1) |
| `ov_2` | ov | 1 | Track 2 (shop-floor-2) |
| `mm_1` | mm | 1 | Track 1 (shop-floor-1) |
| `mm_2` | mm | 1 | Track 2 (shop-floor-2) |
| `wt_1` | wt | 1 | Track 1 (shop-floor-1) |
| `wt_2` | wt | 1 | Track 2 (shop-floor-2) |
| `sm_1` | sm | 1 | Track 1 (shop-floor-1) |
| `sm_2` | sm | 1 | Track 2 (shop-floor-2) |
| `pm_1` | pm | 1 | Shop-floor-1 only (single) |
| `hw_1` | hw | 1 | Shop-floor-1 only (single) |
| `dm_2` | dm | 1 | Shop-floor-2 only (single) |

**Architecture:** Two parallel production tracks (Track 1: ov_1/mm_1/wt_1/sm_1; Track 2: ov_2/mm_2/wt_2/sm_2) linked at the workpiece exchange point. `pm` and `hw` are shop-floor-1 only; `dm` is shop-floor-2 only.

## 4. Variant Routing

### 4.1 Variant Mix (all cases)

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

### 4.2 Main Sequences (from complete cases)

**WF_101** (16 steps, Track 1):
`/hbw/unload → /vgr → /hbw/store_empty_bucket → /vgr → /ov/burn → /ov/temper → /wt → /mm/mill → /mm/deburr → /sm/sort → /vgr → /hw/human_review → /hbw/get_empty_bucket → /vgr → /vgr → /hbw/store`

**WF_102** (14 steps, Track 2):
`/hbw/unload → /vgr → /hbw/store_empty_bucket → /ov/burn → /wt → /mm/drill → /sm/transport → /dm/lower → /vgr → /hw/human_review → /hbw/get_empty_bucket → /vgr → /vgr → /hbw/store`

**WF_103** (17 steps, Track 1):
`/hbw/unload → /vgr → /hbw/store_empty_bucket → /vgr → /ov/burn → /ov/temper → /wt → /mm/mill → /mm/deburr → /sm/transport → [/pm/punch_recesses] → /vgr → /hw/human_review → /hbw/get_empty_bucket → /vgr → /vgr → /hbw/store`
*Note: `/pm/punch_recesses` is optional (present in 50% of complete cases).*

**WF_104** (23 steps, rework loop, no complete cases):
`/hbw/unload → /vgr → /hbw/store_empty_bucket → /ov/burn → /wt → /sm/sort → /vgr → /vgr → /wt → /mm/deburr → /sm/transport → /pm/punch_gill → /vgr → /hw/human_review → /vgr → /hbw/store_empty_bucket → /ov/burn → /wt → /mm/mill → /sm/sort → /vgr → /vgr → /vgr`
*Note: Contains a quality rework loop (failed human review → reprocessed). No complete cases in observation window.*

**WF_105** (14 steps, Track 1):
`/hbw/unload → /vgr → /hbw/store_empty_bucket → /vgr → /ov/burn → /wt → /mm/deburr → /sm/sort → /vgr → /hw/human_review → /vgr → /hbw/get_empty_bucket → /vgr → /hbw/store`

**WF_108** (15 steps, Track 2):
`/hbw/unload → /vgr → /hbw/store_empty_bucket → /ov/burn → /wt → /mm/drill → /mm/deburr → /sm/sort → /vgr → /vgr → /hw/human_review → /vgr → /hbw/get_empty_bucket → /vgr → /hbw/store`

**WF_109** (17 steps, Track 1):
`/hbw/unload → /vgr → /hbw/store_empty_bucket → /vgr → /ov/burn → /ov/temper → /wt → /mm/mill → /mm/deburr → /sm/transport → /pm/punch_ribbing → /vgr → /hw/human_review → /hbw/get_empty_bucket → /vgr → /vgr → /hbw/store`

**WF_1106** (14 steps, Track 2):
`/hbw/unload → /vgr → /hbw/store_empty_bucket → /ov/burn → /wt → /mm/transport_from_to → /sm/transport → /dm/drill → /vgr → /hw/human_review → /vgr → /hbw/get_empty_bucket → /vgr → /hbw/store`

**WF_1107** (14 steps, Track 1):
`/hbw/unload → /vgr → /hbw/store_empty_bucket → /vgr → /ov/burn → /mm/transport_from_to → /sm/transport → /pm/punch_gill → /vgr → /hw/human_review → /hbw/get_empty_bucket → /vgr → /vgr → /hbw/store`

### 4.3 Early Exit Points

| Variant | Early Exit Probability | Exit Points |
|---|---|---|
| WF_101 | 50% | `/hbw/unload` (failure) |
| WF_102 | 60% | `/vgr` (success), `/mm/drill` (success) |
| WF_103 | 60% | `/hw/human_review` (success), `/vgr` (failure/success) |
| WF_104 | 100% | `/vgr` (failure/success), `/sm/sort` (success) — rework loop |
| WF_105 | 50% | `/sm/sort` (success) |
| WF_108 | 66.7% | `/vgr` (success), `/sm/sort` (success) |
| WF_109 | 33.3% | `/mm/deburr` (success) |
| WF_1106 | 83.3% | `/dm/drill` (success), `/dm/cylindrical_drill` (success) |
| WF_1107 | 75% | `/pm/punch_gill` (success), `/vgr` (failure), `/hbw/unload` (success) |

## 5. Control Logic

### 5.1 Queue Discipline

| Resource Class | Best Rule | Agreement | FIFO Rejected? |
|---|---|---|---|
| **hbw** | case_age / activity_priority | 98.9% | **Yes** (FIFO: 37.9%) |
| vgr | FIFO | 68.0% | No |
| mm | FIFO | 100% | No |

**HBW Priority Order:** `/hbw/store_empty_bucket` > `/hbw/store` > `/hbw/get_empty_bucket` > `/hbw/unload`

HBW uses a non-FIFO queue discipline. The best-fitting rule is `case_age` (oldest case first), equivalent to activity priority. Store/store_empty_bucket activities are prioritized over new unloads.

### 5.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| hbw | 177.9 | 24.2% | 26.9% | 48.9% |
| vgr | 19.4 | 58.2% | 0.0% | 41.8% |
| mm | 4.8 | 0.0% | 0.0% | 100% |
| ov | 5.0 | 0.0% | 0.0% | 100% |
| wt | 6.5 | 0.0% | 0.0% | 100% |
| sm | 2.5 | 0.0% | 0.0% | 100% |
| dm | 3.0 | 0.0% | 0.0% | 100% |
| pm | 3.2 | 0.0% | 0.0% | 100% |
| hw | 3.1 | 0.0% | 0.0% | 100% |

**Key findings:**
- HBW is the main bottleneck: mean wait 177.9s, with 27% of waiting caused by prioritization (later-enabled steps overtaking).
- VGR has 58% contention (resource busy) — the main queueing resource after HBW.
- All other resources show 100% extraneous waiting (idle while case waits) — delays are hand-off/transport, not resource contention.

### 5.3 Release Control

| Metric | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Max WIP | 9 |
| Time-averaged WIP | 6.09 |
| Mean burst size | 3.08 |
| Mean gap between bursts | 418.8 s |
| Mean IAT within burst | 1.97 s |
| Number of bursts | 12 |

Arrivals come in bursts of ~3 cases spaced ~2s apart, with long gaps (~419s) between bursts. Not completion-triggered or WIP-capped.

### 5.4 Intra-Case Concurrency

| Overlapping Pair | Count | Mean Overlap (s) |
|---|---|---|
| `/hbw/store_empty_bucket` → `/ov/burn` | 17 | 36.9 |
| `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` | 13 | 30.0 |
| `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` | 5 | 20.0 |
| `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` | 4 | 23.8 |

81.1% of cases exhibit at least one overlapping step pair. Mean 1.46 overlapping steps per completed case. These represent pipelining: the next step is requested before the previous one releases its resource.

## 6. Modelling Assumptions

1. **WF_104 rework loop:** Cases that fail human review are reprocessed through a second production cycle. This is a quality rework loop, not early exit.
2. **Two parallel tracks:** Track 1 (ov_1/mm_1/wt_1/sm_1) and Track 2 (ov_2/mm_2/wt_2/sm_2) are separate capacity pools.
3. **Single-instance resources:** `pm` and `hw` are shop-floor-1 only; `dm` is shop-floor-2 only.
4. **HBW zones:** `hbw_2` serves input/store-empty-bucket; `hbw_1` serves output/get-empty-bucket/store.
5. **VGR zones:** `vgr_2` handles input-side transport; `vgr_1` handles output-side transport.
6. **Early exits:** Cases ending at non-terminal activities with success/failure states inside the window are real process exits (scrap/abandonment), not truncation.
7. **Bursty arrivals:** Model as burst process (mean burst size 3.1, gap IAT 418.8s, burst IAT 1.97s).
8. **WF_103 optional step:** `/pm/punch_recesses` is conditional (50% presence in complete cases).
9. **Intra-case concurrency:** 4 overlapping pairs modelled as concurrent steps (pipelining).

## 7. Evidence Sources

| Finding | Tool | Evidence File |
|---|---|---|
| Censoring | `detect_censoring` | `evidence/detect_censoring.json` |
| Variant routings | `discover_variant_routings` | `evidence/discover_variant_routings.json` |
| Queue discipline | `test_dispatching_rules` | `evidence/test_dispatching_rules.json` |
| Waiting causes | `decompose_waiting_times` | `evidence/decompose_waiting_times.json` |
| Release control | `detect_release_control` | `evidence/detect_release_control.json` |
| Concurrency | `detect_intra_case_concurrency` | `evidence/detect_intra_case_concurrency.json` |
