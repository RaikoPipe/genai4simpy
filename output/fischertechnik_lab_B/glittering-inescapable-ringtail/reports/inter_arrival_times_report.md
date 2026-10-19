# Inter-Arrival Time Extraction Report

## 1. Overview

- **Total cases**: 38 (all included, including 3 failure-only cases)
- **Observation window**: 5,189.4 s (~86.5 min)
- **Case start definition**: `time:timestamp` of the `scheduled` event for `/hbw/unload` (first activity for all variants)
- **Inter-arrival times computed**: 37 (between consecutive case arrivals)

## 2. Overall IAT Statistics (No Gaps Removed)

| Statistic | Value |
|---|---|
| Mean IAT | 140.25 s |
| Std Dev | 280.42 s |
| CV | 1.999 |
| Median | 3.19 s |
| Min | 0.56 s |
| Max | 1,336.65 s |
| Zero IATs | 0 |

The very high coefficient of variation (CV ≈ 2.0) and the large gap between median (3.19 s) and mean (140.25 s) indicate a strongly bimodal arrival process — short within-burst intervals mixed with long inter-burst gaps.

## 3. Regime Decomposition

The `extract_inter_arrival_times` tool identified a **two-regime** arrival pattern:

| Metric | Value |
|---|---|
| Regime | two_regime |
| Data-driven threshold | 17.85 s |
| Log separation | 0.882 |
| Gap-to-burst ratio | 161.5× |

### 3.1 Within-Burst IAT (24 observations)

| Statistic | Value |
|---|---|
| Mean | 2.44 s |
| Std Dev | 2.38 s |
| CV | 0.975 |
| Median | 1.44 s |
| Min | 0.56 s |
| Max | 9.87 s |

### 3.2 Inter-Burst Gap IAT (13 observations)

| Statistic | Value |
|---|---|
| Mean | 394.67 s |
| Std Dev | 357.47 s |
| CV | 0.906 |
| Median | 294.14 s |
| Min | 32.27 s |
| Max | 1,336.65 s |

### 3.3 Burst Size Distribution (14 bursts)

| Burst Size | Probability |
|---|---|
| 1 | 0.5714 |
| 2 | 0.0714 |
| 4 | 0.1429 |
| 5 | 0.0714 |
| 6 | 0.0714 |
| 9 | 0.0714 |

- **Mean burst size**: 2.71 cases per burst
- **Burst sizes observed**: [4, 9, 4, 5, 1, 1, 1, 1, 6, 1, 1, 1, 2, 1]

## 4. Chosen Arrival Model

**Model**: `two_regime_bursts`

**Rationale**:
- The tool's regime detection returned `regime: "two_regime"` with a clear separation (log separation = 0.882, gap-to-burst ratio = 161.5×).
- The control policy `release_rule` is "open (bursty releases)" — no WIP cap.
- The bimodal IAT distribution (CV ≈ 2.0) is best captured by a two-regime burst model rather than a single renewal process.

**Parameters stored in spec `arrivals` section**:
- `burst_size`: categorical distribution over {1, 2, 4, 5, 6, 9} with empirical probabilities (n=14)
- `intra_burst_iat`: empirical quantiles (n=24, mean=2.44 s)
- `inter_burst_gap`: empirical quantiles (n=13, mean=394.67 s)

## 5. Variant Mix (38 cases)

| Variant | Count | Probability |
|---|---|---|
| WF_101 | 6 | 0.158 |
| WF_102 | 5 | 0.132 |
| WF_103 | 5 | 0.132 |
| WF_104 | 5 | 0.132 |
| WF_105 | 4 | 0.105 |
| WF_109 | 4 | 0.105 |
| WF_1106 | 4 | 0.105 |
| WF_108 | 3 | 0.079 |
| WF_1107 | 2 | 0.053 |

## 6. Notes

- All 38 cases are included as genuine system arrivals. The 3 failure-only cases (WF_102/WF_104 cases that failed at `/hbw/unload`) are counted in the arrival process.
- No cases were excluded as left-censored (initial WIP = 0 per spec).
- Empirical quantiles are used for IAT distributions to preserve the observed variability without parametric assumptions.
- The burst size distribution is categorical (discrete) with probabilities derived from the 14 observed bursts.
