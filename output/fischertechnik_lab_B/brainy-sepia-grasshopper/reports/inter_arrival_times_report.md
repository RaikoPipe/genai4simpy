# Inter-Arrival Times Report

## 1. Overview

| Item | Value |
|---|---|
| Cases (arrivals) | 38 |
| Observation window | 5 189 s (≈86.5 min) |
| Global mean IAT | 140.25 s |
| Global std IAT | 280.42 s |
| Global CV | 1.999 |
| Min IAT | 0.56 s |
| Median IAT | 3.19 s |
| Max IAT | 1 336.65 s |
| Zero IATs | 0 |

The coefficient of variation (CV ≈ 2.0) is very high, indicating a strongly non-Poisson arrival process. The median (3.19 s) is far below the mean (140.25 s), revealing a bimodal distribution with short within-burst intervals and long inter-burst gaps.

## 2. Regime Decomposition

The arrival process was decomposed into two regimes using a threshold of **17.85 s** (log-separation = 0.882, gap-to-burst ratio = 161.5).

### 2.1 Intra-Burst Inter-Arrival Times

| Statistic | Value |
|---|---|
| Count (n) | 24 |
| Mean | 2.44 s |
| Std | 2.38 s |
| CV | 0.975 |
| Median | 1.44 s |
| Min | 0.56 s |
| Max | 9.87 s |

Within-burst spacing is relatively short (mean 2.44 s) with moderate variability (CV ≈ 1.0).

### 2.2 Inter-Burst Gaps

| Statistic | Value |
|---|---|
| Count (n) | 13 |
| Mean | 394.67 s (≈6.6 min) |
| Std | 357.47 s |
| CV | 0.906 |
| Median | 294.14 s (≈4.9 min) |
| Min | 32.27 s |
| Max | 1 336.65 s (≈22.3 min) |

Gaps between bursts are long (mean ~6.6 min) with high variability (CV ≈ 0.9).

### 2.3 Burst Size Distribution

| Statistic | Value |
|---|---|
| Number of bursts | 14 |
| Mean burst size | 2.71 cases |
| Min burst size | 1 |
| Max burst size | 9 |

**Burst sizes observed:** [4, 9, 4, 5, 1, 1, 1, 1, 6, 1, 1, 1, 2, 1]

**Categorical distribution:**

| Burst Size | Probability |
|---|---|
| 1 | 0.5714 (8/14) |
| 2 | 0.0714 (1/14) |
| 4 | 0.1429 (2/14) |
| 5 | 0.0714 (1/14) |
| 6 | 0.0714 (1/14) |
| 9 | 0.0714 (1/14) |

Single-case bursts dominate (57%), but larger bursts of 4–9 cases do occur.

## 3. Chosen Model

**Model: `two_regime_bursts`**

**Rationale:**
- The regime decomposition clearly identifies two distinct regimes (CV ≈ 2.0 overall, with a gap-to-burst ratio of 161.5×).
- The control policy confirms "open (bursty releases)" — no WIP cap governs arrivals.
- A simple renewal process would fail to capture the bimodal structure (short within-burst vs. long inter-burst intervals).

**Compound process structure:**
1. **Burst arrival:** governed by the inter-burst gap distribution (empirical quantiles, n=13, mean=394.67 s).
2. **Burst size:** drawn from the categorical distribution above (n=14, mean=2.71).
3. **Within-burst spacing:** governed by the intra-burst IAT distribution (empirical quantiles, n=24, mean=2.44 s).

**Why empirical quantiles:** With small sample sizes (n=13 for gaps, n=24 for intra-burst IATs), parametric fitting is unreliable. Empirical quantile distributions preserve the observed variability without imposing a parametric form that may not fit the limited data.

## 4. Notes

- No censored cases were excluded (initial_state.wip_at_start = 0).
- The overall mean IAT (140.25 s) mixes both regimes and should never be used directly; the two-regime decomposition is the correct model.
- Long gaps between bursts are part of the arrival process and must not be treated as outliers.
