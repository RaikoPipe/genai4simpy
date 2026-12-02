# Inter-Arrival Times Report

## 1. Overview

This report characterizes the arrival (release) process for the Fischertechnik Lab C manufacturing system. All 37 workpieces enter through a single entry point (`/hbw/unload` on resource `hbw_2`). The arrival process exhibits a clear **two-regime bursty pattern**: cases arrive in tight bursts separated by long idle gaps.

## 2. Global Inter-Arrival Time Statistics

| Statistic | Value |
|---|---|
| Cases observed | 37 |
| Observation window | 4656.44 s (~77.6 min) |
| Mean IAT | 129.35 s |
| Std dev | 264.36 s |
| Coefficient of variation (CV) | 2.04 |
| Median IAT | 1.64 s |
| Min IAT | 0.51 s |
| Max IAT | 989.28 s |

The high CV (2.04) and the large gap between median (1.64 s) and mean (129.35 s) indicate a **bimodal distribution** — a mixture of short intra-burst spacings and long inter-burst gaps. A single renewal process would be a poor fit.

## 3. Two-Regime Decomposition

The IAT distribution was decomposed into two regimes using a threshold of **23.26 s** (automatically determined via log-separation analysis).

### 3.1 Intra-Burst IATs (within a burst)

| Statistic | Value |
|---|---|
| Count | 25 IATs |
| Mean | 1.97 s |
| Std dev | 3.11 s |
| CV | 1.57 |
| Median | 1.08 s |
| Range | 0.51 – 16.25 s |

Cases within a burst arrive roughly 1–2 seconds apart. The distribution is right-skewed (CV = 1.57) due to a few longer spacings within bursts.

### 3.2 Inter-Burst Gaps (between bursts)

| Statistic | Value |
|---|---|
| Count | 11 gaps |
| Mean | 418.83 s (~6.98 min) |
| Std dev | 334.42 s |
| CV | 0.80 |
| Median | 416.82 s |
| Range | 33.30 – 989.28 s |

Gaps between bursts average ~7 minutes, with moderate variability (CV = 0.80). The gap-to-burst ratio is **212:1**, confirming a strong separation between the two regimes.

### 3.3 Burst Size Distribution

| Statistic | Value |
|---|---|
| Number of bursts | 12 |
| Mean burst size | 3.08 cases |
| Observed sizes | 1, 2, 3, 5, 9 |

**Burst size distribution (categorical):**

| Size | Probability |
|---|---|
| 1 | 0.333 |
| 2 | 0.250 |
| 3 | 0.083 |
| 5 | 0.250 |
| 9 | 0.083 |

Most bursts contain 1 or 2 cases (58.3% combined), but larger bursts of 5 or 9 cases do occur (33.3% combined).

## 4. Chosen Arrival Model

**Model: `two_regime_bursts`**

**Rationale:**
- The regime decomposition identifies `two_regime` with a log-separation of 0.888 and a gap-to-burst ratio of 212:1.
- The control policy confirms `release_rule: "open (bursty releases)"` — no WIP cap governs arrivals.
- A single renewal process would require fitting a heavy-tailed distribution to a bimodal IAT, which would not capture the operational reality of batch releases.

**Model components:**

1. **Burst size**: Categorical distribution over {1, 2, 3, 5, 9} with probabilities from observed frequencies (n=12 bursts).
2. **Intra-burst IAT**: Empirical quantile distribution (n=25 observations), mean 1.97 s.
3. **Inter-burst gap**: Empirical quantile distribution (n=11 observations), mean 418.83 s.

**Simulation logic:**
1. Sample a burst size k from the categorical distribution.
2. Generate k cases with inter-arrival times drawn from the intra-burst IAT distribution.
3. After the burst, wait for a gap drawn from the inter-burst gap distribution.
4. Repeat.

## 5. Variant Assignment

After arrival, each case is assigned to one of 9 process models (variants) according to the observed variant mix:

| Variant | Probability |
|---|---|
| WF_1106 | 0.162 |
| WF_102 | 0.135 |
| WF_103 | 0.135 |
| WF_101 | 0.108 |
| WF_105 | 0.108 |
| WF_1107 | 0.108 |
| WF_104 | 0.081 |
| WF_108 | 0.081 |
| WF_109 | 0.081 |

## 6. Data Quality Notes

- **No censored cases excluded**: The `initial_state` reports `wip_at_start: 0` and no cases in progress at the window start, so no left-censored cases needed exclusion.
- **All 37 cases included**: Every case has a valid `/hbw/unload` start timestamp.
- **Low sample size**: Only 12 bursts and 11 gaps were observed. The empirical quantile distributions should be treated as best estimates; additional data collection would improve confidence.
