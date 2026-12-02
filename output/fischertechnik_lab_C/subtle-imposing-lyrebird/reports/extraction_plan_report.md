# Extraction Plan Report — Fischertechnik Lab C

## 1. Extraction Scope

| Parameter | Extract? | Rationale |
|---|---|---|
| Service times per activity | **Yes** | Start/end timestamps available for all 379 activity instances. |
| Inter-arrival times | **Yes** | Bursty release pattern confirmed (12 bursts, mean size 3.08). |
| Quantities / quality | **No** | No quantity or quality columns exist in the event log. |
| Distribution fitting | **Yes** | Required for all extracted durations and inter-arrival times. |

---

## 2. Sub-Agent Deployment Table

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| `durations-processing-times-agent` | **Yes** | Extract service times for all 21 activities from lifecycle start→complete rows. |
| `inter-arrival-times-agent` | **Yes** | Extract inter-arrival times from case-level `/hbw/unload` (first activity) timestamps; model burst structure. |
| `quantities-quality-agent` | **No** | No quantity or quality columns in the cleaned dataset. |
| `distribution-fitting-agent` | **Yes** | Fit parametric distributions to service times and inter-arrival times. |

---

## 3. Service Time Extraction

### 3.1 Grouping Strategy

**Default: group by activity name** (`concept:name`).

Most activities are bound to a single resource instance (e.g., `/mm/mill` → `mm_1`, `/mm/drill` → `mm_2`), so grouping by activity alone is sufficient.

**Exception — resource-specific grouping required:**

| Activity | Resources Used | Group By |
|---|---|---|
| `/vgr/pick_up_and_transport` | `vgr_1` (204 instances), `vgr_2` (108 instances) | **activity × resource** |
| `/hbw/unload` | `hbw_2` only | activity |
| `/hbw/store_empty_bucket` | `hbw_2` only | activity |
| `/hbw/store` | `hbw_1` only | activity |
| `/hbw/get_empty_bucket` | `hbw_1` only | activity |
| All other activities | Single resource each | activity |

**Rationale for `/vgr/pick_up_and_transport` split:** The two VGR robots serve different shop floors and may have different transport distances/speeds. With 204 and 108 observations respectively, there is sufficient data to estimate separate distributions.

### 3.2 Computation

Service time = `operation_end_time` − `time:timestamp` (on the `start` lifecycle row).

Computed per activity instance (identified by `identifier:id`).

### 3.3 Cases to Exclude from Service Time Estimation

| Category | Count | Action |
|---|---|---|
| Failed activity instances | 5 (1.3%) | **Exclude** — failed instances (lifecycle:state = "failure") are not representative of normal processing. |
| Right-censored activities | 0 | N/A — no activities cut by window end. |
| Left-censored activities | 0 | N/A — all cases start within the window. |
| Early-exit cases (completed activities) | 24 cases | **Include** — individual activity instances that completed successfully within early-exit cases are valid observations. Only the *case-level* outcome is early-exit; the activity-level service times are complete. |

**Net usable observations:** 379 − 5 = **374 successful activity instances**.

### 3.4 Activity-Level Observation Counts

Approximate counts per activity (from topology report, all instances including failures):

| Activity | Instances | Resource(s) | Notes |
|---|---|---|---|
| `/vgr/pick_up_and_transport` | 312 | vgr_1, vgr_2 | Split by resource |
| `/hbw/store_empty_bucket` | ~37 | hbw_2 | Every case |
| `/hbw/unload` | ~37 | hbw_2 | Every case |
| `/ov/burn` | ~37 | ov_1, ov_2 | Every case |
| `/hbw/store` | 13 | hbw_1 | Complete cases only |
| `/hw/human_review` | ~30 | hw_1 | Late-stage activity |
| `/hbw/get_empty_bucket` | ~15 | hbw_1 | Late-stage activity |
| `/wt/pick_up_and_transport` | ~37 | wt_1, wt_2 | Every case |
| `/mm/mill` | ~15 | mm_1 | WF_101, WF_103, WF_109 |
| `/mm/drill` | ~10 | mm_2 | WF_102, WF_108 |
| `/mm/deburr` | ~20 | mm_1, mm_2 | Multiple variants |
| `/mm/transport_from_to` | ~10 | mm_1, mm_2 | WF_1106, WF_1107 |
| `/ov/temper` | ~10 | ov_1 | WF_101, WF_103, WF_109 |
| `/sm/sort` | ~20 | sm_1, sm_2 | Multiple variants |
| `/sm/transport` | ~20 | sm_1, sm_2 | Multiple variants |
| `/pm/punch_gill` | ~8 | pm_1 | WF_104, WF_1107 |
| `/pm/punch_recesses` | ~5 | pm_1 | WF_103 |
| `/pm/punch_ribbing` | ~5 | pm_1 | WF_109 |
| `/dm/drill` | ~8 | dm_2 | WF_1106 |
| `/dm/lower` | ~5 | dm_2 | WF_102 |

