# Topology Report — Fischertechnik Lab B

## 1. Dataset Overview

| Attribute | Value |
|-----------|-------|
| Source | `eventlog.parquet` |
| Rows | 1,383 |
| Activity instances | 461 |
| Cases (workpieces) | 38 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 |
| Time span | 2021-06-30 15:24:34 → 17:04:17 UTC (~99 min) |
| Success rate | 98.0% (452/461) |
| Failures | 9 (418 × 7, 401 × 2) |

## 2. Observation Window & Censoring

| Parameter | Value |
|-----------|-------|
| Window start (t0) | 2021-06-30T15:24:34.013477+00:00 |
| Horizon | 5,943.7 s (~99 min) |
| Complete cases | 14 |
| Right-censored | 0 |
| Left-censored | 0 |
| Incomplete interior (early exits) | 24 |
| Initial WIP at window start | 0 |

**Finding:** No cases are truncated by the observation window edges. All 24 incomplete cases end well inside the window without reaching the terminal activity (`/hbw/store`). These are genuine early exits (scrap/abandonment after human review or other mid-process decisions), not data truncation.

## 3. Resource Topology

15 resources across 8 resource classes. Resources with suffix `_1` and `_2` represent two shop floors.

| Resource | Class | Shop Floor | Capacity |
|----------|-------|------------|----------|
| hbw_1 | hbw | 1 | 1 |
| hbw_2 | hbw | 2 | 1 |
| vgr_1 | vgr | 1 | 1 |
| vgr_2 | vgr | 2 | 1 |
| ov_1 | ov | 1 | 1 |
| ov_2 | ov | 2 | 1 |
| mm_1 | mm | 1 | 1 |
| mm_2 | mm | 2 | 1 |
| sm_1 | sm | 1 | 1 |
| sm_2 | sm | 2 | 1 |
| wt_1 | wt | 1 | 1 |
| wt_2 | wt | 2 | 1 |
| dm_1 | dm | 1 | 1 |
| dm_2 | dm | 2 | 1 |
| pm_1 | pm | 1 | 1 |
| hw_1 | hw | 1 | 1 |

**Notes:**
- `hbw` (handling base workstation) has 2 instances (shop floors 1 & 2).
- `hw` (human workstation) has only 1 instance (shared across both shop floors).
- `pm` (punch machine) has only 1 instance.
- All other classes have 2 instances (one per shop floor).

## 4. Activity Catalog

20 distinct activities across the system:

| Activity | Resource Class | Description |
|----------|---------------|-------------|
| `/hbw/unload` | hbw | Unload workpiece from handling base |
| `/hbw/store_empty_bucket` | hbw | Store empty bucket |
| `/hbw/get_empty_bucket` | hbw | Retrieve empty bucket |
| `/hbw/store` | hbw | Store finished workpiece |
| `/vgr/pick_up_and_transport` | vgr | Robot arm pick and transport |
| `/ov/burn` | ov | Laser engraving (burn) |
| `/ov/temper` | ov | Tempering process |
| `/mm/mill` | mm | Milling |
| `/mm/deburr` | mm | Deburring |
| `/mm/drill` | mm | Drilling |
| `/mm/transport_from_to` | mm | Transport between stations |
| `/sm/sort` | sm | Sorting |
| `/sm/transport` | sm | Transport |
| `/wt/pick_up_and_transport` | wt | Workpiece transport |
| `/dm/lower` | dm | Lower mechanism |
| `/dm/cylindrical_drill` | dm | Cylindrical drilling |
| `/pm/punch_gill` | pm | Punch gill pattern |
| `/pm/punch_recesses` | pm | Punch recesses |
| `/pm/punch_ribbing` | pm | Punch ribbing pattern |
| `/hw/human_review` | hw | Human quality review |

## 5. Variant Routing

### 5.1 Variant Mix (All Cases)

| Variant | Cases | Share | Completed | Early Exit Prob. |
|---------|-------|-------|-----------|------------------|
| WF_101 | 6 | 15.8% | 2 | 66.7% |
| WF_102 | 5 | 13.2% | 2 | 60.0% |
| WF_103 | 5 | 13.2% | 0 | 100% |
| WF_104 | 5 | 13.2% | 2 | 60.0% |
| WF_105 | 4 | 10.5% | 2 | 50.0% |
| WF_108 | 3 | 7.9% | 2 | 33.3% |
| WF_109 | 4 | 10.5% | 0 | 100% |
| WF_1106 | 4 | 10.5% | 2 | 50.0% |
| WF_1107 | 2 | 5.3% | 2 | 0% |

### 5.2 Main Sequences (Complete Cases)

