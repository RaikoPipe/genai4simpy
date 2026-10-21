# Extraction Plan Report — Fischertechnik Lab A (vagabond-turaco-of-action)

## 1. Objective

Extract stochastic parameters to populate the missing `activities` and `arrivals` sections of `simulation_spec.json`. Specifically:
- **Service times** per activity (for `activities`)
- **Inter-arrival process** parameters (for `arrivals`)
- **Failure probabilities** per activity (for `activities`)

## 2. Data Availability

| Parameter | Source Columns | Available? | Notes |
|---|---|---|---|
| Service time | `time:timestamp` (start row) + `operation_end_time` (start row) | Yes | 184 successful instances |
| Inter-arrival time | `time:timestamp` on `scheduled` rows (first activity per case) | Yes | 18 case arrivals |
| Quantities | — | No | No quantity columns in log |
| Quality metrics | — | No | Only binary success/failure via `lifecycle:state` |
| Failure outcomes | `lifecycle:state` = "failure" | Yes | 8 failures (4.2%) |

## 3. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| **durations-processing-times-agent** | **YES** | Extract service times from 184 successful activity instances; compute per-activity statistics |
| **inter-arrival-times-agent** | **YES** | Extract case arrival times, decompose burst/gap structure (7 bursts, mean size 2.57, mean gap 377 s) |
| **quantities-quality-agent** | **NO** | No quantity or quality columns exist in the event log; all workpieces are single units |
| **distribution-fitting-agent** | **YES** | Fit distributions to service times (per activity) and inter-arrival times (burst IATs + gap IATs) |

## 4. Service Time Extraction Plan

### 4.1 Grouping Strategy

**Group by: activity name only** (not activity × resource).

**Rationale:**
- The routing table already maps each activity occurrence to a specific resource (e.g., `/ov/burn` → `ov_1` in WF_101, `ov_2` in WF_104).
- With only 192 instances across 20 activities (~10 per activity on average), splitting further by resource would yield too few samples for reliable estimation.
- Resource-specific service time differences are expected to be small for identical machine types (e.g., `ov_1` vs `ov_2`).

### 4.2 Calculation

For each activity instance with `lifecycle:state` = "success":
```
service_time = operation_end_time − time:timestamp  (both from the `start` lifecycle row)
```

### 4.3 Exclusions

| Category | Count | Action |
|---|---|---|
| Failed instances (lifecycle:state = "failure") | 8 | **Exclude** from service time estimation — these are precondition/auth failures, not processing time observations |
| Right-censored cases (WF_104_21, WF_108_18, WF_109_16) | 3 cases | **Exclude** — already marked in `initial_state.excluded_from_estimation`; their activity instances may be truncated |
| Retried instances | Subset of 8 failures | **Exclude** — retries are new instances; only count the successful attempt |

### 4.4 Expected Output

Per-activity summary statistics (mean, std, min, max, n) for all 20 distinct activities, using only the 184 successful, non-censored instances.

## 5. Inter-Arrival Time Extraction Plan

### 5.1 Data Source

Case arrival times = `time:timestamp` on the `scheduled` row of the first activity (`/hbw/unload` or equivalent entry point) for each case.

### 5.2 Decomposition Strategy

The topology identified **bursty arrivals** (7 bursts, mean burst size 2.57, mean burst IAT 1.59 s, mean gap IAT 377.46 s). Extract two distributions:

1. **Burst inter-arrival times**: IATs between consecutive arrivals within the same burst (expected: short, ~1.6 s)
2. **Gap inter-arrival times**: IATs between the last arrival of one burst and the first arrival of the next burst (expected: long, ~377 s)

**Burst detection:** Use a threshold-based approach. An IAT > threshold (e.g., 60 s, well between burst IAT ~1.6 s and gap IAT ~377 s) marks a new burst.

### 5.3 Exclusions

| Category | Action |
|---|---|
| Right-censored cases (WF_104_21, WF_108_18, WF_109_16) | **Include** in arrival estimation — they represent genuine arrivals, even if their processing was truncated |
| All 18 cases | Use for arrival pattern estimation |

### 5.4 Expected Output

- Burst IAT distribution parameters (n ≈ small, given 7 bursts × ~1.57 internal gaps)
- Gap IAT distribution parameters (n = 6 gaps between 7 bursts)
- Burst size distribution (mean 2.57, range likely 1–4)

## 6. Failure Probability Extraction

### 6.1 Approach

Compute empirical failure rates per activity from the 192 total instances (including failures):
```
failure_rate(activity) = count(failure) / count(total instances)
```

### 6.2 Expected Output

Per-activity failure probability. With only 8 failures across 20 activities, most activities will have 0 observed failures. Report empirical rates with a note on low sample size.

## 7. Distribution Fitting Plan

### 7.1 Service Times (per activity)

- **Candidate distributions:** Exponential, Lognormal, Gamma, Weibull
- **Selection criterion:** AIC/BIC + visual Q-Q check
- **Sample size caveat:** Many activities have n < 15; prefer simpler distributions (Exponential, Lognormal) over complex ones
- **Fallback:** If n < 5 for an activity, use the mean as a deterministic value with a note

### 7.2 Inter-Arrival Times

- **Burst IATs:** Fit to Exponential or Deterministic (very small n)
- **Gap IATs:** Fit to Exponential or Lognormal (n = 6)
- **Burst sizes:** Report as empirical distribution (discrete)

### 7.3 Failure Probabilities

- No distribution fitting needed — report as empirical Bernoulli probabilities per activity

## 8. Execution Order for Phase 4

| Step | Agent | Input | Output |
|---|---|---|---|
| 1 | durations-processing-times-agent | Cleaned event log (184 successful instances) | Per-activity service time samples |
| 2 | inter-arrival-times-agent | Case arrival timestamps (18 cases) | Burst IATs, gap IATs, burst sizes |
| 3 | distribution-fitting-agent | Service time samples + IAT samples | Fitted distribution parameters for `activities` and `arrivals` spec sections |

## 9. Risk and Confidence Notes

| Risk | Mitigation |
|---|---|
| Small sample sizes (n < 15 per activity) | Use simple distributions; report confidence intervals; flag low-confidence estimates |
| Burst detection threshold sensitivity | Validate with multiple thresholds (30 s, 60 s, 120 s); the large gap between burst IAT (~1.6 s) and gap IAT (~377 s) makes this robust |
| 67% early exit rate | Early exits are genuine process behavior (scrap/rejection), not data issues — model as early exit probabilities in routing |
| Only 3 complete cases for routing validation | Accept partial routings for incomplete variants; flag as low confidence in spec |
