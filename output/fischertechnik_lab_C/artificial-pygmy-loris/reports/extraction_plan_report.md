# Extraction Plan Report — Fischertechnik Lab C

## 1. Scope and Data Availability

| Parameter | Status | Source |
|---|---|---|
| Service times | **EXTRACT** | `time:timestamp` (start) → `operation_end_time` (start rows) |
| Inter-arrival times | **EXTRACT** | `time:timestamp` of `/hbw/unload` (first activity) per case |
| Quantities | **SKIP** | No quantity columns in dataset |
| Quality yields | **SKIP** | Already captured in topology (early exit probs, failure rates) |
| Distribution fitting | **EXTRACT** | Required for all service times and inter-arrival times |

**Dataset:** 379 activity instances across 37 cases, 21 distinct activities, 9 product variants.
**Observation window:** 5,461.5 s (~91 min), no edge censoring.

---

## 2. Extraction Tasks

### 2.1 Service Times (Durations)

**Grouping strategy:** Per activity name (not activity × resource).

**Rationale:** Activities map to specific resources by design (e.g., `/ov/burn` → ov_1 or ov_2 depending on variant, `/pm/punch_recesses` → pm_1 only). Resource-specific grouping is unnecessary except where the same activity name is used on different resources with potentially different durations.

**Exception — `/vgr/pick_up_and_transport`:** This activity runs on both `vgr_1` and `vgr_2`. The topology shows different transport roles (Track 1 vs Track 2, different distances). **Group by activity × resource** for this activity only.

**Exception — `/hbw/store_empty_bucket`:** Runs on both `hbw_1` and `hbw_2`. **Group by activity × resource** for this activity.

**All other activities:** Group by activity name only.

**Activities requiring extraction (21 total):**

| Activity | Resource(s) | Grouping | Sample Size (est.) |
|---|---|---|---|
| `/hbw/unload` | hbw_2 | activity | ~37 |
| `/vgr/pick_up_and_transport` | vgr_1, vgr_2 | activity × resource | ~104 |
| `/hbw/store_empty_bucket` | hbw_1, hbw_2 | activity × resource | ~37 |
| `/ov/burn` | ov_1, ov_2 | activity | ~40 |
| `/ov/temper` | ov_1 | activity | ~15 |
| `/wt/pick_up_and_transport` | wt_1, wt_2 | activity | ~29 |
| `/mm/mill` | mm_1 | activity | ~12 |
| `/mm/deburr` | mm_1, mm_2 | activity | ~15 |
| `/mm/drill` | mm_2 | activity | ~8 |
| `/mm/transport_from_to` | mm_1, mm_2 | activity | ~8 |
| `/sm/sort` | sm_1, sm_2 | activity | ~12 |
| `/sm/transport` | sm_1, sm_2 | activity | ~15 |
| `/pm/punch_recesses` | pm_1 | activity | ~3 |
| `/pm/punch_gill` | pm_1 | activity | ~3 |
| `/pm/punch_ribbing` | pm_1 | activity | ~2 |
| `/dm/lower` | dm_2 | activity | ~3 |
| `/dm/drill` | dm_2 | activity | ~3 |
| `/dm/cylindrical_drill` | dm_2 | activity | ~2 |
| `/hw/human_review` | hw_1 | activity | ~13 |
| `/hbw/get_empty_bucket` | hbw_1 | activity | ~13 |
| `/hbw/store` | hbw_1 | activity | ~13 |

**Duration computation:** `operation_end_time` − `time:timestamp` from **start rows only** (lifecycle:transition = 'start').

### 2.2 Inter-Arrival Times

**Extraction method:** Extract timestamps of `/hbw/unload` (first activity) for each case. Compute inter-arrival times between consecutive case arrivals.

**Burst structure:** The arrival process has a burst/gap structure:
- **Gap IAT** (between bursts): ~419 s mean
- **Burst IAT** (within burst): ~2.0 s mean
- **Mean burst size:** ~3.1 cases

**Extraction approach:**
1. Extract all case arrival timestamps (sorted).
2. Compute raw inter-arrival times.
3. Identify bursts using a threshold (e.g., IAT < 30 s = within burst).
4. Separate gap IATs and burst IATs for separate distribution fitting.

