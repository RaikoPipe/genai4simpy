# Extraction Plan Report — Fischertechnik Lab A

## 1. Scope and Data Availability

| Parameter | Value |
|-----------|-------|
| Activity instances | 192 |
| Cases (workpieces) | 18 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Outcomes | 184 success, 8 failure |
| Time span | ~53 minutes |
| Cases excluded from estimation | 4 (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) |

**Excluded cases**: Right-censored at window end (WF_104_21, WF_108_18, WF_109_16) and incomplete interior (WF_1107_17). These cases lack canonical endings and would bias duration estimates.

## 2. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason |
|-----------|---------|--------|
| `durations-processing-times-agent` | **Yes** | Start/end timestamps available for all 192 instances. Extract per-activity processing times from `operation_end_time` − `time:timestamp` at lifecycle transition `start`. |
| `inter-arrival-times-agent` | **Yes** | Bursty arrival pattern confirmed (7 bursts, mean size 2.57). Extract gap IATs (between bursts) and burst IATs (within bursts) from case-level scheduled timestamps. |
| `quantities-quality-agent` | **Yes** | Parameter columns with non-null values: `quantity` (33), `workpiece_size` (57), `workpiece_thickness` (39), `temper_intensity` (15), `sorting_machine_ejection_position` (18). Extract distributions per activity context. |
| `distribution-fitting-agent` | **Yes** | All extracted durations, IATs, and quantities require distribution fitting. Small sample sizes demand careful model selection. |

## 3. Grouping Strategy

### 3.1 Processing Times — Per Activity (Primary)

Extract processing times grouped by **activity name** for all activities. Duration computed as `operation_end_time` − `time:timestamp` where `lifecycle:transition` = `start`.

**Activities requiring per-activity extraction** (20 distinct):
- `/hbw/unload`, `/hbw/store_empty_bucket`, `/hbw/get_empty_bucket`, `/hbw/store`
- `/vgr/pick_up_and_transport`
- `/ov/burn`, `/ov/temper`
- `/mm/mill`, `/mm/drill`, `/mm/deburr`, `/mm/transport_from_to`
- `/wt/pick_up_and_transport`
- `/sm/sort`, `/sm/transport`
- `/pm/punch_recesses`, `/pm/punch_ribbing`, `/pm/punch_gill`
- `/dm/lower`, `/dm/cylindrical_drill`
- `/hw/human_review`

### 3.2 Processing Times — Pooling Across Machine Pairs

For activities performed on both line 1 and line 2 machines, **pool observations across machine pairs** when they perform the same activity. This increases sample size for sparse data.

| Activity | Machines | Pool? |
|----------|----------|-------|
| `/ov/burn` | ov_1, ov_2 | **Yes** — identical laser burner hardware |
| `/mm/mill` | mm_1, mm_2 | **Yes** — same milling operation |
| `/mm/drill` | mm_1, mm_2 | **Yes** — same drilling operation |
| `/mm/deburr` | mm_1, mm_2 | **Yes** — same deburring operation |
| `/wt/pick_up_and_transport` | wt_1, wt_2 | **Yes** — identical water tank hardware |
| `/sm/sort` | sm_1, sm_2 | **Yes** — same sorting operation |
| `/sm/transport` | sm_1, sm_2 | **Yes** — same transport operation |

**Never pool across different activities** (e.g., `/mm/mill` and `/mm/drill` are distinct).

### 3.3 Transport Times — Per VGR Resource

Extract transport times separately for **vgr_1** and **vgr_2** because they serve different roles:
- **vgr_2**: First transport from hbw_2 (shorter routes)
- **vgr_1**: All subsequent transports (longer, varied routes)

Use a **single transport-time distribution per VGR resource** (pool all `/vgr/pick_up_and_transport` instances for each VGR). Flag this pooling assumption for revisit at the modeling stage, as route-specific differences may matter.

### 3.4 Failure Handling

- **8 failure events** (HTTP 418 precondition, 401 auth) observed.
- Model as a **unified retry mechanism**: both 418 and 401 trigger a re-attempt of the same activity.
- Extract **per-activity failure rates** from the ratio of failed attempts to total attempts.
- One `event_id` = one attempt; the complete row is terminal. Retries appear as new `event_id` values repeating the same process.
- **Do not** treat failures as early exits or scrap.

## 4. Arrival Process Extraction

### 4.1 Burst Model

Model inter-arrivals as **bursts of near-simultaneous releases** separated by longer gaps:

| Parameter | Value | Source |
|-----------|-------|--------|
| Number of bursts | 7 | Observed |
| Mean burst size | 2.57 | Observed |
| Gap IAT (between bursts) | mean 377.5 s | Observed |
| Burst IAT (within bursts) | mean 1.59 s | Observed |

