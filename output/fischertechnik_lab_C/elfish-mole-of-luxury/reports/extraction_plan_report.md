# Extraction Plan Report — Fischertechnik Lab C

## 1. Extraction Scope

| Parameter | Needed? | Source Columns | Grouping |
|---|---|---|---|
| **Service times** | **Yes** | `time:timestamp` (start row) + `operation_end_time` (start row) | Per activity |
| **Inter-arrival times** | **Yes** | `time:timestamp` on `scheduled` rows of `/hbw/unload` (first activity) | Global (all cases) |
| **Quantities / Quality** | **No** | No relevant columns in cleaned log | N/A |
| **Distribution fitting** | **Yes** | Derived from service times + inter-arrival times | Per activity + arrival process |

## 2. Sub-Agent Deployment Table

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| `durations-processing-times-agent` | **Yes** | 374 successful activity instances across 21 activities; service times computable from `time:timestamp` (start) and `operation_end_time` |
| `inter-arrival-times-agent` | **Yes** | 37 cases with known entry times; bursty pattern (12 bursts, ~3 cases/burst, ~419 s gaps) requires explicit modelling |
| `quantities-quality-agent` | **No** | No quantity or quality columns exist in the cleaned event log |
| `distribution-fitting-agent` | **Yes** | Required to fit distributions to extracted service times (per activity) and inter-arrival times (burst + gap components) |

**Execution order:**
1. `durations-processing-times-agent` — extract service times
2. `inter-arrival-times-agent` — extract arrival process parameters
3. `distribution-fitting-agent` — fit distributions to both outputs

## 3. Service Time Extraction

### 3.1 Computation Method

For each activity instance with `lifecycle:transition` = `start`:
- **Service time** = `operation_end_time` − `time:timestamp` (on the start row)

This measures the actual processing duration, excluding queueing and hand-off delays.

### 3.2 Grouping Strategy

**Group by activity name only** (not activity × resource). Rationale:

- Resources are deterministically assigned per activity via variant routing (e.g., `/ov/burn` always uses `ov_1` on Line 1 variants, `ov_2` on Line 2 variants)
- The topology report shows no resource-specific service time differences within resource classes
- `/vgr/pick_up_and_transport` is the only activity shared across both lines (vgr_1 and vgr_2), but vgr resources are functionally identical and show no performance divergence
- Grouping by activity maximises sample size per group (critical given only 37 cases)

### 3.3 Inclusion / Exclusion Criteria

| Criterion | Decision | Rationale |
|---|---|---|
| Successful instances (`lifecycle:state` = `success`) | **Include** | 374 instances; valid service times |
| Failed instances (`lifecycle:state` = `failure`) | **Exclude** | 5 instances; service time may be truncated or invalid |
| Early-exit cases (24 incomplete cases) | **Include completed steps** | Steps that completed successfully have valid service times; early exit is a routing phenomenon, not a service time issue |
| Retried activity instances | **Include** | Retries are new activity instances with independent service times |

### 3.4 Expected Sample Sizes

Activities with higher expected counts (from 374 successes across 21 activities):
- `/vgr/pick_up_and_transport`: ~80–90 instances (appears 3–5× per case)
- `/hbw/unload`, `/hbw/store_empty_bucket`, `/hbw/store`: ~30–35 each
- `/ov/burn`: ~30 instances
- Low-count activities (≤10 instances): `/pm/punch_recesses`, `/pm/punch_ribbing`, `/pm/punch_gill`, `/dm/lower`, `/dm/drill`

**Note:** Low-count activities may have insufficient data for robust distribution fitting. The distribution-fitting agent should flag these and consider pooling with similar activities or using the planned duration as a fallback.

## 4. Inter-Arrival Time Extraction

### 4.1 Entry Point

Case entry is identified by the first `/hbw/unload` activity (lifecycle:transition = `scheduled`) for each case.

### 4.2 Burst Structure

The arrival process has two distinct regimes:

| Component | Description | Parameter to Extract |
|---|---|---|
| **Gap IAT** | Time between bursts | ~419 s mean; fit distribution to 11 inter-burst gaps |
| **Burst IAT** | Time between cases within a burst | ~2.0 s mean; fit distribution to intra-burst intervals |
| **Burst size** | Cases per burst | Mean ~3.1; fit distribution to 12 burst sizes |

### 4.3 Extraction Method

1. Sort all 37 case entry times chronologically
2. Compute 36 inter-arrival times between consecutive entries
3. Identify burst boundaries (gaps > threshold, e.g., >100 s)
4. Separate into gap IATs (between bursts) and burst IATs (within bursts)
5. Extract burst sizes

## 5. Distribution Fitting

### 5.1 Service Time Distributions

For each of the 21 activities:
- Fit candidate distributions (exponential, lognormal, gamma, Weibull, normal) to the extracted service times
- Select best fit using AIC/BIC
- Flag activities with <10 observations as low-confidence

### 5.2 Arrival Process Distributions

- **Gap IATs**: Fit to 11 inter-burst gaps (exponential, lognormal, gamma)
- **Burst IATs**: Fit to intra-burst intervals (exponential, uniform)
- **Burst sizes**: Fit discrete distribution (Poisson, geometric) to 12 burst sizes

### 5.3 Planned Duration as Reference

The `planned_operation_time` column provides nominal durations for each activity. These serve as:
- Sanity checks against fitted distributions (mean should be close to planned)
- Fallback values for low-count activities where fitting is unreliable

## 6. Failure Modelling

5 failures (1.3% of activity instances) are excluded from service time estimation. For the simulation:
- Failure probability per activity can be estimated from the 5 failure events
- Failure types: 3× HTTP 418 (precondition not met), 2× HTTP 401 (unauthorised)
- Given the low failure rate, a simple Bernoulli failure probability per activity is sufficient
- No separate failure duration distribution is needed (failed instances are excluded)

## 7. Summary of Deliverables

| Deliverable | Agent | Output |
|---|---|---|
| Service times per activity (21 groups) | durations-processing-times-agent | CSV of activity → service time samples |
| Arrival process parameters | inter-arrival-times-agent | Gap IATs, burst IATs, burst sizes |
| Fitted distributions | distribution-fitting-agent | Distribution type + parameters per activity; arrival process model |
