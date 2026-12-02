# Inter-Arrival Times Report — Fischertechnik Lab A

## 1 Overview

This report documents the extraction of the arrival (release) process for the Fischertechnik Lab A simulation model. The arrival process is characterised by a **two-regime burst model**: cases arrive in bursts separated by long idle gaps.

- **Data source:** `eventlog_cleaned.parquet`
- **Cases analysed:** 14 (4 excluded as left-censored/incomplete: `WF_104_21`, `WF_108_18`, `WF_109_16`, `WF_1107_17`)
- **Observation window span:** 1900.39 s (~31.7 min)
- **Total inter-arrival intervals:** 13

## 2 Overall Inter-Arrival Time Statistics

| Statistic | Value (seconds) |
|-----------|-----------------|
| Mean | 146.18 |
| Std Dev | 271.39 |
| CV | 1.86 |
| Min | 0.51 |
| Median | 1.48 |
| Max | 799.96 |

The high coefficient of variation (CV = 1.86) and the large gap between median (1.48 s) and mean (146.18 s) indicate a **bimodal** inter-arrival distribution — short within-burst gaps mixed with long inter-burst gaps.

## 3 Regime Decomposition

The `extract_inter_arrival_times` tool identified a **two-regime** structure using a threshold of **18.12 s** (log-separation = 0.962, gap-to-burst ratio = 427.4).

### 3.1 Within-Burst IATs (Intra-Burst)

| Statistic | Value (seconds) |
|-----------|-----------------|
| Count (n) | 9 |
| Mean | 1.11 |
| Std Dev | 0.61 |
| CV | 0.55 |
| Min | 0.51 |
| Median | 0.90 |
| Max | 2.36 |

Within-burst inter-arrival times are short (mean ~1.1 s), consistent with near-simultaneous case releases.

### 3.2 Inter-Burst Gaps

| Statistic | Value (seconds) |
|-----------|-----------------|
| Count (n) | 4 |
| Mean | 472.61 |
| Std Dev | 299.00 |
| CV | 0.63 |
| Min | 139.11 |
| Median | 475.69 |
| Max | 799.96 |

Inter-burst gaps are long (mean ~473 s ≈ 7.9 min), representing idle periods between arrival bursts.

### 3.3 Burst-Size Distribution

| Statistic | Value |
|-----------|-------|
| Number of bursts | 5 |
| Burst sizes | [8, 1, 1, 2, 2] |
| Mean burst size | 2.8 |

The first burst contains 8 cases (initial warm-up burst). The remaining 4 steady-state bursts have sizes [1, 1, 2, 2] with mean 1.5.

## 4 Chosen Arrival Model

**Model:** `two_regime_bursts`

**Rationale:**
- The CV of 1.86 far exceeds the threshold for a simple renewal process.
- The tool's regime detection found clear two-regime separation (log-separation = 0.962).
- The gap-to-burst ratio of 427.4 confirms distinct within-burst and inter-burst timescales.
- The extraction plan explicitly specifies a two-phase arrival model.
- `control_policies.release_rule` is "open (bursty releases)" — no WIP cap.

### 4.1 Model Parameters

| Component | Distribution | Parameters | Mean | n |
|-----------|-------------|------------|------|---|
| **Burst size** | Categorical | values=[1, 2, 8], probs=[0.4, 0.4, 0.2] | 2.8 | 5 |
| **Intra-burst IAT** | Triangular | a=0.51, b=2.36, c=0.72 | 1.11 | 9 |
| **Inter-burst gap** | Triangular | a=139.11, b=800.0, c=475.69 | 472.61 | 4 |

### 4.2 Notes on Distribution Choice

- **Triangular distributions** were selected by the extraction tool for both intra-burst IAT and inter-burst gap. These are appropriate given the small sample sizes (n=9 and n=4 respectively) and provide bounded support.
- **Burst size** is modelled as a categorical distribution over the observed values {1, 2, 8}. The value 8 appears once (the initial burst); steady-state bursts are predominantly size 1 or 2.
- The initial burst of 8 cases is included in the burst_size distribution rather than modelled separately, as the categorical distribution captures it with probability 0.2.

## 5 Simulation Spec

The `arrivals` section of the simulation spec has been written with the parameters above. See `simulation_spec.json` for the full specification.

## 6 Caveats

1. **Small sample sizes:** Only 4 inter-burst gaps and 9 intra-burst IATs were observed. The triangular distribution parameters should be validated with additional data if available.
2. **Initial burst:** The first burst of 8 cases may represent a warm-up/start-up condition rather than a typical steady-state arrival pattern. Modelers may wish to treat this separately in simulation initialisation.
3. **Excluded cases:** 4 incomplete cases were excluded from analysis. These are right-censored and would not affect the arrival process estimation, but they reduce the total sample size.
