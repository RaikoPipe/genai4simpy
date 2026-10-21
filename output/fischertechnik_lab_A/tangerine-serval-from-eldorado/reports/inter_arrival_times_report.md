# Inter-Arrival Times Report — Fischertechnik Lab

## 1. Overview

Arrival times were extracted from the cleaned event log using the earliest `scheduled` transition per case (18 cases total, including 4 right-censored cases). The arrival process exhibits a clear **two-regime burst pattern**: an initial near-simultaneous burst of 8 cases, followed by 6 steady-state bursts separated by long gaps.

## 2. Data Source

- **Event log:** `eventlog_cleaned.parquet` (576 rows, 192 activity instances, 18 cases)
- **Arrival timestamp:** `time:timestamp` of the first `scheduled` transition per case
- **Cases included:** All 18 cases (right-censored cases retained as arrivals are fully observed)

## 3. Overall Inter-Arrival Time Statistics

| Statistic | Value |
|-----------|-------|
| Cases | 18 |
| Time span | 2282.2 s (~38 min) |
| Mean IAT | 134.2 s |
| Std dev | 242.8 s |
| Coefficient of variation | 1.81 |
| Min IAT | 0.51 s |
| Median IAT | 2.0 s |
| Max IAT | 800.0 s |

The high CV (1.81) and bimodal distribution (many near-zero IATs mixed with large gaps) confirm that a single renewal process is inappropriate. A two-regime burst model is required.

## 4. Regime Decomposition

### 4.1 Detection

- **Threshold:** 22.73 s (automatically determined via log-separation analysis)
- **Regime:** `two_regime` (log separation = 0.932, gap-to-burst ratio = 237.5)
- **Bursts detected:** 7 (1 initial burst of 8, 6 steady-state bursts)

### 4.2 Phase 1 — Initial Burst (First 8 Cases)

| Statistic | Value |
|-----------|-------|
| Cases | 8 (WF_101_30, WF_102_31, WF_103_29, WF_105_21, WF_1106_21, WF_1107_16, WF_108_17, WF_109_15) |
| Burst size | 8 |
| Within-burst IATs (n=7) | 0.0, 1.0, 1.0, 0.0, 0.0, 0.0, 0.0 s |
| Mean within-burst IAT | 0.29 s |
| Duration of burst | ~6.9 s |

The initial 8 cases arrive nearly simultaneously (within ~7 seconds), representing a warm-start batch load.

### 4.3 Phase 2 — Steady-State (Remaining 10 Cases)

Six bursts in steady-state with the following structure:

| Burst | Cases | Size | Gap from Previous (s) |
|-------|-------|------|----------------------|
| 1 | WF_104_20 | 1 | 633.0 |
| 2 | WF_1106_22 | 1 | 800.0 |
| 3 | WF_103_30, WF_105_22 | 2 | 317.0 |
| 4 | WF_101_31, WF_102_32 | 2 | 139.0 |
| 5 | WF_1107_17, WF_104_21, WF_108_18 | 3 | 93.0 |
| 6 | WF_109_16 | 1 | 280.0 |

#### Gap IATs (between bursts)

| Statistic | Value |
|-----------|-------|
| n | 6 |
| Values (s) | 633.0, 800.0, 317.0, 139.0, 93.0, 280.0 |
| Mean | 377.5 s |
| Std dev | 280.9 s |
| CV | 0.74 |
| Min | 93.0 s |
| Max | 800.0 s |

#### Within-Burst IATs (all bursts combined)

| Statistic | Value |
|-----------|-------|
| n | 11 |
| Mean | 1.59 s |
| Std dev | 1.44 s |
| CV | 0.91 |
| Min | 0.51 s |
| Max | 5.53 s |

#### Burst Size Distribution

| Size | Count | Probability |
|------|-------|-------------|
| 1 | 3 | 0.429 |
| 2 | 2 | 0.286 |
| 3 | 1 | 0.143 |
| 8 | 1 | 0.143 |
| **Mean** | | **2.57** |

## 5. Chosen Model

**Model:** `two_regime_bursts`

**Rationale:**
- The extraction tool detected a clear two-regime structure (CV = 1.81, gap-to-burst ratio = 237.5)
- The `control_policies.release_rule` is "open (bursty releases)" — no WIP cap
- A renewal process would be inappropriate given the bimodal IAT distribution
- The burst decomposition cleanly separates within-burst timing (~1.6 s) from between-burst gaps (~377 s)

### 5.1 Model Parameters (written to spec)

**Burst size (categorical):**
- Values: [1, 2, 3, 8]
- Probabilities: [0.4286, 0.2857, 0.1429, 0.1429]
- n = 7 bursts

**Intra-burst IAT (empirical quantiles):**
- Mean: 1.59 s, n = 11 observations
- Quantiles preserved for simulation sampling

**Inter-burst gap (triangular):**
- Mode: 0.292 (relative), loc = 93.4 s, scale = 706.6 s
- Mean: 377.5 s, n = 6 observations

## 6. Caveats

1. **Small sample:** Only 7 bursts and 6 gap observations; the gap distribution (triangular) is a best-fit approximation with limited statistical power.
2. **Initial burst anomaly:** The first burst of 8 cases is atypical (warm-start loading) and may not repeat in steady-state operation.
3. **Right-censored cases:** 4 cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are right-censored for routing but included here as their arrivals are fully observed.
