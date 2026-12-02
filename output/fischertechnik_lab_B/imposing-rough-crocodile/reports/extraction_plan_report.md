# Extraction Plan Report — Fischertechnik Lab

## 1. Agent Deployment Table

| Sub-Agent | Deploy? | Reason |
|-----------|---------|--------|
| `durations-processing-times-agent` | ✅ YES | All 20 activities have start/end timestamps (`operation_end_time` on `start` rows). Extract actual service durations + planned durations for comparison. |
| `inter-arrival-times-agent` | ✅ YES | 38 cases with arrival timestamps. Bursty arrival pattern (14 bursts, mean gap 395s). Use all 38 cases including 3 failure-only cases — arrivals are real system inputs. |
| `quantities-quality-agent` | ✅ YES | 9 failures (1.95%) across 461 activity instances. Early exit probabilities per variant (0–100%). Extract failure rates, success/failure outcomes, and early exit parameters. |
| `distribution-fitting-agent` | ✅ YES | Required for all extracted durations and inter-arrival times. Low-sample combos need pooling strategy. |

## 2. Duration/Processing Time Extraction Strategy

### 2.1 Grouping Hierarchy

**Primary grouping: activity × resource** (not activity alone)

Rationale: The topology shows resource specialization that affects durations:
- `vgr_1` (post-processing transport) vs `vgr_2` (initial transport) — different roles
- `mm_1` (line 1: mill, deburr, transport) vs `mm_2` (line 2: mill, drill, deburr) — different variant groups
- `ov_1` (burn + temper) vs `ov_2` (burn only) — different activity sets
- `hbw_1` (end-of-line) vs `hbw_2` (beginning-of-line) — different activities

**Secondary grouping: pool within resource class** for low-sample combos

Threshold: <5 observations per activity-resource combo triggers pooling within the resource class.

### 2.2 Activity-Resource Combinations to Extract

| Activity | Resources | N Instances | Strategy |
|----------|-----------|-------------|----------|
| `/hbw/unload` | hbw_2 | 38 | Direct extraction |
| `/hbw/store_empty_bucket` | hbw_2 | 37 | Direct extraction |
| `/hbw/get_empty_bucket` | hbw_1 | 15 | Direct extraction |
| `/hbw/store` | hbw_1 | 14 | Direct extraction |
| `/vgr/pick_up_and_transport` | vgr_1, vgr_2 | 127 | Split by resource (vgr_1: ~70, vgr_2: ~57) |
| `/mm/mill` | mm_1, mm_2 | ~20 | Split by resource |
| `/mm/deburr` | mm_1, mm_2 | ~15 | Split by resource |
| `/mm/drill` | mm_2 | ~8 | Direct extraction |
| `/mm/transport_from_to` | mm_1 | ~3 | Pool with mm class if <5 |
| `/ov/burn` | ov_1, ov_2 | ~30 | Split by resource |
| `/ov/temper` | ov_1 | ~10 | Direct extraction |
| `/wt/pick_up_and_transport` | wt_1, wt_2 | ~25 | Split by resource |
| `/sm/sort` | sm_1, sm_2 | ~12 | Split by resource |
| `/sm/transport` | sm_1, sm_2 | ~10 | Split by resource |
| `/pm/punch_gill` | pm_1 | ~3 | Pool with pm class |
| `/pm/punch_recesses` | pm_1 | ~3 | Pool with pm class |
| `/pm/punch_ribbing` | pm_1 | ~4 | Pool with pm class |
| `/dm/lower` | dm_2 | ~4 | Pool with dm class |
| `/dm/cylindrical_drill` | dm_2 | ~4 | Pool with dm class |
| `/hw/human_review` | hw_1 | 30 | Direct extraction |

### 2.3 Planned vs Actual Durations

**Extract both:**
- **Actual duration**: `operation_end_time` (from `start` row) − `time:timestamp` (from `start` row)
- **Planned duration**: Parse `planned_operation_time` column (format: `0 days HH:MM:SS`)

**Purpose:** Compare planned vs actual for validation. Planned durations serve as reference values; actual durations are fitted for simulation.

### 2.4 Failure Handling for Durations

- **Successful completions**: Extract duration normally
- **Failed completions**: Extract duration up to failure point. These durations may be shorter than successful completions.
- **Separate extraction**: Extract failure durations separately from success durations to detect if failures have different duration distributions.

## 3. Inter-Arrival Time Extraction Strategy

### 3.1 Scope

