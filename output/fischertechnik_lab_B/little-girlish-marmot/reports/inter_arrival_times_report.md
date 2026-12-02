# Inter-Arrival Times Report — Fischertechnik Lab B

## 1. Data Summary

| Property | Value |
|---|---|
| Cases used | 38 (all cases, including 3 failure-only cases) |
| Inter-arrival times | 37 |
| Observation span | 5,189.38 s (~86.5 min) |
| Arrival definition | Timestamp of first `scheduled` transition for `/hbw/unload` per case |
| Censored cases excluded | None (initial WIP = 0) |

## 2. Overall Inter-Arrival Time Statistics (No Gaps Removed)

| Statistic | Value |
|---|---|
| Mean | 140.25 s |
| Std Dev | 280.42 s |
| CV | 1.999 |
| Median | 3.19 s |
| Min | 0.56 s |
| Max | 1,336.65 s |
| Zero IATs | 0 |

The very high CV (≈2.0) and the large gap between median (3.19 s) and mean (140.25 s) indicate a **strongly bimodal** arrival process: many short inter-arrival times (within bursts) mixed with long gaps (between bursts).

## 3. Regime Decomposition (Two-Regime Burst Model)

The `extract_inter_arrival_times` tool identified a **two_regime** decomposition with threshold = 17.85 s.

### 3.1 Intra-Burst IATs (24 observations)

| Statistic | Value |
|---|---|
| Mean | 2.44 s |
| Std Dev | 2.38 s |
| CV | 0.975 |
| Median | 1.44 s |
| Min | 0.56 s |
| Max | 9.87 s |

Within bursts, cases arrive rapidly, typically within 1-3 seconds of each other. The CV ≈ 1.0 is consistent with an approximately exponential distribution.

### 3.2 Inter-Burst Gaps (13 observations)

| Statistic | Value |
|---|---|
| Mean | 394.67 s |
| Std Dev | 357.47 s |
| CV | 0.906 |
| Median | 294.14 s |
| Min | 32.27 s |
| Max | 1,336.65 s |

Gaps between bursts range from ~32 s to ~22 min. The CV ≈ 0.9 is also consistent with an approximately exponential distribution.

### 3.3 Burst Size Distribution (14 bursts)

| Burst Size | Probability |
|---|---|
| 1 | 0.5714 (8 bursts) |
| 2 | 0.0714 (1 burst) |
| 4 | 0.1429 (2 bursts) |
| 5 | 0.0714 (1 burst) |
| 6 | 0.0714 (1 burst) |
| 9 | 0.0714 (1 burst) |

- **Mean burst size**: 2.71 cases per burst
- **Burst sizes observed**: [4, 9, 4, 5, 1, 1, 1, 1, 6, 1, 1, 1, 2, 1]
- **Single-case bursts**: 8 of 14 (57%)

### 3.4 Regime Separation Quality

| Metric | Value |
|---|---|
| Threshold | 17.85 s |
| Log separation | 0.882 |
| Gap-to-burst ratio | 161.5 |

The large gap-to-burst ratio (161.5×) confirms a clear separation between the two regimes.

## 4. Chosen Arrival Model

**Model: `two_regime_bursts`**

### Rationale

1. **CV ≈ 2.0** on the full IAT distribution is far too high for a simple renewal process (exponential CV = 1.0).
2. **Clear bimodality**: median (3.19 s) is 44× smaller than the mean (140.25 s), indicating two distinct time scales.
3. **Two-regime decomposition** yields well-separated regimes with CVs near 1.0 for each (intra-burst: 0.975, inter-burst: 0.906).
4. **Release rule is "open (bursty releases)"** — no WIP cap controls arrivals.
5. **Gap-to-burst ratio of 161.5** provides strong separation between regimes.

### Model Structure

```
Arrival Process:
  1. Wait for inter-burst gap ~ Exp(λ_gap) where E[gap] = 394.67 s
  2. Generate burst of K cases, where K ~ Categorical({1,2,4,5,6,9}, {0.57, 0.07, 0.14, 0.07, 0.07, 0.07})
  3. Space cases within burst by intra-burst IAT ~ Exp(λ_burst) where E[IAT] = 2.44 s
  4. Repeat from step 1
```

### Spec Parameters (written to `arrivals` section)

- **burst_size**: Categorical over {1, 2, 4, 5, 6, 9} with probabilities {0.5714, 0.0714, 0.1429, 0.0714, 0.0714, 0.0714}
- **intra_burst_iat**: Empirical quantiles (24 samples, mean 2.44 s)
- **inter_burst_gap**: Empirical quantiles (13 samples, mean 394.67 s)

## 5. Notes for Distribution-Fitting Agent

- Both intra-burst IATs and inter-burst gaps have CVs near 1.0, suggesting exponential distributions may fit well.
- Burst size is categorical with heavy weight on single-case bursts (57%).
- Small sample sizes (24 intra-burst, 13 inter-burst) require careful goodness-of-fit testing.
- Empirical quantiles are stored in the spec as a non-parametric fallback.
- The distribution-fitting agent should evaluate: Exponential, Gamma, Lognormal for each regime.
- **Do not** fit a single distribution to all 37 IATs — the bimodality will produce a poor fit.
