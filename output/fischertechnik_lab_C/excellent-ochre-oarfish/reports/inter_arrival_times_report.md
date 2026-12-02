# Inter-Arrival Times Report — Fischertechnik Lab C

## 1. Overview

This report documents the inter-arrival time extraction for the arrival (release) process into the Fischertechnik Lab C manufacturing system. Cases arrive into the system via `/hbw/unload` (the first activity), followed by variant assignment.

- **Total cases observed**: 37
- **Observation window span**: 4656.44 s (~77.6 min)
- **Initial WIP at t₀**: 0 (no cases in progress)
- **Censored cases excluded**: None (all 37 cases start within the observation window)

## 2. Overall Inter-Arrival Time Statistics

All 36 inter-arrival times (no gaps removed):

| Statistic | Value |
|---|---|
| N (inter-arrival times) | 36 |
| Mean | 129.35 s |
| Std Dev | 264.36 s |
| CV (Coefficient of Variation) | 2.04 |
| Min | 0.51 s |
| Median | 1.64 s |
| Max | 989.28 s |
| Zero IATs | 0 |

The high CV (2.04) and large spread between min (0.51 s) and max (989.28 s) indicate a **bimodal arrival process**: short inter-arrival times within bursts and long gaps between bursts.

## 3. Regime Decomposition (Burst Detection)

The arrival process was decomposed into two regimes using a threshold of **23.26 s** (IATs below this threshold are classified as intra-burst; above as inter-burst gaps).

### 3.1 Regime Classification

| Metric | Value |
|---|---|
| Regime type | **two_regime** |
| Log separation | 0.888 |
| Gap-to-burst ratio | 212.2× |
| Threshold | 23.26 s |

### 3.2 Intra-Burst IAT (Within-Burst)

| Statistic | Value |
|---|---|
| N | 25 |
| Mean | 1.97 s |
| Std Dev | 3.11 s |
| CV | 1.57 |
| Min | 0.51 s |
| Median | 1.08 s |
| Max | 16.25 s |

### 3.3 Inter-Burst Gap (Between Bursts)

| Statistic | Value |
|---|---|
| N | 11 |
| Mean | 418.83 s |
| Std Dev | 334.42 s |
| CV | 0.80 |
| Min | 33.30 s |
| Median | 416.82 s |
| Max | 989.28 s |

### 3.4 Burst Size Distribution

| Statistic | Value |
|---|---|
| N bursts | 12 |
| Mean burst size | 3.08 cases |
| Burst sizes observed | [9, 1, 5, 5, 2, 2, 2, 1, 1, 5, 1, 3] |

**Burst size distribution (categorical):**

| Burst Size | Probability |
|---|---|
| 1 | 0.3333 |
| 2 | 0.2500 |
| 3 | 0.0833 |
| 5 | 0.2500 |
| 9 | 0.0833 |

## 4. Chosen Arrival Model

**Model: `two_regime_bursts`**

### Rationale

1. **Clear bimodal structure**: The CV of 2.04 and the 212× gap-to-burst ratio confirm two distinct regimes.
2. **Log separation of 0.888**: Indicates well-separated intra-burst and inter-burst distributions.
3. **12 distinct bursts** with sizes ranging from 1 to 9 cases.
4. **Release rule**: "open (bursty releases)" — no WIP cap controlling arrivals.

### Model Components

The arrival process is modeled as:
1. **Burst size**: Categorical distribution over {1, 2, 3, 5, 9} with probabilities [0.3333, 0.25, 0.0833, 0.25, 0.0833].
2. **Intra-burst IAT**: Empirical quantile distribution (n=25, mean=1.97 s).
3. **Inter-burst gap**: Empirical quantile distribution (n=11, mean=418.83 s).

### Variant Assignment (Post-Arrival)

After each case arrives, it is assigned a variant according to the observed proportions from all 37 cases:

| Variant | Count | Proportion |
|---|---|---|
| WF_1106 | 6 | 16.2% |
| WF_102 | 5 | 13.5% |
| WF_103 | 5 | 13.5% |
| WF_101 | 4 | 10.8% |
| WF_105 | 4 | 10.8% |
| WF_1107 | 4 | 10.8% |
| WF_104 | 3 | 8.1% |
| WF_108 | 3 | 8.1% |
| WF_109 | 3 | 8.1% |

## 5. Simulation Spec

The `arrivals` section of the simulation spec has been written with:
- **Model**: `two_regime_bursts`
- **Burst size**: Categorical distribution (n=12 bursts)
- **Intra-burst IAT**: Empirical quantiles (n=25 observations)
- **Inter-burst gap**: Empirical quantiles (n=11 observations)

All distributions use empirical quantiles to preserve the observed variability without parametric assumptions. The distribution-fitting agent may later fit parametric distributions if desired.

## 6. Notes

- No censored cases were excluded; all 37 cases started within the observation window.
- The overall mean IAT (129.35 s) mixes both regimes and should **not** be used directly for modeling — use the two-regime decomposition instead.
- The largest burst (size 9) and the longest gap (989.28 s) are genuine observations and are retained in the empirical distributions.
