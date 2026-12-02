# Extraction Plan Report — Fischertechnik Lab B

## 1. Overview

This plan specifies which simulation parameters must be extracted from the event log in Phase 4, which agents perform each extraction, and the grouping/exclusion strategy for each.

| Parameter | Source Columns | Agent |
|---|---|---|
| Service times | `time:timestamp` (start) + `operation_end_time` (end) | durations-processing-times-agent |
| Inter-arrival times | `time:timestamp` of case first activity | inter-arrival-times-agent |
| Quantities / quality | — (no relevant columns) | quantities-quality-agent (SKIP) |
| Distribution fitting | Extracted durations & inter-arrivals | distribution-fitting-agent |

## 2. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| **durations-processing-times-agent** | ✅ YES | 20 activities with start/end timestamps; service times must be estimated per activity (and per activity × resource where multi-resource activities exist) |
| **inter-arrival-times-agent** | ✅ YES | 38 case releases with bursty pattern; inter-arrival times must be extracted to characterise the two-regime arrival process |
| **quantities-quality-agent** | ❌ NO | No quantity or batch-size columns in the log. Quality outcomes are already captured as early-exit probabilities in the variant definitions (Phase 2). |
| **distribution-fitting-agent** | ✅ YES | Required to fit parametric distributions to all extracted service times and inter-arrival times for use in the SimPy model |

## 3. Service Time Extraction (durations-processing-times-agent)

### 3.1 Calculation

Service time = `operation_end_time` − `time:timestamp` of the `start` lifecycle row for each activity instance.

### 3.2 Grouping Strategy

**Default: group by activity name** (e.g., `/ov/burn`, `/mm/mill`).

**Exception — group by activity × resource** for activities served by multiple concrete resources, because the topology report shows distinct shop-floor assignments that may produce different processing times:

| Activity | Resources | Grouping |
|---|---|---|
| `/vgr/pick_up_and_transport` | `vgr_1`, `vgr_2` | Per activity × resource |
| `/mm/mill` | `mm_1`, `mm_2` | Per activity × resource |
| `/mm/deburr` | `mm_1`, `mm_2` | Per activity × resource |
| `/ov/burn` | `ov_1`, `ov_2` | Per activity × resource |
| `/sm/sort` | `sm_1`, `sm_2` | Per activity × resource |
| `/sm/transport` | `sm_1`, `sm_2` | Per activity × resource |
| `/wt/pick_up_and_transport` | `wt_1`, `wt_2` | Per activity × resource |

All other activities are served by a single resource and are grouped by activity name only:

| Activity | Resource | Grouping |
|---|---|---|
| `/hbw/unload` | `hbw_2` | Per activity |
| `/hbw/store` | `hbw_1` | Per activity |
| `/hbw/store_empty_bucket` | `hbw_2` | Per activity |
| `/hbw/get_empty_bucket` | `hbw_1` | Per activity |
| `/mm/drill` | `mm_2` | Per activity |
| `/mm/transport_from_to` | `mm_1` | Per activity |
| `/ov/temper` | `ov_1` | Per activity |
| `/pm/punch_gill` | `pm_1` | Per activity |
| `/pm/punch_recesses` | `pm_1` | Per activity |
| `/pm/punch_ribbing` | `pm_1` | Per activity |
| `/dm/lower` | `dm_2` | Per activity |
| `/dm/cylindrical_drill` | `dm_2` | Per activity |
| `/hw/human_review` | `hw_1` | Per activity |

### 3.3 Exclusions

- **Exclude failed instances**: 9 activity instances with `lifecycle:state` = `failure` are excluded from service time estimation. These represent precondition failures (HTTP 418/401) and do not reflect normal processing duration.
- **Include early-exit cases**: Activity instances from the 24 early-exit cases ARE included, provided the individual activity completed successfully. Early exits are a routing phenomenon (modelled in variants), not a service-time phenomenon.
- **Include retries**: Retried activities (new `identifier:id` for the same `case`) are included as separate observations, as they represent valid processing attempts.

### 3.4 Expected Output

A table of service time statistics per group (activity or activity × resource):