- **All 38 cases** included (including 3 failure-only cases: `WF_101_13`, `WF_101_15`, `WF_101_16`)
- Rationale: Arrivals are real system inputs regardless of downstream outcomes
- Arrival time: `time:timestamp` from the `scheduled` transition of the first activity (`/hbw/unload`)

### 3.2 Bursty Arrival Pattern

The topology identified a two-regime arrival process:
- **Bursts**: 14 bursts, mean size 2.7 cases, burst IAT ~2.4s
- **Gaps**: Mean gap IAT ~395s between bursts

**Extraction approach:**
1. Extract all 37 inter-arrival times between consecutive case arrivals
2. Identify burst boundaries (IAT < threshold, e.g., 60s)
3. Extract burst sizes (number of cases per burst)
4. Extract gap IATs (time between bursts)
5. Extract within-burst IATs (time between cases within a burst)

### 3.3 Distribution Fitting for Arrivals

- **Burst size**: Discrete distribution (likely Poisson or geometric)
- **Gap IAT**: Continuous distribution (likely exponential or lognormal)
- **Within-burst IAT**: Continuous distribution (likely uniform or exponential)

## 4. Quantity and Quality Statistics Extraction

### 4.1 Failure Probabilities

**Per activity:**
- Extract failure count and total count per activity
- Compute empirical failure probability: `failures / total_instances`
- Activities with failures: `/hbw/store_empty_bucket` (2), `/wt/pick_up_and_transport` (4), `/hbw/unload` (2), `/vgr/pick_up_and_transport` (1)
- Activities without failures: 16 activities (0 observed failures)

**Per activity-resource:**
- Extract failure rates at activity-resource level for more granular modeling
- Low-sample combos: pool within resource class for failure rate estimation

### 4.2 Early Exit Probabilities

**Per variant (from topology):**

| Variant | Early Exit Prob. | Exit Points |
|---------|------------------|-------------|
| WF_101 | 66.7% | After human_review (75%), after vgr (25%) |
| WF_102 | 60.0% | After human_review (33%), after vgr failure (33%), after unload failure (33%) |
| WF_103 | 100% | After human_review (80%), after burn (20%) |
| WF_104 | 60.0% | After human_review (33%), after burn (33%), after unload failure (33%) |
| WF_105 | 50.0% | After sort (100%) |
| WF_108 | 33.3% | After human_review (100%) |
| WF_109 | 100% | After human_review (100%) |
| WF_1106 | 50.0% | After human_review (50%), after cylindrical_drill (50%) |
| WF_1107 | 0% | — |

**Extraction:** These are already computed in the topology report. Extract as parameters for the simulation model.

### 4.3 Success/Failure Outcomes

- Extract outcome per activity instance (success/failure)
- Use for computing empirical failure probabilities
- No retry observed in data; model failures as retry-on-same-resource with delay per modeling context

## 5. Distribution Fitting Approach

### 5.1 General Strategy

1. **Compute empirical statistics** for each activity-resource combo:
   - Mean, median, std, min, max, percentiles (P10, P25, P50, P75, P90)
   - Sample size (N)

2. **Candidate distributions** (in order of preference):
   - Exponential (for memoryless processes)
   - Lognormal (for positive-skewed durations)
   - Normal (for symmetric durations with small CV)
   - Uniform (for bounded, flat distributions)
   - Gamma (for flexible positive distributions)

3. **Goodness-of-fit tests:**
   - Kolmogorov-Smirnov test (primary)
   - Anderson-Darling test (secondary, more sensitive to tails)
   - AIC/BIC for model selection

4. **Minimum sample size:**
   - N ≥ 10: Fit distribution directly
   - 5 ≤ N < 10: Fit with caution, report low confidence
   - N < 5: Pool within resource class or use planned duration as fallback

### 5.2 Low-Sample Handling

**Pooling hierarchy:**
1. Activity × resource (primary)
2. Activity × resource class (if N < 5 at level 1)
3. Resource class average (if N < 5 at level 2)
4. Planned duration (fallback if no empirical data)

**Activities requiring pooling:**
- `/mm/transport_from_to` (mm_1, ~3 instances) → pool with mm class
- `/pm/punch_gill` (pm_1, ~3 instances) → pool with pm class
- `/pm/punch_recesses` (pm_1, ~3 instances) → pool with pm class
- `/pm/punch_ribbing` (pm_1, ~4 instances) → pool with pm class
- `/dm/lower` (dm_2, ~4 instances) → pool with dm class
- `/dm/cylindrical_drill` (dm_2, ~4 instances) → pool with dm class

