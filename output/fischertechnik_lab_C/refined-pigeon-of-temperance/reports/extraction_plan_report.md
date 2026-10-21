# Extraction Plan Report — Fischertechnik Lab C

## 1. Scope

Extract stochastic parameters from the observed event log (379 activity instances, 37 workpieces, ~91 min window) to populate the digital twin. The twin must reproduce **actual observed behavior**, not planned/nominal targets.

## 2. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| **durations-processing-times-agent** | ✅ Yes | 21 activities with valid start/end timestamps; need per-activity duration distributions |
| **inter-arrival-times-agent** | ✅ Yes | Bursty arrival process (12 bursts, mean size 3.1, gap IAT ~419s) requires characterization |
| **quantities-quality-agent** | ❌ No | No quantity columns in the data. Quality outcomes (success/failure, early exits) are already captured in the topology report and spec variants |
| **distribution-fitting-agent** | ✅ Yes | Must fit distributions to all extracted durations and inter-arrival times |

## 3. Duration Extraction Plan

### 3.1 Grouping Strategy

**Per-activity grouping** (not per activity × resource). The topology shows resources within each class are interchangeable parallel tracks (e.g., `mm_1`/`mm_2`, `ov_1`/`ov_2`). Pooling across resources within a class increases sample size and is statistically justified.

**Exception — single-resource activities** (no pooling needed):
- `/hw/human_review` → `hw_1` only
- `/pm/punch_gill`, `/pm/punch_recesses`, `/pm/punch_ribbing` → `pm_1` only
- `/dm/lower`, `/dm/drill`, `/dm/cylindrical_drill` → `dm_2` only

### 3.2 Duration Computation

- **Source**: "start" lifecycle rows only
- **Formula**: `duration = operation_end_time − time:timestamp`
- **Exclude**: "scheduled" rows (predicted end times, not actual)

### 3.3 Cases to Exclude from Duration Estimation

| Exclusion | Count | Reason |
|---|---|---|
| Partial cases (`WF_101_26`, `WF_101_28`, `WF_1107_15`) | 3 cases (3 instances) | Only 1 activity each; incomplete workpieces |
| Failure instances (`lifecycle:state = "failure"`) | 5 instances | API errors (401/418); not representative of normal processing |
| `/hbw/unload` 0.03s outlier | 1 instance | Data error; planned time is ~30s, observed 0.03s is implausible |

### 3.4 Activity-Specific Notes

| Activity | Instances | Notes |
|---|---|---|
| `/ov/burn` | 32 | **Use observed mean (~31s), NOT planned (222s)**. The planned time is a target; actual burn is much shorter. This is the most critical duration override. |
| `/vgr/pick_up_and_transport` | 104 | Highest volume; split by variant if distributions differ materially |
| `/hbw/unload` | 37 | Remove 0.03s outlier before fitting |
| `/ov/temper` | 8 | Low sample; may need to pool with `/ov/burn` if distributions are similar |
| `/mm/transport_from_to` | 3 | Very low sample; flag for potential pooling with other mm activities |
| `/pm/punch_recesses`, `/pm/punch_ribbing` | 2 each | Very low sample; flag for potential pooling with other pm activities |
| `/dm/cylindrical_drill` | 2 | Very low sample; flag for potential pooling with `/dm/drill` |

### 3.5 WF_104 Rework Loop

WF_104 instances contain repeated activities (e.g., `/ov/burn` appears twice, `/sm/sort` appears twice). These are **not duplicates** — they represent rework cycles after failed human review. Include all instances in duration estimation; the rework loop is already modelled as a probabilistic branch in the variant routing.

## 4. Inter-Arrival Time Extraction Plan

### 4.1 Arrival Definition

- **Arrival event**: First activity (`/hbw/unload`) start time for each case
- **Process**: Single global arrival stream into `hbw`, then split by process-model proportions
- **Variant mix**: 9 variants drawn according to observed proportions (WF_1106: 16.2%, WF_102: 13.5%, WF_103: 13.5%, WF_104: 8.1%, WF_105: 10.8%, WF_109: 8.1%, WF_101: 10.8%, WF_108: 8.1%, WF_1107: 10.8%)

### 4.2 Burst Structure

The arrival process is **bursty**, not Poisson. Extract:

| Parameter | Description |
|---|---|
| **Burst size** | Number of workpieces per burst (mean ~3.1) |
| **Intra-burst IAT** | Time between consecutive arrivals within a burst (mean ~2s) |
| **Inter-burst gap** | Time between bursts (mean ~419s) |

### 4.3 Burst Detection

- **Burst threshold**: Arrivals within 60s of each other belong to the same burst
- **Gap threshold**: Gaps > 60s between arrivals indicate burst boundaries
- **Number of bursts**: 12 observed in the 91-minute window

## 5. Distribution Fitting Plan

### 5.1 Fitting Scope

Fit distributions to:
1. **Service durations** — per activity (21 activities)
2. **Burst sizes** — discrete distribution (Poisson or geometric)
3. **Intra-burst IATs** — continuous distribution (exponential or uniform)
4. **Inter-burst gaps** — continuous distribution (exponential or lognormal)

### 5.2 Candidate Distributions

| Parameter Type | Candidates | Selection Criterion |
|---|---|---|
| Service durations | Exponential, Lognormal, Gamma, Weibull | AIC/BIC + KS test |
| Burst sizes | Poisson, Geometric | AIC/BIC + Chi-square |
| IATs (intra-burst) | Exponential, Uniform | AIC/BIC + KS test |
| IATs (inter-burst) | Exponential, Lognormal, Gamma | AIC/BIC + KS test |

### 5.3 Low-Sample Activities

For activities with < 5 observations, consider:
- Pooling with functionally similar activities (e.g., `/dm/cylindrical_drill` with `/dm/drill`)
- Using a default distribution from the resource class
- Flagging for manual review

## 6. Execution Order

1. **durations-processing-times-agent**: Extract per-activity durations, apply exclusions
2. **inter-arrival-times-agent**: Detect bursts, extract burst parameters
3. **distribution-fitting-agent**: Fit distributions to all extracted parameters
4. **Review**: Validate fitted distributions against observed statistics (mean, variance, percentiles)

## 7. Key Assumptions

1. **`/ov/burn` duration**: Use observed mean (~31s), not planned (222s). Building a digital twin of actual behavior.
2. **Single arrival process**: One global stream into `hbw`, split by variant proportions downstream.
3. **WF_104 rework**: Probabilistic branch after `/hw/human_review`; all rework instances included in duration estimation.
4. **`/hbw/unload` 0.03s outlier**: Data error; excluded from estimation.
5. **Resource interchangeability**: Resources within a class (e.g., `mm_1`/`mm_2`) are pooled for duration estimation.
6. **Early exits**: Modelled as scrap/abandonment per variant routing; not used for duration estimation of activities beyond the exit point.