| Group | N | Mean (s) | Std (s) | Min (s) | Max (s) | Median (s) |
|---|---|---|---|---|---|---|
| `/hbw/unload` | ... | ... | ... | ... | ... | ... |
| `/vgr/pick_up_and_transport` × `vgr_1` | ... | ... | ... | ... | ... | ... |
| `/vgr/pick_up_and_transport` × `vgr_2` | ... | ... | ... | ... | ... | ... |
| ... | ... | ... | ... | ... | ... | ... |

## 4. Inter-Arrival Time Extraction (inter-arrival-times-agent)

### 4.1 Calculation

Inter-arrival time = `time:timestamp` of the first activity (`/hbw/unload`) of case *i+1* minus `time:timestamp` of the first activity of case *i*, ordered by release time.

### 4.2 Strategy

- Extract all 37 inter-arrival times between the 38 case releases.
- The topology report identifies a **two-regime pattern**: bursts (mean ~2.4 s, size ~2.7) separated by gaps (mean ~395 s).
- The agent should report:
  1. Raw inter-arrival times (sorted)
  2. Summary statistics (mean, std, min, max)
  3. Identification of burst vs. gap regimes (e.g., via threshold or mixture modelling)
  4. Recommended representation for simulation (e.g., compound process: Poisson burst arrivals + exponential gaps, or empirical distribution)

### 4.3 Exclusions

No exclusions — all 38 cases are genuine releases within the observation window (no initial WIP, no left-censoring).

## 5. Distribution Fitting (distribution-fitting-agent)

### 5.1 Scope

Fit parametric distributions to:
1. **Each service time group** from Section 3.2 (approximately 20–25 groups depending on resource splits)
2. **Inter-arrival times** from Section 4 (potentially separate fits for burst and gap regimes)

### 5.2 Candidate Distributions

For service times (typically right-skewed, bounded below by 0):
- Exponential, Lognormal, Gamma, Weibull, Normal (if low CV)

For inter-arrival times (two-regime):
- Mixture of two exponentials (burst + gap)
- Or empirical distribution if parametric fit is poor

### 5.3 Selection Criteria

- Use AIC/BIC for model selection
- Require Kolmogorov-Smirnov p-value > 0.05 (or report best fit even if not significant, given small sample sizes)
- For groups with N < 5, report raw statistics only and flag as "insufficient data for distribution fitting"

### 5.4 Small Sample Warning

With only 38 cases and 461 activity instances spread across 20+ groups, many groups will have fewer than 10 observations. The agent should:
- Report all groups regardless of sample size
- Flag groups with N < 10 as "low confidence"
- Suggest pooling related groups where distributions are statistically indistinguishable (e.g., `/vgr/pick_up_and_transport` × `vgr_1` vs `vgr_2` if not significantly different)

## 6. Summary of Extraction Tasks

| # | Task | Agent | Groups | Observations (est.) | Notes |
|---|---|---|---|---|---|
| 1 | Service times (single-resource activities) | durations-processing-times-agent | 13 activities | ~200–250 | Exclude 9 failures |
| 2 | Service times (multi-resource activities) | durations-processing-times-agent | 7 activities × 2 resources = 14 groups | ~200–250 | Split by resource |
| 3 | Inter-arrival times | inter-arrival-times-agent | 1 (all releases) | 37 gaps | Two-regime pattern |
| 4 | Distribution fitting | distribution-fitting-agent | ~27 service groups + 1–2 arrival groups | — | Flag N < 10 |

## 7. Assumptions

1. **Service times are stationary** within the ~99-minute observation window.
2. **Resource-specific service times** may differ for dual-resource activities due to shop-floor differences (floor 1 vs floor 2), tooling, or workpiece routing.
3. **Failed instances are not informative** for service time estimation; they represent precondition failures, not processing duration.
4. **Early-exit cases provide valid service times** for the activities they completed successfully.
5. **Bursty arrivals** are modelled as a compound process rather than a single Poisson process.
6. **Small samples** (N < 10 per group) are common; distribution fits should be interpreted with caution and empirical distributions may be preferred for very small groups.