**WF_101** (16 steps, 100% main sequence share):
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/sort
→ /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport
→ /vgr/pick_up_and_transport → /hbw/store
```
Early exits: after `/hw/human_review` (75%), after `/vgr/pick_up_and_transport` (25%).

**WF_102** (13 steps, 50% main sequence share):
```
/hbw/unload → /vgr/pick_up_and_transport → /ov/burn → /wt/pick_up_and_transport → /mm/drill
→ /sm/transport → /dm/lower → /vgr/pick_up_and_transport → /hw/human_review
→ /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store
```
Alternative sequence (50%): includes `/hbw/store_empty_bucket` after first transport.
Early exits: at `/hbw/unload` failure (33%), after `/vgr/pick_up_and_transport` failure (33%), after `/hw/human_review` (33%).

**WF_103** (13 steps, no complete cases — longest observed partial):
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/transport
→ /pm/punch_recesses → /vgr/pick_up_and_transport → /hw/human_review
```
All 5 cases exit early: 80% after `/hw/human_review`, 20% after `/ov/burn`.

**WF_104** (19 steps, 50% main sequence share):
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn → /wt/pick_up_and_transport
→ /mm/mill → /sm/sort → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /wt/pick_up_and_transport
→ /mm/deburr → /sm/transport → /pm/punch_gill → /vgr/pick_up_and_transport → /hw/human_review
→ /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store
```
Early exits: at `/hbw/unload` failure (33%), after `/ov/burn` (33%), after `/hw/human_review` (33%).

**WF_105** (14 steps, 50% main sequence share):
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /wt/pick_up_and_transport → /mm/deburr → /sm/sort → /vgr/pick_up_and_transport
→ /hw/human_review → /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store
```
Early exits: 100% after `/sm/sort` (2 of 4 cases).

**WF_108** (15 steps, 100% main sequence share):
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn → /wt/pick_up_and_transport
→ /mm/drill → /mm/deburr → /sm/sort → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport
→ /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store
```
Early exits: 100% after `/hw/human_review` (1 of 3 cases).

**WF_109** (13 steps, no complete cases — longest observed partial):
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/transport
→ /pm/punch_ribbing → /vgr/pick_up_and_transport → /hw/human_review
```
All 4 cases exit early after `/hw/human_review`.

**WF_1106** (14 steps, 50% main sequence share):
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn → /wt/pick_up_and_transport
→ /mm/mill → /sm/transport → /dm/cylindrical_drill → /vgr/pick_up_and_transport → /hw/human_review
→ /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store
```
Alternative (50%): uses `/mm/transport_from_to` instead of `/mm/mill`.
Early exits: 50% after `/dm/cylindrical_drill`, 50% after `/hw/human_review`.

**WF_1107** (15 steps, 50% main sequence share):
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /wt/pick_up_and_transport → /mm/transport_from_to → /sm/transport → /pm/punch_ribbing
→ /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport
→ /vgr/pick_up_and_transport → /hbw/store
```
Alternative (50%): uses `/mm/mill` + `/pm/punch_recesses` instead of `/mm/transport_from_to` + `/pm/punch_ribbing`.
No early exits (both cases complete).

### 5.3 Common Routing Patterns

All variants share a common backbone:
1. **Start**: `/hbw/unload` → `/vgr/pick_up_and_transport` → (optional `/hbw/store_empty_bucket`)
2. **Processing**: `/ov/burn` → transport → machining (mm/sm/dm/pm) → more transport
3. **Quality**: `/hw/human_review`
4. **End**: `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`

Variants differ in:
- Machining operations (mill, deburr, drill, sort, punch variants)
- Presence of `/ov/temper` (WF_101, WF_103, WF_109)
- Presence of `/hbw/store_empty_bucket` (conditional in some variants)
- Punch operations (`/pm/punch_gill`, `/pm/punch_recesses`, `/pm/punch_ribbing`)

### 5.4 Shop Floor Assignment

- **Shop floor 2** (resources `_2`): Initial processing — `/hbw/unload`, `/vgr/pick_up_and_transport`, `/ov/burn`, `/wt/pick_up_and_transport`, machining on `mm_2`, `sm_2`, `dm_2`
- **Shop floor 1** (resources `_1`): Later processing — `/mm/mill`, `/mm/deburr`, `/sm/sort`, `/pm/*`, `/hw/human_review`, `/hbw/get_empty_bucket`, `/hbw/store`
- **Shared**: `hw_1` (human review) is the only shared resource across both shop floors

## 6. Queue Disciplines

### 6.1 hbw (Handling Base Workstation) — **PRIORITY QUEUE**

| Metric | Value |
|--------|-------|
| Decision points | 66 |
| FIFO agreement | 50% |
| Best rule | case_age (98.5%) |
| Equivalent rule | activity_priority (97%) |
| FIFO rejected | **Yes** |

