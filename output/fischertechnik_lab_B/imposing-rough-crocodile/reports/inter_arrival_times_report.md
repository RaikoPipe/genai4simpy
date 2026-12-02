# Inter-Arrival Times Report — Fischertechnik Lab

## 1. Overview

| Metric | Value |
|--------|-------|
| Total cases | 38 |
| Observation window | 5189.4 s (~86.5 min) |
| Inter-arrival times computed | 37 |
| Arrival model chosen | **two_regime_bursts** |

**Arrival time definition:** `time:timestamp` from the `scheduled` transition of the first activity (`/hbw/unload`) per case. All 38 cases included (including 3 failure-only cases: `WF_101_13`, `WF_101_15`, `WF_101_16`).

## 2. Global Inter-Arrival Time Statistics (No Gaps Removed)

| Statistic | Value |
|-----------|-------|
| Mean IAT | 140.25 s |
| Std Dev | 280.42 s |
| CV | 1.999 |
| Median | 3.19 s |
| Min | 0.56 s |
| Max | 1336.65 s |
| Zero IATs | 0 |

The very high coefficient of variation (CV ≈ 2.0) and the large gap between median (3.19 s) and mean (140.25 s) indicate a **bimodal arrival process**: short inter-arrival times within bursts and long gaps between bursts.

## 3. Regime Decomposition

The `extract_inter_arrival_times` tool identified a **two-regime** structure:

| Metric | Value |
|--------|-------|
| Regime | two_regime |
| Auto-detected threshold | 17.85 s |
| Log separation | 0.882 |
| Gap-to-burst ratio | 161.5× |

### 3.1 Within-Burst IATs (24 observations)

| Statistic | Value |
|-----------|-------|
| Count | 24 |
| Mean | 2.44 s |
| Std Dev | 2.38 s |
| CV | 0.975 |
| Median | 1.44 s |
| Min | 0.56 s |
| Max | 9.87 s |

### 3.2 Between-Burst Gaps (13 observations)

| Statistic | Value |
|-----------|-------|
| Count | 13 |
| Mean | 394.67 s |
| Std Dev | 357.47 s |
| CV | 0.906 |
| Median | 294.14 s |
| Min | 32.27 s |
| Max | 1336.65 s |

### 3.3 Burst Size Distribution (14 bursts)

| Statistic | Value |
|-----------|-------|
| Number of bursts | 14 |
| Mean burst size | 2.71 cases |
| Burst sizes | [4, 9, 4, 5, 1, 1, 1, 1, 6, 1, 1, 1, 2, 1] |

**Burst size distribution (categorical):**

| Size | Probability |
|------|-------------|
| 1 | 0.5714 (8/14) |
| 2 | 0.0714 (1/14) |
| 4 | 0.1429 (2/14) |
| 5 | 0.0714 (1/14) |
| 6 | 0.0714 (1/14) |
| 9 | 0.0714 (1/14) |

Note: Sizes 3, 7, and 8 were not observed.

## 4. Chosen Arrival Model

**Model: `two_regime_bursts`**

Rationale:
- CV of 1.999 far exceeds the ~1.0 expected for a Poisson/renewal process
- Clear bimodal separation: within-burst IATs (mean 2.44 s) vs. between-burst gaps (mean 394.67 s) — a 161× ratio
- Auto-detected threshold of 17.85 s cleanly separates the two regimes
- `control_policies.release_rule` = "open (bursty releases)" confirms bursty arrivals
- `initial_state.wip_at_start` = 0 (no left-censored cases to exclude)

### 4.1 Spec Parameters (written to `spec/arrivals`)

All distributions stored as **empirical quantiles** to preserve the observed variability without parametric assumptions on small samples (n=13 for gaps, n=24 for within-burst IATs).

**Burst size** (categorical, n=14):
- Values: [1, 2, 4, 5, 6, 9]
- Probs: [0.5714, 0.0714, 0.1429, 0.0714, 0.0714, 0.0714]

**Intra-burst IAT** (empirical quantiles, n=24):
- Mean: 2.44 s
- Quantiles: [0.56, 0.63, 0.65, 0.68, 0.71, 0.74, 0.87, 0.97, 1.15, 1.33, 1.44, 1.64, 1.82, 2.31, 2.75, 3.05, 3.60, 4.86, 5.72, 6.57, 9.87]

**Inter-burst gap** (empirical quantiles, n=13):
- Mean: 394.67 s
- Quantiles: [32.27, 50.08, 87.48, 164.08, 191.11, 193.35, 197.00, 207.39, 231.27, 261.19, 294.14, 297.25, 324.09, 398.41, 445.20, 478.22, 506.13, 591.52, 791.87, 1049.85, 1336.65]

## 5. Assumptions

1. **All 38 cases used** — including 3 failure-only cases. Arrivals are real system inputs regardless of downstream outcomes.
2. **No censored cases** — `initial_state.wip_at_start` = 0, so no left-censored cases to exclude.
3. **Empirical quantiles** used instead of parametric fits due to small sample sizes (n=13 gaps, n=24 within-burst IATs). This preserves the observed tail behavior.
4. **No trace replay** — the model generates new arrivals stochastically from the fitted distributions, not from observed timestamps.
