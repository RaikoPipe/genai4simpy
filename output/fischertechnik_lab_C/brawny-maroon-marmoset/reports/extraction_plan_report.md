# Extraction Plan Report

## 1. Sub-Agent Deployment

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| **durations-processing-times-agent** | ✅ YES | Service times computable from `operation_end_time` − `time:timestamp` (start row). 21 distinct activities across 15 resources. Need per-activity distributions plus failure probabilities (5/379 = 1.3%). |
| **inter-arrival-times-agent** | ✅ YES | Bursty release process: ~3 cases per burst, ~419 s between bursts, ~2 s within bursts. Requires two-regime extraction (gap IAT, burst IAT, burst size). |
| **quantities-quality-agent** | ❌ NO | No quantity or quality columns in the event log. Each case = 1 workpiece. No defect/rework metrics beyond `lifecycle:state` (success/failure), which is handled by durations agent. |
| **distribution-fitting-agent** | ✅ YES | Required to review and finalize all fitted distributions: service times (21 activities), inter-arrival times (3 components), failure probabilities (per activity). |

---

## 2. Service Time Extraction (durations-processing-times-agent)

### 2.1 Definition

**Service time** = `operation_end_time` − `time:timestamp` (on the `start` lifecycle row).

This measures the actual processing duration on the resource, excluding queue waiting time.

### 2.2 Grouping Strategy

Group **by activity name**, with one exception:

| Grouping | Activities | Rationale |
|---|---|---|
| **Activity name** | 20 of 21 activities | Each activity maps to a single resource (e.g., `/ov/burn` → `ov_1` or `ov_2` depending on variant, but service characteristics are similar within the activity). |
| **Activity × resource** | `/vgr/pick_up_and_transport` | This activity runs on **both** `vgr_1` (finishing transport, Floor 1) and `vgr_2` (initial transport, Floor 2). These are physically different robots with potentially different cycle times. Extract separately as `/vgr/pick_up_and_transport@vgr_1` and `/vgr/pick_up_and_transport@vgr_2`. |

### 2.3 Failure Handling

- **5 failed instances** (1.3%): `lifecycle:state = "failure"`, codes 418 (precondition) and 401 (unauthorized).
- **Exclude failed instances** from service time estimation (their `operation_end_time` may not reflect true processing duration).
- **Extract failure probability** per activity: count failures / total attempts for each activity. With only 5 failures across 379 instances, many activities will have 0 observed failures. Report per-activity failure counts and overall failure rate.
- **Retries** appear as new activity instances (new `identifier:id`). Include retries in service time estimation (they represent valid processing attempts).

### 2.4 Censored Cases

- **24 early-exit cases**: These cases stop mid-process without reaching `/hbw/store`. They are **NOT** right-censored by the observation window — they represent real process exits (scrap, abandonment, or failures).
- **Include all completed activity instances** from early-exit cases in service time estimation. The activities they did complete have valid service times.
- **No right-censoring**: 0 cases cut by window end. No left-censoring: 0 cases started before window.

### 2.5 Sample Size Concerns

With 37 cases and 9 variants, some activities have very few observations:
- Common activities (e.g., `/hbw/unload`, `/vgr/pick_up_and_transport`): 30–37 observations
- Variant-specific activities (e.g., `/pm/punch_recesses`, `/pm/punch_ribbing`, `/pm/punch_gill`): 2–4 observations
- For low-count activities, the distribution-fitting agent should consider pooling with similar activities or using parametric defaults (e.g., exponential) with caution.

---

## 3. Arrival Process Extraction (inter-arrival-times-agent)

### 3.1 Process Structure

Cases arrive in **bursts** (not steady stream). Model as a **three-parameter process**:

| Parameter | Description | Estimated Value |
|---|---|---|
| **Gap IAT** | Time between burst starts | ~419 s (exponential or deterministic) |
| **Burst size** | Cases per burst | Mean ~3.08 (range 1–9; geometric or Poisson) |
| **Burst IAT** | Time between cases within a burst | ~2.0 s (exponential or deterministic) |

### 3.2 Extraction Method

1. Identify **case release times**: `time:timestamp` of the `scheduled` row for the first activity (`/hbw/unload`) of each case.
2. Sort release times and detect **burst boundaries**: gaps > threshold (e.g., >60 s) separate bursts.
3. Extract:
   - **Gap IATs**: time between last case of burst N and first case of burst N+1
   - **Burst sizes**: count of cases per burst
   - **Burst IATs**: time between consecutive cases within the same burst
4. Fit distributions to each component.

### 3.3 Data Availability

- 37 cases, 12 observed bursts
- Gap IATs: 11 observations (between 12 bursts)
- Burst sizes: 12 observations
- Burst IATs: ~25 observations (sum of burst sizes minus 12)

Small sample sizes require careful distribution selection. The distribution-fitting agent should prioritize simplicity (e.g., deterministic burst size = 3, exponential gaps) over complex fits.

---

## 4. Distribution Fitting (distribution-fitting-agent)

### 4.1 Scope

Review and finalize distributions for:

| Parameter | Count | Notes |
|---|---|---|
| **Service times** | 21 groups (20 activities + 1 split) | Range: 2–37 observations per group |
| **Gap IAT** | 1 group | 11 observations |
| **Burst size** | 1 group | 12 observations |
| **Burst IAT** | 1 group | ~25 observations |
| **Failure probabilities** | 21 activities | 5 total failures; most activities have 0 |

### 4.2 Recommendations

- **Service times**: Try exponential, lognormal, and gamma. Prefer the simplest distribution that passes goodness-of-fit (KS test, α = 0.05). For very low counts (<5), default to exponential with mean = sample mean.
- **Gap IAT**: Try exponential and deterministic (constant). The ~419 s gap may be operator-driven (batch release).
- **Burst size**: Try geometric and Poisson. Mean ~3 suggests a small discrete distribution.
- **Burst IAT**: Try exponential and deterministic. ~2 s suggests near-instantaneous batch release.
- **Failure probabilities**: Report as empirical proportions. With 5/379 overall, most per-activity rates will be 0 or very high variance. Consider a pooled failure rate across all activities.

---

## 5. Summary of Extraction Tasks

| Task | Sub-Agent | Input | Output |
|---|---|---|---|
| Service times per activity | durations | `operation_end_time`, `time:timestamp` (start rows), `lifecycle:state` | 21 service time distributions + failure counts |
| Arrival process | inter-arrival | `time:timestamp` (scheduled rows of `/hbw/unload`) | Gap IAT, burst size, burst IAT distributions |
| Distribution review | distribution-fitting | All extracted samples | Finalized distribution family + parameters for simulation |

---

## 6. Exclusions and Edge Cases

| Item | Decision | Reason |
|---|---|---|
| Failed instances (5) | Exclude from service times; include in failure counts | `operation_end_time` unreliable for failures |
| Early-exit cases (24) | Include completed activities | Valid service times for activities that ran |
| Retries | Include in service times | New `identifier:id` = valid processing attempt |
| `/vgr/pick_up_and_transport` | Split by resource (vgr_1 vs vgr_2) | Different physical robots, different process phases |
| WF_104 (0 complete cases) | Include partial activity data | 3 cases with partial routes contribute valid service times |
| `planned_operation_time` | Do not use for fitting | Nominal values; use observed service times only |
