# Inter-Arrival Times Report — Fischertechnik Lab A

## 1. Overview

This report documents the extraction of inter-arrival times (IAT) between case releases from the manufacturing event log. A case "arrives" when its first activity instance reaches the `start` lifecycle transition.

- **Cases analysed:** 18 (all cases; no censored arrivals)
- **Observation window:** ~2282 s (~38 min)
- **Inter-arrival intervals:** 17

## 2. Overall IAT Statistics (No Gaps Removed)

| Statistic | Value |
|-----------|-------|
| Mean IAT | 134.25 s |
| Std Dev | 242.76 s |
| Coefficient of Variation (CV) | 1.81 |
| Median | 2.00 s |
| Min | 0.51 s |
| Max | 799.96 s |

The high CV (1.81) and the large gap between median (2.00 s) and mean (134.25 s) indicate a **bimodal arrival process**: short intra-burst spacings mixed with long inter-burst gaps. A single renewal process would be a poor fit.

## 3. Regime Decomposition

The `extract_inter_arrival_times` tool identified a **two-regime** structure using a threshold of 22.73 s (derived from log-space separation of the IAT distribution).

### 3.1 Intra-Burst IATs (11 samples)

| Statistic | Value |
|-----------|-------|
| Mean | 1.59 s |
| Std Dev | 1.44 s |
| CV | 0.91 |
| Median | 0.91 s |
| Min | 0.51 s |
| Max | 5.53 s |

Cases within a burst arrive very quickly, typically within 1–2 seconds of each other.

### 3.2 Inter-Burst Gaps (6 samples)

| Statistic | Value |
|-----------|-------|
| Mean | 377.46 s |
| Std Dev | 280.87 s |
| CV | 0.74 |
| Median | 299.39 s |
| Min | 93.41 s |
| Max | 799.96 s |

Gaps between bursts range from ~93 s to ~800 s, with a mean of ~6.3 minutes.

### 3.3 Burst Size Distribution (7 bursts)

| Burst Size | Count | Probability |
|------------|-------|-------------|
| 1 | 3 | 0.429 |
| 2 | 2 | 0.286 |
| 3 | 1 | 0.143 |
| 8 | 1 | 0.143 |

- **Mean burst size:** 2.57 cases
- **Burst sizes observed:** [8, 1, 1, 2, 2, 3, 1]

The gap-to-burst ratio is 237.5×, confirming strong separation between the two regimes.

## 4. Chosen Arrival Model

**Model:** `two_regime_bursts`

**Rationale:**
- The extraction tool's regime detection returned `regime: "two_regime"` with a log-space separation of 0.932.
- The CV of 1.81 on the overall IAT distribution is far too high for a simple renewal process.
- The control policy specifies `release_rule: "open (bursty releases)"`, confirming bursty arrivals are the intended model.
- The gap-to-burst ratio of 237.5× provides clear separation between intra-burst and inter-burst timescales.

### Model Parameters (from `simulation_spec.yaml`)

| Component | Distribution | Parameters | n |
|-----------|-------------|------------|---|
| **Burst size** | Categorical | values=[1, 2, 8], probs=[0.50, 0.33, 0.17] | 6 |
| **Intra-burst IAT** | Triangular | loc=0.51, scale=1.85, c=0.21 | 9 |
| **Inter-burst gap** | Triangular | loc=93.41, scale=706.55, c=0.32 | 5 |

## 5. Burst Segmentation

The 7 bursts identified by the extraction tool:

| Burst | Size | Cases |
|-------|------|-------|
| 1 | 8 | (first burst — largest) |
| 2 | 1 | — |
| 3 | 1 | — |
| 4 | 2 | — |
| 5 | 2 | — |
| 6 | 3 | — |
| 7 | 1 | — |

## 6. Notes

- No cases were excluded from arrival time extraction; all 18 cases have observable first activities within the window.
- The 3 right-censored cases (WF_104_21, WF_108_18, WF_109_16) are excluded from service time estimation but their arrival times are included here.
- The overall mean IAT (134.25 s) mixes both regimes and should not be used directly for a renewal model.
- Long gaps between bursts are part of the arrival process and are not removed as outliers.
