# Inter-Arrival Times Report — Fischertechnik Manufacturing Simulation

## 1. Scope and Data

| Attribute | Value |
|---|---|
| Source | `eventlog_cleaned.parquet` |
| Arrival activity | `/hbw/unload` (first activity per case) |
| Timestamp column | `time:timestamp` (scheduled) |
| Cases included | 35 (37 total − 2 failure cases) |
| Excluded cases | WF_101_26, WF_101_28 (failure at `/hbw/unload`) |
| Truncated cases | Included (24 cases — valid arrivals, incomplete observation) |
| Inter-arrival times | 34 (n−1 differences) |
| Observation window | 2021-07-01 18:48:23 → 20:19:25 (~5,462 s) |
| Effective arrival span | 4,656 s (first to last valid arrival) |

## 2. Overall Inter-Arrival Time Statistics

| Statistic | Value |
|---|---|
| Mean IAT | 136.95 s |
| Std deviation | 270.31 s |
| Coefficient of variation (CV) | 1.97 |
| Median | 1.77 s |
| Min | 0.51 s |
| Max | 989.28 s |
| Zero IATs | 0 |
| Overall arrival rate | ~0.0073 cases/s (~1 case per 137 s) |

The high CV (1.97) and the large gap between median (1.77 s) and mean (136.95 s) indicate a **bimodal arrival process**: short intervals within bursts mixed with long gaps between bursts. A single renewal process would be a poor fit.

## 3. Regime Decomposition (Two-Regime Burst Model)

The `extract_inter_arrival_times` tool identified a **two-regime** structure:

| Metric | Value |
|---|---|
| Regime classification | **two_regime** |
| Separation threshold | 23.26 s |
| Log separation score | 0.888 |
| Gap-to-burst ratio | 203.9× |

### 3.1 Intra-Burst Inter-Arrival Times

Short intervals between consecutive arrivals within the same burst.

| Statistic | Value |
|---|---|
| Count (n) | 23 |
| Mean | 2.06 s |
| Std deviation | 3.23 s |
| CV | 1.57 |
| Median | 1.08 s |
| Min | 0.51 s |
| Max | 16.25 s |

### 3.2 Inter-Burst Gaps

Long intervals between the last arrival of one burst and the first arrival of the next.

| Statistic | Value |
|---|---|
| Count (n) | 11 |
| Mean | 419.02 s |
| Std deviation | 334.26 s |
| CV | 0.80 |
| Median | 417.34 s |
| Min | 33.30 s |
| Max | 989.28 s |

### 3.3 Burst Size Distribution

| Statistic | Value |
|---|---|
| Number of bursts | 12 |
| Mean burst size | 2.92 cases |
| Observed sizes | [9, 1, 4, 5, 2, 2, 1, 1, 1, 5, 1, 3] |

**Categorical distribution** (from spec):

| Burst size | Probability |
|---|---|
| 1 | 0.3333 |
| 2 | 0.2500 |
| 3 | 0.0833 |
| 5 | 0.2500 |
| 9 | 0.0833 |

## 4. Chosen Arrival Model

**Model: `two_regime_bursts`**

### Rationale

1. **CV = 1.97** — far above 1.0, indicating high variability inconsistent with a simple Poisson/renewal process.
2. **Two-regime decomposition** — the tool identified a clear separation at 23.26 s with a gap-to-burst ratio of 203.9× and log separation of 0.888.
3. **Median (1.77 s) << Mean (136.95 s)** — the distribution is heavily right-skewed, with most IATs being very short (within bursts) and a few very long (between bursts).
4. **Release rule is "open"** — no WIP cap controls arrivals; the burst structure reflects the real release pattern.

### Model Parameters (written to spec)

| Parameter | Family | Mean | n | Source |
|---|---|---|---|---|
| `burst_size` | categorical | 3.08 | 12 | extract_inter_arrival_times |
| `intra_burst_iat` | empirical_quantiles | 1.97 s | 25 | extract_inter_arrival_times |
| `inter_burst_gap` | empirical_quantiles | 418.83 s | 11 | extract_inter_arrival_times |

All distributions use **empirical quantiles** to preserve the observed variability without parametric assumptions. This is appropriate given the small sample sizes (n=11 for gaps, n=25 for intra-burst IATs).

## 5. Simulation Implementation Notes

To reproduce this arrival process in the discrete-event simulation:

1. **Generate a burst**: Sample burst size `k` from the categorical distribution.
2. **Space arrivals within burst**: Generate `k−1` intra-burst IATs from the empirical quantile distribution.
3. **Wait for next burst**: Sample an inter-burst gap from the empirical quantile distribution.
4. **Repeat** until the simulation horizon is reached.

The overall arrival rate implied by this model is approximately:

```
E[cases per cycle] / (E[intra-burst total] + E[gap])
= 3.08 / ((3.08-1) × 1.97 + 418.83)
≈ 3.08 / 422.92
≈ 0.0073 cases/s
≈ 1 case per 137 s
```

This matches the observed overall rate of ~0.0073 cases/s.
