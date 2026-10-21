# Inter-Arrival Times Report — Fischertechnik Lab C

## 1. Overview

This report documents the extraction of case-level inter-arrival times from the cleaned event log (37 cases, 9 variants). The arrival process is characterized as a **two-regime burst process**: cases arrive in bursts separated by long idle gaps.

**Data source:** `work_files/eventlog_cleaned.parquet` (1,137 rows, 379 activity instances, 37 cases).
**Arrival definition:** Earliest `time:timestamp` per case (first `/hbw/unload` start event).
**Censored cases:** None (initial WIP = 0; all 37 cases entered during the observation window).

## 2. Overall Inter-Arrival Time Statistics

| Statistic | Value |
|-----------|-------|
| Cases | 37 |
| IAT count | 36 |
| Observation span | 4,656.4 s (~77.6 min) |
| Mean IAT | 129.3 s |
| Std dev | 264.4 s |
| Coefficient of variation (CV) | 2.04 |
| Min IAT | 0.51 s |
| Median IAT | 1.64 s |
| Max IAT | 989.3 s |

The very high CV (2.04) and the large gap between median (1.64 s) and mean (129.3 s) indicate a **bimodal arrival process** — not a simple renewal process. The median is close to within-burst spacing, while the mean is pulled up by long inter-burst gaps.

## 3. Burst/Gap Decomposition

### 3.1 Regime Detection

The `extract_inter_arrival_times` tool automatically decomposes the IAT distribution into two regimes using a threshold-based separation:

| Parameter | Value |
|-----------|-------|
| Regime | **two_regime** |
| Separation threshold | 23.3 s |
| Log separation score | 0.888 |
| Gap-to-burst ratio | 212.2× |

### 3.2 Within-Burst IATs (Intra-Burst)

| Statistic | Value |
|-----------|-------|
| Count | 25 IATs |
| Mean | 1.97 s |
| Std dev | 3.11 s |
| CV | 1.57 |
| Median | 1.08 s |
| Min | 0.51 s |
| Max | 16.25 s |

Cases within a burst arrive rapidly, typically within 1–2 seconds of each other. The distribution is stored as empirical quantiles (n=25).

### 3.3 Between-Burst Gaps (Inter-Burst)

| Statistic | Value |
|-----------|-------|
| Count | 11 gaps |
| Mean | 418.8 s (~6.98 min) |
| Std dev | 334.4 s |
| CV | 0.80 |
| Median | 416.8 s |
| Min | 33.3 s |
| Max | 989.3 s (~16.5 min) |

Gaps between bursts range from ~33 s to ~989 s, with a mean of ~419 s. The distribution is stored as empirical quantiles (n=11).

### 3.4 Burst Size Distribution

| Statistic | Value |
|-----------|-------|
| Number of bursts | 12 |
| Mean burst size | 3.08 cases |
| Burst sizes observed | [9, 1, 5, 5, 2, 2, 2, 1, 1, 5, 1, 3] |

**Categorical distribution:**

| Burst Size | Probability |
|------------|-------------|
| 1 | 0.333 |
| 2 | 0.250 |
| 3 | 0.083 |
| 5 | 0.250 |
| 9 | 0.083 |

The most common burst sizes are 1 (single arrivals) and 2, with occasional larger bursts of 5 or 9 cases.

## 4. Variant Mix Proportions

The 9 product variants are drawn from a single global arrival stream. Observed proportions from 37 cases:

| Variant | Count | Proportion |
|---------|-------|------------|
| WF_101 | 4 | 10.8% |
| WF_102 | 5 | 13.5% |
| WF_103 | 5 | 13.5% |
| WF_104 | 3 | 8.1% |
| WF_105 | 4 | 10.8% |
| WF_108 | 3 | 8.1% |
| WF_109 | 3 | 8.1% |
| WF_1106 | 6 | 16.2% |
| WF_1107 | 4 | 10.8% |
| **Total** | **37** | **100%** |

These proportions match the variant probabilities already specified in the `variants` section of the simulation spec.

## 5. Chosen Arrival Model

**Model: `two_regime_bursts`**

### Rationale

1. **High CV (2.04):** A single renewal process cannot capture the bimodal IAT distribution.
2. **Clear regime separation:** The gap-to-burst ratio of 212× and log separation score of 0.888 confirm two distinct regimes.
3. **Open release rule:** The `control_policies.release_rule` is "open (bursty releases)" — not WIP-capped — confirming an exogenous arrival process.
4. **Physical interpretation:** Cases are loaded in batches (bursts) at the entry point, with long idle periods between batches.

### Simulation Implementation

The arrival process is modeled as:

1. **Gap generation:** Draw the time until the next burst from the `inter_burst_gap` empirical distribution (mean 418.8 s, n=11).
2. **Burst size:** Draw the number of cases in the burst from the `burst_size` categorical distribution (mean 3.08, n=12).
3. **Within-burst spacing:** Draw inter-arrival times between consecutive cases within the burst from the `intra_burst_iat` empirical distribution (mean 1.97 s, n=25).
4. **Variant assignment:** Each arriving case is assigned a variant according to the proportions in the `variants` section.

### Spec Parameters Written

The `arrivals` section of the simulation spec has been updated with:

- `model`: `"two_regime_bursts"`
- `burst_size`: Categorical distribution over {1, 2, 3, 5, 9} with probabilities {0.333, 0.250, 0.083, 0.250, 0.083}
- `intra_burst_iat`: Empirical quantiles (21 quantile points, n=25)
- `inter_burst_gap`: Empirical quantiles (21 quantile points, n=11)

## 6. Uncertainty Notes

| Concern | Impact | Mitigation |
|---------|--------|------------|
| Only 11 inter-burst gaps | Gap distribution has limited statistical power | Empirical quantiles preserve observed shape without parametric assumptions |
| Only 25 intra-burst IATs | Within-burst distribution is moderately sized | Empirical quantiles used; CV=1.57 suggests some variability |
| One large burst (size 9) | May skew burst size distribution | Preserved as observed; categorical distribution captures it |
| 37 total cases | Small sample for variant proportions | Proportions match spec; flag for validation with more data |
