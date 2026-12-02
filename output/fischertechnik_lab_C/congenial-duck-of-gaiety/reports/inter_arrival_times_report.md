# Inter-Arrival Times Report — Fischertechnik Lab C

## 1. Overview

This report characterizes the arrival (release) process for the Fischertechnik Lab C manufacturing simulation. All 37 cases enter through a single arrival point (`/hbw/unload`). The arrival process is **bursty**: cases arrive in groups (bursts) separated by long idle gaps.

| Metric | Value |
|---|---|
| Total cases | 37 |
| Observation window | 4656.4 s (~77.6 min) |
| Overall mean IAT | 129.3 s |
| Overall median IAT | 1.6 s |
| Overall CV | 2.04 |
| Zero IATs | 0 |

The high coefficient of variation (CV = 2.04) and the large gap between median (1.6 s) and mean (129.3 s) immediately signal a **two-regime process**: short inter-arrival times within bursts and long gaps between bursts.

## 2. Regime Decomposition

The `extract_inter_arrival_times` tool identified a **two_regime** decomposition with threshold τ = 23.3 s (IQR-based).

### 2.1 Intra-Burst IAT (within bursts)

| Statistic | Value |
|---|---|
| Count | 25 inter-arrival times |
| Mean | 1.97 s |
| Std | 3.11 s |
| CV | 1.57 |
| Median | 1.08 s |
| Min | 0.51 s |
| Max | 16.25 s |

Cases within a burst arrive very quickly, typically within 1–2 seconds of each other. The distribution is captured via empirical quantiles (n=25).

### 2.2 Inter-Burst Gap (between bursts)

| Statistic | Value |
|---|---|
| Count | 11 gaps |
| Mean | 418.8 s (~6.98 min) |
| Std | 334.4 s |
| CV | 0.80 |
| Median | 416.8 s |
| Min | 33.3 s |
| Max | 989.3 s (~16.5 min) |

Gaps between bursts are long and variable, ranging from ~33 s to ~989 s. The distribution is captured via empirical quantiles (n=11).

### 2.3 Burst Size Distribution

| Statistic | Value |
|---|---|
| Number of bursts | 12 |
| Mean burst size | 3.08 cases |
| Burst sizes observed | [9, 1, 5, 5, 2, 2, 2, 1, 1, 5, 1, 3] |

**Categorical distribution:**

| Burst Size | Probability |
|---|---|
| 1 | 0.3333 |
| 2 | 0.2500 |
| 3 | 0.0833 |
| 5 | 0.2500 |
| 9 | 0.0833 |

The most common burst sizes are 1 and 2 (58.3% combined), but larger bursts of 5 (25%) and 9 (8.3%) are also observed.

### 2.4 Regime Separation Quality

- **Log separation:** 0.888 (good separation between regimes)
- **Gap-to-burst ratio:** 212.2× (gaps are ~212× longer than intra-burst IATs)

The strong separation confirms that a two-regime burst model is appropriate.

## 3. Chosen Model: Two-Regime Bursts

**Model:** `two_regime_bursts`

**Rationale:**
1. The `extract_inter_arrival_times` tool classified the regime as `two_regime` based on the bimodal IAT distribution.
2. The gap-to-burst ratio of 212.2× clearly separates short intra-burst intervals from long inter-burst gaps.
3. The control policy `release_rule` is "open (bursty releases)" — not WIP-capped — confirming an exogenous bursty arrival process.
4. A single renewal process would fail to capture the bimodal structure (CV = 2.04 is far above the CV=1 expected for exponential arrivals).

**Simulation implementation:**
1. Sample a burst size K from the categorical distribution.
2. Generate K-1 intra-burst IATs from the empirical quantile distribution (mean 1.97 s).
3. After the burst, sample an inter-burst gap from the empirical quantile distribution (mean 418.8 s).
4. Repeat.

## 4. Distribution Parameters (Spec)

All distributions use **empirical quantiles** (non-parametric) due to small sample sizes (n=11 for gaps, n=25 for intra-burst IATs, n=12 for burst sizes). Parametric fitting is deferred to the distribution-fitting agent.

| Component | Family | n | Mean | Source |
|---|---|---|---|---|
| Burst size | categorical | 12 | 3.083 | extract_inter_arrival_times |
| Intra-burst IAT | empirical_quantiles | 25 | 1.974 | extract_inter_arrival_times |
| Inter-burst gap | empirical_quantiles | 11 | 418.827 | extract_inter_arrival_times |

## 5. Notes

- **No censored cases excluded:** The `initial_state` specifies `wip_at_start: 0` and `cases_in_progress: []`, so all 37 cases are included.
- **Single global arrival stream:** All 9 process-model variants share the same arrival process. Variant assignment occurs downstream as a categorical split.
- **Small sample caveat:** Only 11 inter-burst gaps and 12 bursts were observed. The empirical quantile distributions should be treated as preliminary; additional data would improve confidence.
- **No trace replay:** The model uses fitted distributions, not observed timestamps.