### 5.3 Planned Duration as Reference

- Use planned durations as initial guesses for distribution parameters
- Compare fitted distributions against planned values
- Flag activities where actual durations differ significantly from planned (>20% deviation)

## 6. Cases and Data Exclusions

### 6.1 No Censored Cases

- **Right-censored**: 0 (all cases complete within the observation window)
- **Left-censored**: 0 (window starts with 0 WIP)
- **Incomplete interior cases**: 24 (genuine early exits, not censored)

### 6.2 Usage by Analysis Type

| Analysis | Cases Used | Rationale |
|----------|------------|-----------|
| Arrival process | All 38 | Arrivals are real system inputs |
| Duration extraction | All 461 activity instances | Includes failed completions |
| Routing/variant-mix | 14 complete cases only | Incomplete cases don't represent full routing |
| Failure probabilities | All 461 instances | Need denominator of all attempts |
| Early exit probabilities | All 38 cases | Need to count both completions and exits |

## 7. Extraction Output Format

### 7.1 Duration Extraction Output

```json
{
  "activity": "/vgr/pick_up_and_transport",
  "resource": "vgr_1",
  "n_instances": 70,
  "actual_durations": {
    "mean": 25.3,
    "std": 5.2,
    "min": 18.1,
    "max": 35.7,
    "percentiles": {"P10": 20.1, "P25": 22.4, "P50": 25.0, "P75": 28.1, "P90": 31.2}
  },
  "planned_duration": 27.0,
  "failure_count": 1,
  "failure_rate": 0.014,
  "fitted_distribution": {
    "type": "lognormal",
    "params": {"mu": 3.2, "sigma": 0.2},
    "ks_statistic": 0.08,
    "p_value": 0.72
  }
}
```

### 7.2 Arrival Process Output

```json
{
  "total_cases": 38,
  "inter_arrival_times": [12.3, 2.1, 2.8, 395.2, ...],
  "burst_analysis": {
    "n_bursts": 14,
    "burst_sizes": [2, 3, 1, 4, ...],
    "gap_iats": [395.2, 412.1, ...],
    "within_burst_iats": [2.1, 2.8, ...]
  },
  "fitted_distributions": {
    "burst_size": {"type": "poisson", "params": {"lambda": 2.7}},
    "gap_iat": {"type": "exponential", "params": {"scale": 395.0}},
    "within_burst_iat": {"type": "uniform", "params": {"low": 1.0, "high": 4.0}}
  }
}
```

### 7.3 Quality/Failure Output

```json
{
  "activity": "/wt/pick_up_and_transport",
  "resource": "wt_1",
  "total_instances": 12,
  "success_count": 11,
  "failure_count": 1,
  "failure_probability": 0.083,
  "failure_durations": [15.2],
  "success_durations": [22.1, 23.4, ...]
}
```

## 8. Assumptions and Decisions

1. **Resource-specific durations**: Extract at activity-resource level due to observed resource specialization (line 1 vs line 2, vgr_1 vs vgr_2 roles).

2. **Pooling threshold**: N < 5 triggers pooling within resource class. This balances granularity with statistical reliability.

3. **Failure durations**: Extract separately from success durations. Failures may have different duration distributions (e.g., shorter if they fail early).

4. **Planned durations**: Extract as reference values but use actual durations for simulation parameters. Planned durations serve as validation checks.

5. **Bursty arrivals**: Model as two-regime process (burst size + gap IAT + within-burst IAT) rather than simple Poisson.

6. **Early exits**: Use topology-computed probabilities. These are structural properties of the process, not stochastic parameters to be fitted.

7. **No retries observed**: 9 failures lead to case termination in the data. Per modeling context, model as retry-on-same-resource with delay. Extract failure probabilities but not retry delays (use planned duration as retry delay estimate).

8. **Concurrent activities**: 4 concurrent pairs identified. Extract durations for each activity independently; concurrency is handled in the simulation model structure, not in duration extraction.

## 9. Execution Order for Phase 4

1. **durations-processing-times-agent**: Extract actual and planned durations per activity-resource combo
2. **inter-arrival-times-agent**: Extract arrival times, identify bursts, compute IATs
3. **quantities-quality-agent**: Extract failure counts, success/failure outcomes, early exit parameters
4. **distribution-fitting-agent**: Fit distributions to all extracted durations and IATs, apply pooling for low-sample combos