**First 8 cases** form one burst at the start of the observation window. This is part of the observed burst size distribution, not an extra arrival stream.

### 4.2 Extraction Tasks

1. Extract **case-level scheduled timestamps** (first `scheduled` transition per case).
2. Compute **inter-case gaps** and identify burst boundaries (gap > threshold, e.g., 60 s).
3. Extract **burst sizes** (cases per burst) and **gap IATs** (time between burst starts).
4. Extract **within-burst IATs** (time between consecutive cases within a burst).

## 5. Quantities and Quality Parameters

### 5.1 Parameter Extraction by Activity Context

| Parameter | Non-null | Activities | Extraction Strategy |
|-----------|----------|------------|---------------------|
| `burn_workpiece_size` | 57 | `/ov/burn` | **Categorical & deterministic per variant** at burn steps. Extract as variant-specific lookup. |
| `workpiece_size` | 57 | Drill steps (`/mm/drill`, `/dm/cylindrical_drill`) | **Numeric** at drill steps. Extract distribution per activity. |
| `workpiece_thickness` | 39 | `/ov/burn` | Numeric process parameter. Extract distribution. |
| `quantity` | 33 | Various | Batch quantity. Extract distribution where present. |
| `temper_intensity` | 15 | `/ov/temper` | Categorical intensity level. Extract distribution. |
| `sorting_machine_ejection_position` | 18 | `/sm/sort` | Uniform over {1, 2, 3}. Confirm from data. |

**Key distinction**: `burn_workpiece_size` is context-dependent — categorical and deterministic per variant at `/ov/burn`, but numeric at drill steps. Handle separately.

### 5.2 Quality

No explicit quality columns beyond `lifecycle:state` (success/failure) and `response_status_code`. Quality is captured through the failure/retry mechanism.

## 6. Distribution Fitting Plan

### 6.1 Processing Times

For each activity (or pooled activity group), fit candidate distributions to the extracted durations:
- **Candidates**: Exponential, Lognormal, Gamma, Weibull, Normal
- **Selection**: AIC/BIC + goodness-of-fit (KS test)
- **Small samples**: For activities with < 5 observations, use pooled estimates or default to exponential with mean matching the sample mean. Flag for sensitivity analysis.

### 6.2 Arrival Process

- **Gap IATs**: Fit to inter-burst gaps (n = 6 gaps between 7 bursts). Likely exponential or lognormal.
- **Burst sizes**: Fit discrete distribution (Poisson, geometric) to observed burst sizes.
- **Within-burst IATs**: Fit to near-zero gaps (mean 1.59 s). Likely exponential or deterministic.

### 6.3 Parameters

- `sorting_machine_ejection_position`: Confirm uniform {1, 2, 3} from data.
- `temper_intensity`: Categorical — extract frequencies.
- Other numeric parameters: Fit continuous distributions where sample size permits.

## 7. Censoring and Exclusion Rules

| Rule | Cases Affected | Action |
|------|---------------|--------|
| Right-censored at window end | WF_104_21, WF_108_18, WF_109_16 | Exclude all activity instances from these cases from duration estimation |
| Incomplete interior | WF_1107_17 | Exclude from duration estimation |
| Failure retries | 8 events across cases | Include in failure rate estimation; exclude failed attempt durations from processing time estimation (use only successful completions) |

## 8. Extraction Priority

| Priority | Extraction | Rationale |
|----------|-----------|-----------|
| 1 | Processing times per activity | Core simulation input; all activities need durations |
| 2 | Inter-arrival times (burst model) | Drives system load and WIP dynamics |
| 3 | Failure rates per activity | Affects throughput and resource utilization |
| 4 | Transport times per VGR | High-frequency activity; impacts VGR utilization |
| 5 | Parameter distributions | Secondary inputs; some are deterministic per variant |

## 9. Known Limitations and Flags for Modeling Stage

1. **Small sample sizes**: Many activities have < 10 observations. Distribution fits will have high uncertainty. Flag for sensitivity analysis.
2. **VGR pooling**: Single distribution per VGR resource ignores route-specific differences. Revisit if transport time variance is high.
3. **Burst model**: Only 7 bursts observed. Burst size and gap IAT distributions are based on very small samples.
4. **Failure data**: Only 8 failures total. Per-activity failure rates may be unreliable.
5. **Right-censored cases**: 3 cases truncated at window end. If these had different processing characteristics, estimates may be biased.
6. **Concurrent steps**: Overlapping `/hbw/store_empty_bucket` → `/ov/burn` and `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` require careful duration extraction to avoid double-counting.
