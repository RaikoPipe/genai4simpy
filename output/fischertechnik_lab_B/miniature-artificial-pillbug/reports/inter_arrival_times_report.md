# Inter-Arrival Times Report — Fischertechnik Lab B (Miniature Artificial Pillbug)

## 1. Overview

This report documents the extraction of inter-arrival times (IATs) for the case release process. Case release is defined as the earliest `time:timestamp` per `case` (i.e., the `/hbw/unload` start time).

| Metric | Value |
|---|---|
| Total cases released | 38 |
| Observation window | 5,189.4 s (~86.5 min) |
| Mean IAT (all) | 140.25 s |
| Std IAT (all) | 280.42 s |
| CV (all) | 1.999 |
| Median IAT | 3.19 s |
| Min IAT | 0.56 s |
| Max IAT | 1,336.65 s |

The very high coefficient of variation (CV ≈ 2.0) and the large gap between the median (3.19 s) and the mean (140.25 s) indicate a **bimodal arrival process**: short within-burst intervals mixed with long between-burst gaps.

---

## 2. Regime Decomposition

The `extract_inter_arrival_times` tool automatically decomposed the IATs into two regimes using a threshold of **17.85 s** (log-separation = 0.882, gap-to-burst ratio = 161.5×).

### 2.1 Within-Burst IATs (Intra-Burst)

| Statistic | Value |
|---|---|
| Count | 24 IATs |
| Mean | 2.44 s |
| Std | 2.38 s |
| CV | 0.975 |
| Median | 1.44 s |
| Min | 0.56 s |
| Max | 9.87 s |

Within-burst IATs represent the short delays between consecutive cases released in the same burst. These are modeled using **empirical quantiles** (n=24).

### 2.2 Between-Burst Gaps (Inter-Burst)

| Statistic | Value |
|---|---|
| Count | 13 gaps |
| Mean | 394.67 s (~6.6 min) |
| Std | 357.47 s |
| CV | 0.906 |
| Median | 294.14 s (~4.9 min) |
| Min | 32.27 s |
| Max | 1,336.65 s (~22.3 min) |

Between-burst gaps represent the idle periods between bursts of case releases. These are modeled using **empirical quantiles** (n=13).

### 2.3 Burst Size Distribution

| Statistic | Value |
|---|---|
| Number of bursts | 14 |
| Mean burst size | 2.71 cases |
| Burst sizes observed | [4, 9, 4, 5, 1, 1, 1, 1, 6, 1, 1, 1, 2, 1] |

The burst size is modeled as a **categorical distribution**:

| Burst Size | Probability |
|---|---|
| 1 | 0.5714 |
| 2 | 0.0714 |
| 4 | 0.1429 |
| 5 | 0.0714 |
| 6 | 0.0714 |
| 9 | 0.0714 |

Note: 8 of 14 bursts (57%) are single-case bursts. The largest burst contained 9 cases.

---

## 3. Chosen Arrival Model

**Model: `two_regime_bursts`**

### Rationale

1. **Two-regime decomposition confirmed**: The tool identified a clear separation between intra-burst IATs (mean 2.44 s) and inter-burst gaps (mean 394.67 s), with a gap-to-burst ratio of 161.5× and log-separation of 0.882.

2. **High CV of overall IAT**: CV ≈ 2.0 is far above the CV = 1.0 expected for a simple Poisson/renewal process, confirming the bimodal nature.

3. **Open bursty release rule**: The `control_policies.release_rule` is "open (bursty releases)" — no WIP cap controls arrivals.

4. **Not completion-triggered**: Only 2.6% of releases occur within 5 s of a completion, ruling out a completion-triggered release mechanism.

### Model Structure

The simulation arrival process generates cases in two phases:

1. **Burst generation**: After an inter-burst gap (sampled from `inter_burst_gap` empirical quantiles), a burst of `burst_size` cases is released.
2. **Within-burst spacing**: Cases within a burst are spaced by intra-burst IATs (sampled from `intra_burst_iat` empirical quantiles).

### Distribution Choice: Empirical Quantiles

Both `intra_burst_iat` and `inter_burst_gap` use **empirical quantiles** rather than parametric fits because:

- **Small sample sizes**: Only 24 intra-burst IATs and 13 inter-burst gaps. Parametric fits would have high uncertainty.
- **Heavy-tailed gap distribution**: The inter-burst gap CV of 0.906 with a range from 32 s to 1,337 s suggests a heavy-tailed distribution that is difficult to fit parametrically with n=13.
- **Robustness**: Empirical quantiles preserve the observed variability without distributional assumptions.

---

## 4. Variant Mix

The empirical variant mix from the 38 released cases:

| Variant | Count | Probability |
|---|---|---|
| WF_101 | 6 | 0.158 |
| WF_102 | 5 | 0.132 |
| WF_103 | 5 | 0.132 |
| WF_104 | 5 | 0.132 |
| WF_105 | 4 | 0.105 |
| WF_108 | 3 | 0.079 |
| WF_109 | 4 | 0.105 |
| WF_1106 | 4 | 0.105 |
| WF_1107 | 2 | 0.053 |
| **Total** | **38** | **1.000** |

---

## 5. Spec Section Written

The `arrivals` section of the simulation spec has been written with:

- **Model**: `two_regime_bursts`
- **burst_size**: Categorical distribution over {1, 2, 4, 5, 6, 9} with probabilities from 14 observed bursts
- **intra_burst_iat**: Empirical quantiles from 24 within-burst IATs (mean 2.44 s)
- **inter_burst_gap**: Empirical quantiles from 13 between-burst gaps (mean 394.67 s)

All parameters sourced from `extract_inter_arrival_times` tool output. No observed case IDs or timestamps are used as model inputs.
