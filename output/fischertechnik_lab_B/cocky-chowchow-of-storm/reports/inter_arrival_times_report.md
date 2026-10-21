# Inter-Arrival Times Report — Fischertechnik Manufacturing Simulation

## 1. Overview

This report documents the extraction of inter-arrival times (IATs) for the arrival (release) process of the Fischertechnik manufacturing simulation. All 38 cases were included — no cases were excluded. Arrival timestamps were taken from the earliest `time:timestamp` of each case (the `scheduled` lifecycle transition of the first activity `/hbw/unload`).

## 2. Data Source

- **Case column**: `case`
- **Timestamp column**: `time:timestamp`
- **Total cases**: 38
- **Observation window**: 5,189.38 seconds (~86.5 minutes)
- **Cases excluded**: None (all 38 cases are valid arrivals, including 3 failure-only cases)

## 3. Overall IAT Statistics (No Gaps Removed)

| Statistic | Value |
|-----------|-------|
| Number of IATs | 37 |
| Mean | 140.25 s |
| Std Dev | 280.42 s |
| CV | 1.999 |
| Min | 0.56 s |
| Median | 3.19 s |
| Max | 1,336.65 s |
| Zero IATs | 0 |

The very high coefficient of variation (CV ≈ 2.0) and the large gap between the median (3.19 s) and the mean (140.25 s) indicate a strongly bimodal arrival process: short intervals within bursts and long gaps between bursts.

## 4. Regime Decomposition

The arrival process was decomposed into two regimes using an automatic threshold detection (threshold = 17.85 s, log separation = 0.882).

### 4.1 Regime Classification: **Two-Regime (Bursty)**

| Metric | Value |
|--------|-------|
| Regime | two_regime |
| Detection threshold | 17.85 s |
| Log separation | 0.882 |
| Gap-to-burst ratio | 161.5× |

The gap-to-burst ratio of 161.5× confirms that inter-burst gaps are orders of magnitude larger than intra-burst intervals, validating the two-regime model.

### 4.2 Intra-Burst IATs (Within Bursts)

| Statistic | Value |
|-----------|-------|
| Count (n) | 24 |
| Mean | 2.44 s |
| Std Dev | 2.38 s |
| CV | 0.975 |
| Min | 0.56 s |
| Median | 1.44 s |
| Max | 9.87 s |

Intra-burst intervals are short (mean 2.44 s) with moderate variability (CV ≈ 1.0). These represent the rapid succession of workpieces released within a single burst.

### 4.3 Inter-Burst Gaps (Between Bursts)

| Statistic | Value |
|-----------|-------|
| Count (n) | 13 |
| Mean | 394.67 s |
| Std Dev | 357.47 s |
| CV | 0.906 |
| Min | 32.27 s |
| Median | 294.14 s |
| Max | 1,336.65 s |

Inter-burst gaps are long (mean ~6.6 minutes) with high variability (CV ≈ 0.91). The maximum gap of 1,336.65 s (~22.3 minutes) reflects periods of inactivity between production batches.

### 4.4 Burst Size Distribution

| Statistic | Value |
|-----------|-------|
| Number of bursts | 14 |
| Mean burst size | 2.71 |
| Min burst size | 1 |
| Max burst size | 9 |

**Burst sizes per burst (in order):** [4, 9, 4, 5, 1, 1, 1, 1, 6, 1, 1, 1, 2, 1]

**Discrete distribution (categorical):**

| Burst Size | Probability | Frequency |
|------------|-------------|-----------|
| 1 | 0.5714 | 8/14 |
| 2 | 0.0714 | 1/14 |
| 4 | 0.1429 | 2/14 |
| 5 | 0.0714 | 1/14 |
| 6 | 0.0714 | 1/14 |
| 9 | 0.0714 | 1/14 |

The majority of bursts (57%) consist of a single workpiece. Larger bursts (4-9 workpieces) are less frequent but contribute significantly to the total case count.

## 5. Chosen Arrival Model

**Model: `two_regime_bursts`**

### Rationale

1. **Clear bimodal structure**: The CV of 1.999 and the gap-to-burst ratio of 161.5× provide strong evidence for two distinct arrival regimes.
2. **Automatic detection**: The `extract_inter_arrival_times` tool classified the regime as `two_regime` with a log separation of 0.882.
3. **Physical interpretation**: The bursty pattern matches the expected behavior of a manufacturing system where workpieces are loaded in batches (bursts) with idle periods between batches (gaps).
4. **Control policy**: The `release_rule` is "open (bursty releases)" — confirming that arrivals are not WIP-controlled but follow a bursty pattern.

### Model Components

1. **Burst size**: Categorical distribution over {1, 2, 4, 5, 6, 9} with probabilities [0.5714, 0.0714, 0.1429, 0.0714, 0.0714, 0.0714]
2. **Intra-burst IAT**: Empirical quantile distribution (n=24, mean=2.44 s)
3. **Inter-burst gap**: Empirical quantile distribution (n=13, mean=394.67 s)

### Why Not Renewal Model?

A single renewal process would require fitting one distribution to all 37 IATs. Given the extreme bimodality (CV ≈ 2.0, median 3.19 s vs. mean 140.25 s), a renewal model would poorly represent both the rapid intra-burst arrivals and the long inter-burst gaps. The two-regime model preserves the distinct temporal scales.

## 6. Spec Section Written

The `arrivals` section of the simulation spec has been written with:
- `model`: `two_regime_bursts`
- `burst_size`: categorical distribution (n=14)
- `intra_burst_iat`: empirical quantiles (n=24)
- `inter_burst_gap`: empirical quantiles (n=13)

All parameters are sourced from `extract_inter_arrival_times` with no manual adjustments.
