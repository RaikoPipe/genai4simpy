# Inter-Arrival Time Analysis Report

## 1. Overview

This report characterizes the case arrival (release) process for the Fischertechnik Lab B simulation model. Case release times are extracted from `time:timestamp` of `scheduled` lifecycle events for the first activity `/hbw/unload`.

**Source:** Cleaned event log, 38 cases, 99-minute observation window (5,189.4 s).
**Censored cases:** None (initial_state.wip_at_start = 0).

## 2. Overall Inter-Arrival Time Statistics

| Statistic | Value |
|-----------|-------|
| Cases | 38 |
| IAT count | 37 |
| Observation span | 5,189.4 s |
| Mean IAT | 140.3 s |
| Std dev | 280.4 s |
| CV | 2.00 |
| Median | 3.2 s |
| Min | 0.56 s |
| Max | 1,336.6 s |

The very high coefficient of variation (CV ≈ 2.0) and the large gap between median (3.2 s) and mean (140.3 s) indicate a **bimodal** inter-arrival process: short intervals within bursts and long gaps between bursts.

## 3. Burst Detection Algorithm

**Method:** Threshold-based regime decomposition on sorted IATs.

1. Compute all 37 consecutive IATs from the 38 case release times.
2. Determine a separation threshold using the log-space gap between the two modes. The tool uses a data-driven threshold at **17.85 s** (computed as the midpoint in log-space between the two IAT clusters).
3. Classify each IAT:
   - **Burst IAT** (intra-burst): IAT < 17.85 s → 24 observations
   - **Gap IAT** (inter-burst): IAT ≥ 17.85 s → 13 observations
4. Identify burst boundaries: consecutive burst IATs form a burst; a gap IAT separates bursts.

**Log-space separation:** 0.882 (well-separated regimes).
**Gap-to-burst ratio:** 161.5× (gaps are ~162× longer than burst IATs).

## 4. Regime Decomposition

### 4.1 Intra-Burst IATs (within-burst spacing)

| Statistic | Value |
|-----------|-------|
| Count (n) | 24 |
| Mean | 2.44 s |
| Std dev | 2.38 s |
| CV | 0.98 |
| Median | 1.44 s |
| Min | 0.56 s |
| Max | 9.87 s |

Cases within a burst arrive rapidly, typically within 1–3 seconds of each other.

### 4.2 Inter-Burst Gaps (between-burst spacing)

| Statistic | Value |
|-----------|-------|
| Count (n) | 13 |
| Mean | 394.7 s (6.6 min) |
| Std dev | 357.5 s |
| CV | 0.91 |
| Median | 294.1 s (4.9 min) |
| Min | 32.3 s |
| Max | 1,336.6 s (22.3 min) |

Bursts are separated by long idle periods, averaging ~6.6 minutes.

### 4.3 Burst Size Distribution

| Statistic | Value |
|-----------|-------|
| Number of bursts | 14 |
| Mean burst size | 2.7 cases |
| Min burst size | 1 |
| Max burst size | 9 |

**Burst size distribution (categorical):**

| Burst Size | Probability | Frequency |
|------------|-------------|-----------|
| 1 | 57.1% | 8 |
| 2 | 7.1% | 1 |
| 4 | 14.3% | 2 |
| 5 | 7.1% | 1 |
| 6 | 7.1% | 1 |
| 9 | 7.1% | 1 |

**Observed burst sizes (in order):** [4, 9, 4, 5, 1, 1, 1, 1, 6, 1, 1, 1, 2, 1]

Over half of bursts (57%) are single-case arrivals. The largest burst contained 9 cases.

## 5. Chosen Arrival Model

**Model:** `two_regime_bursts`

**Rationale:**
- The regime decomposition clearly identifies two distinct IAT regimes (CV ≈ 2.0 overall, well-separated in log-space with ratio 161.5×).
- The system is an **open system** with external arrivals (control_policies.release_rule = "open (bursty releases)").
- Arrivals are **not completion-triggered** (only 23.7% of releases occur within 30 s of a case completion, insufficient to conclude dependency).
- No WIP cap is in effect (initial_state.wip_at_start = 0, no WIP control policy).

**Simulation implementation:**
1. Generate inter-burst gaps from the empirical gap distribution (13 samples).
2. At each burst arrival, sample a burst size from the categorical distribution.
3. Space cases within the burst using the empirical intra-burst IAT distribution (24 samples).

**Distributions stored in spec:** All three components (burst_size, intra_burst_iat, inter_burst_gap) are stored as empirical quantile distributions to preserve the observed variability without parametric assumptions on small samples.

## 6. Key Assumptions

1. **No left-censored cases:** The system starts empty (wip_at_start = 0), so all 38 cases are fully observed from release.
2. **No right-censored cases:** All cases are released within the observation window.
3. **Stationarity:** The burst/gap pattern is assumed stable over the observation window. With only 14 bursts, this is a weak assumption but necessary given the data.
4. **Empirical distributions:** Due to small sample sizes (24 burst IATs, 13 gaps, 14 burst sizes), parametric fitting is deferred to the distribution-fitting-agent. Empirical quantiles are used as the baseline.