### 2.3 Distribution Fitting

**Required for:**
- All service time groups (per the grouping strategy above)
- Gap inter-arrival times
- Burst inter-arrival times
- Burst sizes (discrete distribution)

**Special considerations:**
- **`/ov/burn`:** Use actual observed mean (~31 s), not planned (222 s). This is a digital twin of actual behavior.
- **`/hbw/unload` 0.03 s outlier:** Exclude as data error.
- Small sample sizes for some activities (e.g., `/pm/punch_ribbing` ~2 samples): Use non-parametric or empirical distributions where parametric fitting is unreliable.

---

## 3. Cases and Observations to Exclude

| Exclusion | Count | Reason |
|---|---|---|
| Failed activity instances | 5 | 3× `/vgr/pick_up_and_transport` (HTTP 418), 2× `/hbw/unload` (HTTP 401) — exclude from duration estimation |
| `/hbw/unload` 0.03 s outlier | 1 | Data error per authoritative context |
| Early exit cases (24) | — | **Do NOT exclude** from duration estimation. Include all completed activities from these cases. Early exits are real scrap, not censoring. |
| `operation_end_time` discrepancies on complete rows | 57 | Use start-row `operation_end_time` only; complete-row values are ignored |

---

## 4. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| `durations-processing-times-agent` | **YES** | Extract service times for 21 activities. Group by activity name, except `/vgr/pick_up_and_transport` and `/hbw/store_empty_bucket` which group by activity × resource. |
| `inter-arrival-times-agent` | **YES** | Extract bursty arrival process: gap IATs, burst IATs, and burst sizes from `/hbw/unload` timestamps. |
| `quantities-quality-agent` | **NO** | No quantity columns in dataset. Quality metrics (early exit probabilities, failure rates) already captured in topology report and spec. |
| `distribution-fitting-agent` | **YES** | Fit distributions to all service time groups and inter-arrival time groups. Handle small samples with empirical distributions. |

**Execution order for Phase 4:**
1. `durations-processing-times-agent` — extract all service times
2. `inter-arrival-times-agent` — extract arrival process parameters
3. `distribution-fitting-agent` — fit distributions to extracted data

---

## 5. Domain-Specific Notes

### 5.1 `/ov/burn` Duration
The planned operation time for `/ov/burn` is 222 s, but the actual observed mean is ~31 s. This large discrepancy suggests the oven cycle completes much faster than planned (possibly due to workpiece-specific parameters). **Use observed mean (~31 s)** for the digital twin.

### 5.2 WF_104 Rework Loop
WF_104 has no complete cases. Activities from WF_104 partial traces should be included in duration estimation for the activities they contain (e.g., `/ov/burn`, `/mm/deburr`, `/pm/punch_gill`), grouped with the same activities from other variants. The rework loop structure is already captured in the topology.

### 5.3 Intra-Case Concurrency
The following concurrent pairs are already identified and do not require extraction:
- `/hbw/store_empty_bucket` || `/ov/burn` (35.5 s mean overlap)
- `/hbw/store_empty_bucket` || `/vgr/pick_up_and_transport` (28.8 s mean overlap)

These will be modelled as concurrent processes in SimPy using the extracted service times for each activity.

### 5.4 hbw Priority Queue
The hbw resource uses activity-based priority (not FIFO):
1. `/hbw/store_empty_bucket` (highest)
2. `/hbw/store`
3. `/hbw/get_empty_bucket`
4. `/hbw/unload` (lowest)

This is already captured in the spec and does not require extraction.

---

## 6. Summary

| Extraction | Groups | Est. Samples | Notes |
|---|---|---|---|
| Service times | 23 groups (21 activities, 2 split by resource) | 374 (after excluding 5 failures + 1 outlier) | `/ov/burn` use observed ~31s |
| Gap IATs | 1 group | ~12 (between bursts) | Bursty arrival process |
| Burst IATs | 1 group | ~37 (within bursts) | Mean ~2.0 s |
| Burst sizes | 1 group | ~12 bursts | Mean ~3.1 |

**Total extraction groups: 26** (23 service time + 3 arrival process)
