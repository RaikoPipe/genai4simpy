# Inter-Arrival Times Report — Fischertechnik Lab B

## 1. Overview

This report documents the extraction of inter-arrival times (IAT) for the arrival (release) process of the Fischertechnik Lab B manufacturing simulation. All 38 cases from the cleaned event log were used, including 3 failure-only cases, as all represent real system inputs.

**Data source:** `eventlog_cleaned.parquet` (1383 rows, 38 cases, ~5944 s observation window)
**Case column:** `case`
**Timestamp column:** `time:timestamp` (earliest event per case = arrival time)
**Censored cases excluded:** None (initial state WIP = 0)

## 2. Overall Inter-Arrival Statistics (No Gaps Removed)

| Statistic | Value |
|-----------|-------|
| Total cases | 38 |
| Total IATs | 37 |
| Observation span | 5189.38 s |
| Mean IAT | 140.25 s |
| Std deviation | 280.42 s |
| Coefficient of variation (CV) | 1.999 |
| Median IAT | 3.19 s |
| Minimum IAT | 0.56 s |
| Maximum IAT | 1336.65 s |

The high CV (~2.0) and the large gap between median (3.19 s) and mean (140.25 s) strongly indicate a **bimodal arrival process** — arrivals come in bursts separated by long idle periods.

## 3. Two-Regime Decomposition

The `extract_inter_arrival_times` tool automatically detected a **two-regime** arrival pattern using a data-driven threshold of **17.85 s** (IATs above this are classified as gaps between bursts).

### 3.1 Regime Separation Metrics

| Metric | Value |
|--------|-------|
| Detection threshold | 17.85 s |
| Log-space separation | 0.882 |
| Gap-to-burst ratio | 161.5× |

The 161.5× ratio between gap and burst IAT means confirms a clear separation between the two regimes.

### 3.2 Intra-Burst IAT (Within-Burst Inter-Arrival Times)

| Statistic | Value |
|-----------|-------|
| Sample size (n) | 24 |
| Mean | 2.44 s |
| Std deviation | 2.38 s |
| CV | 0.975 |
| Median | 1.44 s |
| Min | 0.56 s |
| Max | 9.87 s |

Within bursts, cases arrive rapidly — typically within 1–3 seconds of each other. The CV of 0.975 is close to 1.0, suggesting an approximately exponential distribution within bursts.

### 3.3 Inter-Burst Gap (Between-Burst Inter-Arrival Times)

| Statistic | Value |
|-----------|-------|
| Sample size (n) | 13 |
| Mean | 394.67 s |
| Std deviation | 357.47 s |
| CV | 0.906 |
| Median | 294.14 s |
| Min | 32.27 s |
| Max | 1336.65 s |

Gaps between bursts average ~6.6 minutes, with substantial variability (CV ≈ 0.91). The minimum gap of 32.27 s is well above the burst IAT range, confirming the two-regime separation.

### 3.4 Burst Size Distribution

| Statistic | Value |
|-----------|-------|
| Number of bursts | 14 |
| Mean burst size | 2.71 cases |
| Min burst size | 1 case |
| Max burst size | 9 cases |

**Burst sizes observed:** [4, 9, 4, 5, 1, 1, 1, 1, 6, 1, 1, 1, 2, 1]

**Burst size distribution (categorical):**

| Burst Size | Probability |
|------------|-------------|
| 1 | 0.5714 (8/14) |
| 2 | 0.0714 (1/14) |
| 4 | 0.1429 (2/14) |
| 5 | 0.0714 (1/14) |
| 6 | 0.0714 (1/14) |
| 9 | 0.0714 (1/14) |

Single-case bursts dominate (57%), but larger bursts of 4–9 cases do occur. The mean burst size of 2.71 reflects the influence of these larger bursts.

## 4. Chosen Arrival Model

**Model: `two_regime_bursts`**

### Rationale

1. **High CV (1.999):** A single renewal process cannot capture the bimodal distribution. The CV is far from 1.0 (exponential) and far from 0 (deterministic).
2. **Clear two-regime separation:** The gap-to-burst ratio of 161.5× and log-space separation of 0.882 confirm distinct burst and gap regimes.
3. **Open release rule:** The control policy specifies `release_rule: "open (bursty releases)"` — no WIP cap controls arrivals.
4. **No trace replay:** The model uses empirical quantile distributions derived from the observed IAT statistics, not observed timestamps or case IDs.

### Model Parameters

The simulation generates arrivals as follows:
1. Sample a **gap** from the inter-burst gap distribution (empirical quantiles, n=13, mean=394.67 s)
2. Sample a **burst size** from the categorical distribution (n=14, mean=2.71)
3. Generate that many cases, spaced by **intra-burst IAT** samples (empirical quantiles, n=24, mean=2.44 s)
4. Repeat

### Distribution Choices

| Parameter | Family | Rationale |
|-----------|--------|-----------|
| Intra-burst IAT | `empirical_quantiles` | Small sample (n=24); empirical CDF preserves the observed distribution without parametric assumptions |
| Inter-burst gap | `empirical_quantiles` | Small sample (n=13); empirical CDF is the safest representation of heavy-tailed gap times |
| Burst size | `categorical` | Discrete count data; exact proportions from 14 observed bursts |

## 5. Validation Notes

- **No left-censored cases:** The initial state has WIP = 0, so all 38 cases represent genuine arrivals during the observation window.
- **No zero IATs:** All 37 inter-arrival times are positive, confirming distinct arrival events.
- **Failure cases included:** The 3 failure-only cases are included in the arrival process as they represent real system inputs.
- **Gaps preserved:** Long gaps between bursts are retained as part of the arrival process — they are not outliers but structural features of the bursty release pattern.

## 6. Spec Written

The `arrivals` section has been written to the simulation spec with:
- Model: `two_regime_bursts`
- Burst size: categorical distribution over {1, 2, 4, 5, 6, 9}
- Intra-burst IAT: empirical quantiles (21 quantile points, n=24)
- Inter-burst gap: empirical quantiles (21 quantile points, n=13)

All parameters sourced from `extract_inter_arrival_times` tool output.