**Learned priority order:**
1. `/hbw/store` (highest priority)
2. `/hbw/get_empty_bucket`
3. `/hbw/store_empty_bucket`
4. `/hbw/unload` (lowest priority)

**Evidence:** 28% of waiting time at hbw is caused by later-enabled steps overtaking earlier ones. The dominant overtaking pattern is `/hbw/store_empty_bucket` chosen over waiting `/hbw/unload` (110 occurrences).

### 6.2 vgr (Robot Arm) — **FIFO**

| Metric | Value |
|--------|-------|
| Decision points | 21 |
| FIFO agreement | 100% |
| FIFO rejected | No |

### 6.3 Other Resource Classes

All other resource classes (ov, mm, sm, wt, dm, pm, hw) show 100% extraneous waiting (resource idle while case waits), indicating no queue contention. FIFO is assumed for all.

## 7. Waiting Time Decomposition

| Resource Class | Steps | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---------------|-------|---------------|------------|----------------|------------|
| hbw | 104 | 144.8 | 27.5% | 28.3% | 44.2% |
| vgr | 127 | 23.0 | 49.5% | 0% | 50.5% |
| wt | 41 | 4.7 | 0% | 0% | 100% |
| ov | 47 | 5.0 | 0% | 0% | 100% |
| mm | 54 | 4.9 | 0% | 0% | 100% |
| sm | 37 | 2.3 | 0% | 0% | 100% |
| hw | 30 | 2.9 | 0% | 0% | 100% |
| dm | 8 | 2.3 | 0% | 0% | 100% |
| pm | 13 | 1.9 | 0% | 0% | 100% |

**Overall:** Mean wait 41.0s, P90 66.6s. 29.5% contention, 22.6% prioritization, 47.9% extraneous.

**Key finding:** hbw is the main bottleneck with mean wait 144.8s (P90: 525.3s). The `/hbw/unload` activity alone has mean wait 385.6s (P90: 700s), heavily impacted by priority overtaking.

## 8. Release Control

| Metric | Value |
|--------|-------|
| Verdict | **Open (bursty releases)** |
| Total releases | 38 |
| Max WIP | 9 |
| Time-averaged WIP | 5.91 |
| WIP at release (mean ± std) | 5.0 ± 2.3 |

**Burst pattern:**
- 14 bursts detected
- Mean burst size: 2.7 (range: 1–9)
- Mean inter-arrival within burst: 2.4s
- Mean gap between bursts: 394.7s
- Gap-to-burst ratio: 161.5

**Completion-triggered release:** Only 2.6% of releases occur within 5s of a completion (below chance level 3.1%). Within 30s: 23.7% (lift 1.39 over chance). Not strongly completion-triggered.

## 9. Intra-Case Concurrency

| Metric | Value |
|--------|-------|
| Cases with overlapping steps | 68.4% (26/38) |
| Steps with overlap | 8.0% |
| Overlapping steps per completed case | 1.57 |

**Top overlapping pairs:**

| Previous Activity | Next Activity | Count | Mean Overlap (s) |
|-------------------|---------------|-------|------------------|
| `/hbw/store_empty_bucket` | `/ov/burn` | 12 | 34.5 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 11 | 25.3 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 6 | 31.4 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 20.7 |
| `/hbw/store_empty_bucket` | `/wt/pick_up_and_transport` | 3 | 21.7 |

**Interpretation:** The next step is often requested before the previous one fully completes. This is physically plausible: while the hbw is still storing an empty bucket, the next resource (ov, vgr, wt) is already being called. Model these as concurrent processes, not strictly sequential chains.

## 10. Control Logic Summary

| Policy | Decision | Evidence |
|--------|----------|----------|
| Queue discipline (hbw) | Priority queue | FIFO rejected (50% agreement), priority order: store > get_empty_bucket > store_empty_bucket > unload |
| Queue discipline (vgr) | FIFO | 100% FIFO agreement over 21 decisions |
| Queue discipline (others) | FIFO | No contention detected |
| Release rule | Open (bursty) | 14 bursts, mean size 2.7, no strong completion-triggering |
| Intra-case concurrency | 5 concurrent pairs | 68.4% cases have overlapping steps |
| Early exits | Modelled per variant | 24/38 cases exit mid-process (genuine, not truncation) |
| Retries | Failed operations retry as new instances | 9 failures (418/401), each retried |

## 11. Modelling Assumptions

1. All 24 incomplete cases are genuine early exits, not window truncation.
2. WF_103 and WF_109 have no complete cases; their main sequences are the longest observed partial sequences.
3. Failed operations are modelled as retries (new activity instance of the same case).
4. Resources with suffix `_1` and `_2` represent two shop floors; each has capacity 1.
5. `hw_1` and `pm_1` are shared resources across both shop floors.
6. The observation window has no initial WIP.
7. Early exit probabilities are estimated from all cases (no right-censoring detected).
