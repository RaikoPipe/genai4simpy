# Extraction Plan Report — Fischertechnik Lab C

## 1. Overview

This report defines the parameter extraction strategy for Phase 4 of the simulation pipeline. It specifies which parameters to extract, how to group them, which cases to exclude, and which sub-agents to deploy.

**Dataset:** 37 cases, 21 activity types, 15 machines, 9 variants, 379 activity instances (374 successful, 5 failed).

## 2. Sub-Agent Deployment Table

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| `durations-processing-times-agent` | ✅ YES | 21 activities with observable service times from 374 successful completions |
| `inter-arrival-times-agent` | ✅ YES | Bursty arrivals (12 bursts, ~3 cases each, ~419s gaps) require extraction of burst structure |
| `quantities-quality-agent` | ❌ NO | No quantity columns in cleaned schema; quality is binary success/failure already captured in lifecycle |
| `distribution-fitting-agent` | ✅ YES | Required for service times (21 activities) and arrival process (burst IATs, gap IATs) |

**Deployment order:**
1. `durations-processing-times-agent` — service times are the largest extraction task
2. `inter-arrival-times-agent` — arrival process extraction
3. `distribution-fitting-agent` — fits distributions to extracted service times and arrival times

## 3. Service Time Extraction

### 3.1 Grouping Strategy

**Group by activity only** (not activity × resource). Rationale:
- Shop floors 1 and 2 are largely independent; variants consistently use either `_1` or `_2` resources
- No evidence of resource-specific service time differences within the same activity type
- 21 distinct activities across 9 variants

### 3.2 Activities Requiring Service Time Extraction

All 21 activities with successful completions:

| Activity | Resource Class | Instances (success) | Notes |
|---|---|---|---|
| `/hbw/unload` | hbw | — | First activity; some failures at this step |
| `/vgr/pick_up_and_transport` | vgr | — | Appears in all variants; most frequent activity |
| `/hbw/store_empty_bucket` | hbw | — | Highest priority at HBW queue |
| `/ov/burn` | ov | — | Often concurrent with next step |
| `/ov/temper` | ov | — | Follows burn in some variants |
| `/wt/pick_up_and_transport` | wt | — | Hand-off activity |
| `/mm/mill` | mm | — | Processing activity |
| `/mm/deburr` | mm | — | Follows mill |
| `/mm/drill` | mm | — | Alternative to mill in some variants |
| `/mm/transport_from_to` | mm | — | Transport variant |
| `/sm/sort` | sm | — | Sorting activity |
| `/sm/transport` | sm | — | Transport variant |
| `/dm/lower` | dm | — | Drilling machine setup |
| `/dm/drill` | dm | — | Drilling activity |
| `/pm/punch_recesses` | pm | — | Punching variant |
| `/pm/punch_ribbing` | pm | — | Punching variant |
| `/pm/punch_gill` | pm | — | Punching variant |
| `/hw/human_review` | hw | — | Human-in-the-loop step |
| `/hbw/get_empty_bucket` | hbw | — | Often concurrent with VGR |
| `/hbw/store` | hbw | — | Terminal activity |

### 3.3 Exclusions

- **5 failed instances** (`lifecycle:state = failure`): Excluded from service time statistics. These represent HTTP 418 (preconditions not met) or 401 (authorization failures).
- **24 early-exit cases**: Retained for service time extraction of activities they completed. Early exits are genuine process behavior, not censoring.

### 3.4 Calculation

Service time = `operation_end_time` − `time:timestamp` on `start` row.

## 4. Arrival Process Extraction

### 4.1 What to Extract

- **Inter-arrival times** between case starts (first activity: `/hbw/unload`)
- **Burst structure**: burst sizes, intra-burst IATs (~2s), inter-burst gap IATs (~419s)
- **Burst identification**: 12 bursts of ~3 cases each

### 4.2 Modelling Approach

Model as **bursty open release** rather than simple Poisson:
- Extract burst size distribution (mean ~3.08)
- Extract intra-burst IAT distribution (mean ~1.97s)
- Extract inter-burst gap IAT distribution (mean ~418.83s)
- Note modest completion-triggered release lift (10.8%, 3.3× over chance) but not strong enough for closed-loop modelling

