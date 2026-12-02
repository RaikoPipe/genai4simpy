# Inter-Arrival Times Report — Fischertechnik Lab C

## 1. Overview

This report characterises the arrival (release) process for the Fischertechnik Lab C manufacturing system. Cases arrive in **bursts** — groups of cases released close together, separated by long idle gaps.

| Metric | Value |
|---|---|
| Total cases | 37 |
| Inter-arrival times computed | 36 |
| Observation window | 4 656.4 s (~77.6 min) |
| Censored cases excluded | 0 (initial WIP = 0) |

## 2. Overall Inter-Arrival Statistics (No Gaps Removed)

The raw inter-arrival distribution mixes two very different regimes (intra-burst and inter-burst). These numbers describe the combined process.

| Statistic | Value (seconds) |
|---|---|
| Mean | 129.35 |
| Std dev | 264.36 |
| CV | 2.04 |
| Median | 1.64 |
| Min | 0.51 |
| Max | 989.28 |
| Zero IATs | 0 |

The high coefficient of variation (CV = 2.04) and the large gap between median (1.64 s) and mean (129.35 s) immediately signal a **bimodal / two-regime** arrival process. A single renewal distribution would be a poor fit.

## 3. Two-Regime Decomposition

The `extract_inter_arrival_times` tool automatically decomposes the 36 inter-arrival times into **intra-burst IATs** and **inter-burst gaps** using a log-space separation threshold of 23.26 s.

### 3.1 Separation Quality

| Metric | Value |
|---|---|
| Log-space separation | 0.888 |
| Gap-to-burst ratio | 212.2× |
| Threshold | 23.26 s |

A gap-to-burst ratio of 212× confirms a very clean separation between the two regimes.

### 3.2 Intra-Burst Inter-Arrival Times

Times between consecutive cases **within the same burst** (25 observations):

| Statistic | Value (seconds) |
|---|---|
| Count (n) | 25 |
| Mean | 1.97 |
| Std dev | 3.11 |
| CV | 1.57 |
| Median | 1.08 |
| Min | 0.51 |
| Max | 16.25 |

Cases within a burst are released very quickly, typically within 1–2 seconds of each other. The high CV (1.57) reflects some variability, with a few outliers up to ~16 s.

**Empirical quantiles (intra-burst IAT):**

| Quantile | Value (s) |
|---|---|
| p05 | 0.53 |
| p10 | 0.60 |
| p25 | 0.89 |
| p50 | 1.08 |
| p75 | 1.73 |
| p90 | 3.47 |
| p95 | 3.55 |

### 3.3 Inter-Burst Gaps

Times **between bursts** (11 observations):

| Statistic | Value (seconds) |
|---|---|
| Count (n) | 11 |
| Mean | 418.83 |
| Std dev | 334.42 |
| CV | 0.80 |
| Median | 416.82 |
| Min | 33.30 |
| Max | 989.28 |

Gaps between bursts average ~7 minutes, with moderate variability (CV = 0.80). The shortest gap is 33 s and the longest is ~16.5 minutes.

**Empirical quantiles (inter-burst gap):**

| Quantile | Value (s) |
|---|---|
| p05 | 49.23 |
| p10 | 65.17 |
| p25 | 110.45 |
| p50 | 416.82 |
| p75 | 507.08 |
| p90 | 885.76 |
| p95 | 937.52 |

### 3.4 Burst Size Distribution

12 bursts were identified. The burst sizes (number of cases per burst) are:

| Burst Size | Frequency | Probability |
|---|---|---|
| 1 | 4 | 0.333 |
| 2 | 3 | 0.250 |
| 3 | 1 | 0.083 |
| 5 | 3 | 0.250 |
| 9 | 1 | 0.083 |

- **Mean burst size:** 3.08 cases
- **Burst sizes observed:** [9, 1, 5, 5, 2, 2, 2, 1, 1, 5, 1, 3]

The distribution is bimodal: single-case bursts (33%) and 5-case bursts (25%) are the most common, with 2-case bursts at 25%.

## 4. Chosen Arrival Model

**Model: `two_regime_bursts`**

Rationale:
1. The CV of the overall IAT distribution is 2.04, far above the ~1.0 expected for a simple renewal (exponential) process.
2. The gap-to-burst ratio is 212×, confirming two well-separated regimes.
3. The extraction plan and topology analysis independently identified 12 bursts.
4. The `control_policies.release_rule` is "open (bursty releases)" — not WIP-capped.
5. The `extract_inter_arrival_times` tool classified the regime as `two_regime`.

### 4.1 Model Parameters (written to spec)

The simulation should generate arrivals as follows:

1. **Draw a gap** from the inter-burst gap distribution (empirical quantiles, n=11, mean=418.8 s)
2. **Draw a burst size** from the categorical distribution: P(1)=0.333, P(2)=0.250, P(3)=0.083, P(5)=0.250, P(9)=0.083
3. **Release cases** within the burst, spacing them by intra-burst IATs drawn from the empirical quantile distribution (n=25, mean=2.0 s)

All three distributions use `empirical_quantiles` (or `categorical` for burst size) to preserve the observed variability without parametric assumptions on small samples.

### 4.2 Why Not Renewal?

A single renewal model would require fitting one distribution to all 36 IATs. The bimodal nature (25 values near 2 s, 11 values near 400 s) would produce a poor fit for any standard parametric family. The two-regime burst model captures the physical reality: cases are released in batches (bursts) with long idle periods between batches.

## 5. Data Quality Notes

- **No censored cases:** The system started empty (WIP = 0), so all 37 cases have observable arrival times.
- **No zero IATs:** All 36 inter-arrival times are positive, confirming distinct release events.
- **Small sample for gaps:** Only 11 inter-burst gaps were observed. The empirical quantile representation preserves all information without overfitting a parametric distribution.
- **Outlier in intra-burst IAT:** One intra-burst IAT of 16.25 s is flagged as an outlier but retained — it may represent a deliberate pause within a burst rather than a data error.