**Low-count warning:** Activities with ≤5 observations (`/pm/punch_recesses`, `/pm/punch_ribbing`, `/dm/lower`) may not support reliable distribution fitting. The distribution-fitting agent should flag these and consider pooling with similar activities or using a default distribution.

---

## 4. Inter-Arrival Time Extraction

### 4.1 Extraction Method

- Extract timestamps of `/hbw/unload` (first activity) for each case.
- Compute inter-arrival times as consecutive differences.
- With 37 cases, this yields **36 inter-arrival observations**.

### 4.2 Burst Structure

The release pattern is **bursty** (not a simple renewal process):
- **12 bursts** observed
- **Mean burst size:** 3.08 cases
- **Mean gap between bursts:** 418.8 s
- **Mean intra-burst spacing:** 1.97 s

**Extraction plan:**
1. Identify burst boundaries using a gap threshold (e.g., inter-arrival > 60 s indicates a new burst).
2. Extract two distributions:
   - **Inter-burst times** (gap between bursts): ~11 observations
   - **Intra-burst spacing** (time between cases within a burst): ~25 observations
3. Extract **burst size distribution** (number of cases per burst): 12 observations

### 4.3 Alternative Simple Model

If burst structure is too complex, fall back to a single inter-arrival distribution fitted to all 36 gaps, acknowledging the bimodal nature.

---

## 5. Distribution Fitting Plan

### 5.1 Candidate Distributions

| Parameter Type | Candidate Distributions |
|---|---|
| Service times | Exponential, Lognormal, Gamma, Weibull, Normal |
| Inter-burst times | Exponential, Lognormal, Gamma |
| Intra-burst spacing | Exponential, Uniform, Normal |
| Burst sizes | Poisson, Geometric, Negative Binomial |

### 5.2 Fitting Method

- Use maximum likelihood estimation (MLE).
- Select best fit via Akaike Information Criterion (AIC) or Kolmogorov-Smirnov test.
- For low-count activities (≤5 observations), report descriptive statistics only and flag for manual review.

### 5.3 Grouping for Fitting

- **20 activity-level groups** (21 activities minus the split `/vgr/pick_up_and_transport`)
- **2 VGR sub-groups**: `/vgr/pick_up_and_transport` at `vgr_1` and `vgr_2`
- **3 arrival groups**: inter-burst times, intra-burst spacing, burst sizes

---

## 6. Summary of Extraction Tasks

| # | Task | Sub-Agent | Input | Output |
|---|---|---|---|---|
| 1 | Extract service times per activity (20 groups) | durations-processing-times-agent | `eventlog_cleaned.parquet` | Service time samples per activity |
| 2 | Extract service times for `/vgr/pick_up_and_transport` split by resource (2 groups) | durations-processing-times-agent | `eventlog_cleaned.parquet` | Service time samples per VGR robot |
| 3 | Extract inter-arrival times and burst structure | inter-arrival-times-agent | `eventlog_cleaned.parquet` | Inter-arrival samples, burst metadata |
| 4 | Fit distributions to all extracted samples | distribution-fitting-agent | Service time + arrival samples | Fitted distribution parameters |

---

## 7. Risk Notes

1. **Small sample sizes:** Several activities have ≤10 observations. Distribution fits for these will have high uncertainty. Consider pooling related activities (e.g., all `/pm/*` punch activities) if individual fits are unreliable.
2. **WF_104 has no complete cases:** Activity instances from WF_104 are included in service time extraction (they completed individually), but the variant routing is low confidence.
3. **Burst detection threshold:** The gap threshold for identifying bursts (proposed: 60 s) should be validated against the actual inter-arrival histogram.
4. **Failed instances excluded:** 5 failed instances are excluded from service time estimation. If failures represent a meaningful failure mode, consider modeling them separately in a later phase.