### 4.3 Data Source

Case start times = `time:timestamp` on `scheduled` row of `/hbw/unload` activity for each case.

## 5. Failure Probability Extraction

### 5.1 What to Extract

- **Overall failure rate**: 5/379 = 1.3%
- **Per-activity failure rates**: Identify which activities have failures
- **Failure types**: HTTP 418 (preconditions not met) vs HTTP 401 (authorization failures)

### 5.2 Approach

- Extract failure counts per activity from the 5 failed instances
- Report as conditional probability: P(failure | activity started)
- Note: Failures occur at activity start (precondition check), not during processing

## 6. Distribution Fitting

### 6.1 Service Time Distributions

For each of 21 activities:
- Fit candidate distributions (exponential, lognormal, gamma, Weibull)
- Use AIC/BIC for model selection
- Report best-fit distribution and parameters
- Note small sample sizes for some activities (may need pooling or default distributions)

### 6.2 Arrival Process Distributions

- **Intra-burst IATs**: Fit distribution to ~2s gaps within bursts
- **Inter-burst gap IATs**: Fit distribution to ~419s gaps between bursts
- **Burst sizes**: Fit discrete distribution (Poisson or geometric) to burst sizes

### 6.3 Waiting Time Distributions (Optional)

- HBW waiting times (mean 177.9s, priority queue) — may need custom modelling
- VGR waiting times (mean 19.4s, FIFO) — likely exponential or similar
- Other resources: 100% extraneous waiting, model as fixed delays or short distributions

## 7. Special Considerations

### 7.1 Intra-Case Concurrency

81% of cases show overlapping steps. Four concurrent pairs identified:
1. `/hbw/store_empty_bucket` || `/ov/burn` (17 occurrences, 35.5s mean overlap)
2. `/hbw/store_empty_bucket` || `/vgr/pick_up_and_transport` (13 occurrences, 28.8s mean overlap)
3. `/vgr/pick_up_and_transport` || `/hbw/get_empty_bucket` (5 occurrences, 17.2s mean overlap)
4. `/hbw/get_empty_bucket` || `/vgr/pick_up_and_transport` (4 occurrences, 22.3s mean overlap)

These are already captured in the variant routing spec (`concurrent_with_previous: true`). No additional extraction needed.

### 7.2 HBW Priority Queue

HBW uses priority discipline (case_age/activity_priority), not FIFO. Priority order:
1. `/hbw/store_empty_bucket` (highest)
2. `/hbw/store`
3. `/hbw/get_empty_bucket`
4. `/hbw/unload` (lowest)

This affects waiting time modelling but not service time extraction.

### 7.3 Early Exits

24/37 cases exit mid-process. These are genuine process behavior (scrap, abandonment, mid-process failures), not window censoring. Early exit probabilities are already estimated per variant in the topology report. No additional extraction needed.

### 7.4 WF_104 Routing

No complete cases for WF_104. Main sequence is the longest observed partial path (23 steps). Service times for WF_104-specific activities may have very small sample sizes.

## 8. Summary of Extraction Tasks

| Task | Agent | Input | Output |
|---|---|---|---|
| Service times per activity | durations-processing-times-agent | 374 successful completions | 21 activity service time distributions |
| Arrival process | inter-arrival-times-agent | Case start times (37 cases) | Burst structure parameters |
| Failure rates | durations-processing-times-agent | 5 failed instances | Per-activity failure probabilities |
| Distribution fitting | distribution-fitting-agent | Extracted service times, arrival times | Fitted distribution parameters |

## 9. Assumptions

1. Service times are activity-specific, not resource-instance-specific (shop floor independence)
2. Failed instances are excluded from service time statistics but used for failure rate estimation
3. Early exits are genuine process behavior, not censoring
4. Bursty arrival structure (bursts + gaps) is the appropriate model for case arrivals
5. Small sample sizes for some activities may require pooling or default distributions
