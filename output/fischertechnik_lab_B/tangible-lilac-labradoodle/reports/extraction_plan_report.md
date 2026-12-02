# Extraction Plan Report — Phase 3

## 1. Parameter Extractions Required

| Parameter | Needed? | Source Columns | Notes |
|-----------|---------|---------------|-------|
| **Service times per activity** | ✅ Yes | `operation_end_time` − `time:timestamp` (on `start` rows) | 20 activities, each maps to a single resource. Group by activity only. |
| **Inter-arrival times** | ✅ Yes | `time:timestamp` of first activity (`/hbw/unload`) per case | Bursty open release: extract burst sizes, within-burst IAT, between-burst IAT. |
| **Quantities / Quality** | ❌ No | — | No batch-size, throughput, or defect-rate columns beyond binary success/failure. Skip. |
| **Distribution fitting** | ✅ Yes | Derived from service times + IATs | Fit parametric distributions to all extracted durations. |

## 2. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason |
|-----------|---------|--------|
| `durations-processing-times-agent` | ✅ Yes | Extract service times for all 20 activities from 452 successful instances. |
| `inter-arrival-times-agent` | ✅ Yes | Extract bursty arrival pattern: 14 bursts, 38 releases over ~99 min. |
| `quantities-quality-agent` | ❌ No | No quantity or quality columns in the log. |
| `distribution-fitting-agent` | ✅ Yes | Fit distributions to service times and inter-arrival times. |

**Execution order:**

1. `durations-processing-times-agent` (independent)
2. `inter-arrival-times-agent` (independent)
3. `distribution-fitting-agent` (depends on both 1 and 2)

## 3. Grouping Strategy

### 3.1 Service Times — Per Activity

Group **per activity** (20 groups). Each activity is executed on exactly one resource per variant (e.g., `/mm/mill` always on `mm_1`, `/ov/burn` on `ov_1` or `ov_2` depending on variant). No activity × resource splitting is needed because the topology shows deterministic resource assignment per activity.

**Activities to extract (20):**

| # | Activity | Resource(s) | Successful Instances |
|---|----------|-------------|---------------------|
| 1 | `/hbw/unload` | hbw_2 | — |
| 2 | `/hbw/store_empty_bucket` | hbw_2 | — |
| 3 | `/hbw/get_empty_bucket` | hbw_1 | — |
| 4 | `/hbw/store` | hbw_1 | — |
| 5 | `/vgr/pick_up_and_transport` | vgr_1, vgr_2 | — |
| 6 | `/ov/burn` | ov_1, ov_2 | — |
| 7 | `/ov/temper` | ov_1 | — |
| 8 | `/mm/mill` | mm_1, mm_2 | — |
| 9 | `/mm/deburr` | mm_1, mm_2 | — |
| 10 | `/mm/drill` | mm_2 | — |
| 11 | `/mm/transport_from_to` | mm_1 | — |
| 12 | `/sm/sort` | sm_1, sm_2 | — |
| 13 | `/sm/transport` | sm_1, sm_2 | — |
| 14 | `/wt/pick_up_and_transport` | wt_1, wt_2 | — |
| 15 | `/dm/lower` | dm_2 | — |
| 16 | `/dm/cylindrical_drill` | dm_2 | — |
| 17 | `/pm/punch_gill` | pm_1 | — |
| 18 | `/pm/punch_recesses` | pm_1 | — |
| 19 | `/pm/punch_ribbing` | pm_1 | — |
| 20 | `/hw/human_review` | hw_1 | — |

### 3.2 Inter-Arrivals — Global Bursty Process

Single global arrival process. Decompose into:
- **Burst size distribution**: 14 bursts, mean size 2.7 (range 1–9)
- **Within-burst IAT**: mean 2.4s
- **Between-burst IAT**: mean 394.7s

## 4. Exclusion Rules

| Case Type | Count | Action | Rationale |
|-----------|-------|--------|-----------|
| **Failed activity instances** (response 418/401) | 9 | **Exclude** from service time estimation | These are retries; their durations are not representative of normal processing. |
| **Early-exit cases** (24 incomplete) | 24 cases | **Include** their completed steps | Steps that ran to completion have valid service times. Early exit is a routing decision, not a data quality issue. |
| **Right-censored cases** | 0 | N/A | No cases truncated at window end. |
| **Left-censored cases** | 0 | N/A | No initial WIP at window start. |

## 5. What to Skip and Why

- **`quantities-quality-agent`**: The log contains no batch sizes, production quantities, or graded quality metrics. The binary success/failure outcome is already captured in the topology report (98.0% success rate). No extraction needed.
- **Waiting time extraction**: Waiting times are already fully characterized in the topology report (mean, P90, decomposition by resource class). No separate extraction agent needed.
- **Resource-specific service time splitting**: Each activity maps to exactly one resource per variant. No evidence of resource-specific performance differences within an activity.

## 6. Data Preparation Notes

- **Service time calculation**: `operation_end_time` − `time:timestamp` on the `start` lifecycle row, linked via `identifier:id`.
- **Filter**: Exclude 9 failed instances (lifecycle:state = "failure") before service time aggregation.
- **Planned operation time**: Parse `planned_operation_time` from string format (`"0 days 00:00:47"`) to numeric seconds for comparison with actual service times.
- **Inter-arrival extraction**: Use `time:timestamp` of the first `/hbw/unload` event per case, sorted chronologically. Identify bursts using the gap-to-burst ratio (161.5) from the topology report.
- **Concurrent steps**: 68.4% of cases have overlapping steps. Service times for concurrent pairs should be extracted independently (they represent parallel processes, not sequential chains).

## 7. Summary

| Extraction | Groups | Observations (est.) | Agent |
|------------|--------|---------------------|-------|
| Service times | 20 activities | ~452 successful instances | `durations-processing-times-agent` |
| Inter-arrivals | 1 global process | 38 releases, 14 bursts | `inter-arrival-times-agent` |
| Distribution fitting | 20 + 3 distributions | — | `distribution-fitting-agent` |

**Total agents to deploy: 3 of 4** (quantities-quality-agent skipped).