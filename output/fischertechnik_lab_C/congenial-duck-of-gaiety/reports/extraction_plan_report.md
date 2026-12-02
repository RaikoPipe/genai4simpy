# Extraction Plan Report — Fischertechnik Lab C

## 1. Scope

Extract stochastic parameters from the event log (37 cases, 379 activity instances, 9 variants, 21 activities, ~91 min observation window) to calibrate a discrete-event simulation digital twin of actual observed behavior.

## 2. Parameters to Extract

| Parameter | Source Columns | Grouping | Notes |
|---|---|---|---|
| **Service times** (processing duration) | `time:timestamp` at `start` and `complete` transitions | Per activity | Actual processing time = complete timestamp − start timestamp |
| **Inter-arrival times** | `time:timestamp` at `start` of `/hbw/unload` (first activity) | Global (single arrival stream) | Bursty process: extract burst size, gap IAT, burst IAT |
| **Variant mix** | `process_model_id` at case level | Per variant | Observed proportions from all 37 cases |
| **Rework probability** | Cases entering second cycle after `/hw/human_review` | Per variant (WF_104) | Probabilistic branch after human review |

**Not extracted:** Quantities/quality metrics — no batch size or quality columns exist in the data. Failure rate (1.3%, 5/379) is noted but not modeled as a separate parameter.

## 3. Sub-Agent Deployment

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| `durations-processing-times-agent` | ✅ YES | Extract service times per activity from start→complete timestamps |
| `inter-arrival-times-agent` | ✅ YES | Extract bursty arrival process (burst size, gap IAT, burst IAT) |
| `quantities-quality-agent` | ❌ NO | No quantity or quality columns in the dataset |
| `distribution-fitting-agent` | ✅ YES | Fit distributions to all extracted service times and inter-arrival times |

## 4. Grouping Strategy

### 4.1 Service Times: Per Activity (Not Per Activity × Resource)

Resources are **deterministically assigned** per activity per variant (e.g., `/ov/burn` always uses `ov_1` for Track 1 variants and `ov_2` for Track 2 variants). There is no resource-specific behavioral variation within an activity type. Therefore, service times are grouped **by activity name only**.

**Exception — `/vgr/pick_up_and_transport`:** This activity uses both `vgr_1` (output-side) and `vgr_2` (input-side) depending on variant. However, the assignment is deterministic per variant, and the transport task is functionally identical. Group by activity only.

**Exception — `/ov/burn`:** Uses both `ov_1` and `ov_2` depending on variant. Group by activity only. Use **actual observed mean (~31s)**, not the planned operation time (222s), because we are building a digital twin of actual behavior.

### 4.2 Inter-Arrival Times: Single Global Process

All variants enter through a single arrival point (`/hbw/unload`). The arrival process is **bursty**:
- Mean burst size: ~3.1 cases
- Mean gap between bursts: ~419 s
- Mean IAT within burst: ~2.0 s

Extract three distributions: (1) burst size, (2) gap IAT (between bursts), (3) burst IAT (within bursts).

Variant proportions are applied downstream as a categorical split after arrival.

## 5. Cases and Observations to Exclude

| Exclusion | Reason | Count |
|---|---|---|
| `/hbw/unload` 0.03s duration | Data error (outlier) | 1 observation |
| 5 failure instances | Exclude from duration estimation (1.3% failure rate) | 5 observations |
| Right-censored cases | None — all cases either complete or early-exit within the window | 0 |

**Early exit cases (24 of 37):** NOT excluded. These represent real process behavior (scrap, abandonment, rework loops). Their completed activity instances have valid durations and are included in service time estimation.

**WF_104 (0 complete cases):** All 3 cases are in rework loops. Their activity durations are valid and included. The rework loop is modeled as a probabilistic branch after `/hw/human_review`.

## 6. Distribution Fitting Plan

| Parameter | Candidate Distributions | Notes |
|---|---|---|
| Service times (per activity) | Exponential, Lognormal, Gamma, Weibull | Small sample sizes per activity (3–15 observations); use AIC/BIC for selection |
| Burst size | Poisson, Geometric | Discrete distribution; mean ~3.1 |
| Gap IAT (between bursts) | Exponential, Lognormal, Gamma | Continuous; mean ~419 s |
| Burst IAT (within bursts) | Exponential, Uniform | Continuous; mean ~2.0 s |
| Variant mix | Categorical (empirical) | 9 categories; use observed proportions directly |

**Small sample caveat:** Many activities have fewer than 10 observations. Where sample size is very small (<5), consider pooling across similar activities or using the planned operation time as a prior.

## 7. Special Handling

### 7.1 `/ov/burn` Duration
- **Planned operation time:** 222 s
- **Actual observed mean:** ~31 s
- **Decision:** Use actual observed mean. The planned time is a target; the actual behavior reflects the real process. This is a digital twin of actual behavior, not a normative model.

### 7.2 WF_104 Rework Loop
- No complete cases in the observation window
- Cases enter a second production cycle after failing `/hw/human_review`
- Model as a probabilistic branch: after `/hw/human_review`, a case either proceeds to output (pass) or re-enters processing (fail → rework)
- Rework probability estimated from observed failure rate at human review

### 7.3 `/hbw/unload` 0.03s Outlier
- One observation has a duration of 0.03s, which is a data error
- Exclude this single observation from service time estimation for `/hbw/unload`

### 7.4 Intra-Case Concurrency
- 4 overlapping step pairs identified (e.g., `/hbw/store_empty_bucket` → `/ov/burn`)
- 81.1% of cases exhibit at least one overlap
- These are pipelining behaviors, not errors. Service times are extracted from start→complete timestamps, which correctly capture the actual processing duration regardless of overlaps.

### 7.5 HBW Priority Queue
- HBW uses priority dispatching (case_age / activity priority), not FIFO
- Priority order: `/hbw/store_empty_bucket` > `/hbw/store` > `/hbw/get_empty_bucket` > `/hbw/unload`
- This affects waiting times but not service times. Service time extraction is unaffected.

## 8. Extraction Order

1. **Service times** (`durations-processing-times-agent`): Extract per-activity durations from start→complete timestamps, excluding the `/hbw/unload` 0.03s outlier and 5 failure instances.
2. **Inter-arrival times** (`inter-arrival-times-agent`): Extract burst parameters from `/hbw/unload` start timestamps.
3. **Distribution fitting** (`distribution-fitting-agent`): Fit distributions to all extracted parameters. Use AIC/BIC for model selection. Flag activities with very small samples (<5 observations).

## 9. Expected Outputs

| Output | Format |
|---|---|
| Service time estimates | Per activity: mean, std, fitted distribution, sample size |
| Arrival process parameters | Burst size distribution, gap IAT distribution, burst IAT distribution |
| Variant mix | Categorical probabilities for 9 variants |
| Rework probability | Probability of rework after `/hw/human_review` (WF_104) |
| Distribution fit report | AIC/BIC comparison, selected distribution per parameter |
