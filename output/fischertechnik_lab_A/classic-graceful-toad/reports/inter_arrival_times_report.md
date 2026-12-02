# Inter-Arrival Times Report — Fischertechnik Lab A

## 1. Overview

This report documents the extraction of inter-arrival times (IATs) for the case release process. Cases arrive in bursty clusters rather than as a steady stream. The analysis identifies two distinct regimes: **intra-burst** (within-cluster) and **inter-burst** (between-cluster) inter-arrival times.

**Data source:** `eventlog_cleaned.parquet`
**Case column:** `case`
**Timestamp column:** `time:timestamp` (earliest timestamp per case = arrival time)
**Excluded cases:** WF_104_21, WF_108_18, WF_109_16 (right-censored)
**Cases analyzed:** 15 (14 inter-arrival intervals)
**Observation window:** 1993.8 seconds

## 2. Overall IAT Statistics (No Gaps Removed)

| Statistic | Value |
|---|---|
| Number of cases | 15 |
| Number of IATs | 14 |
| Mean IAT | 142.41 s |
| Std dev | 261.13 s |
| CV | 1.83 |
| Median | 1.57 s |
| Min | 0.51 s |
| Max | 799.96 s |

The high coefficient of variation (CV = 1.83) and the large gap between median (1.57 s) and mean (142.41 s) indicate a **bimodal** inter-arrival process — cases arrive in tight clusters separated by long idle periods.

## 3. Regime Decomposition

The `extract_inter_arrival_times` tool detected a **two-regime** structure with a separation threshold of 14.84 s (log separation = 0.95, gap-to-burst ratio = 358.8).

### 3.1 Intra-Burst IATs (Within-Cluster)

| Statistic | Value |
|---|---|
| Count | 9 |
| Mean | 1.11 s |
| Std dev | 0.61 s |
| CV | 0.55 |
| Median | 0.90 s |
| Min | 0.51 s |
| Max | 2.36 s |

Cases within a burst arrive ~1.1 s apart on average, with low variability (CV = 0.55).

**Fitted distribution:** Triangular
- `loc` (min): 0.51 s
- `scale` (range): 1.85 s → max = 2.36 s
- `c` (mode position): 0.21 → mode ≈ 0.90 s

### 3.2 Inter-Burst Gaps (Between-Cluster)

| Statistic | Value |
|---|---|
| Count | 5 |
| Mean | 396.77 s |
| Std dev | 309.53 s |
| CV | 0.78 |
| Median | 317.88 s |
| Min | 93.41 s |
| Max | 799.96 s |

Gaps between bursts average ~397 s (~6.6 min), with moderate variability (CV = 0.78).

**Fitted distribution:** Triangular
- `loc` (min): 93.41 s
- `scale` (range): 706.55 s → max = 799.96 s
- `c` (mode position): 0.32 → mode ≈ 320.5 s

### 3.3 Burst Size Distribution

| Statistic | Value |
|---|---|
| Number of bursts | 6 |
| Mean burst size | 2.5 |
| Burst sizes observed | [8, 1, 1, 2, 2, 1] |

**Fitted distribution:** Categorical
- P(size=1) = 0.50
- P(size=2) = 0.33
- P(size=8) = 0.17

## 4. Chosen Arrival Model

**Model:** `two_regime_bursts`

**Rationale:**
- The regime detection algorithm identified a clear two-regime structure (log separation = 0.95, gap-to-burst ratio = 358.8).
- The overall CV (1.83) is far above 1.0, inconsistent with a simple renewal process.
- The `control_policies.release_rule` is "open (bursty releases)" — no WIP cap.
- A renewal model would require a single distribution to capture both the ~1 s intra-burst and ~400 s inter-burst timescales, which would be a poor fit.

**Simulation implementation:**
1. Sample a burst size from the categorical distribution {1, 2, 8}.
2. Generate cases within the burst spaced by intra-burst IATs (triangular).
3. Wait for an inter-burst gap (triangular) before the next burst.

## 5. Spec Section Written

The `arrivals` section of `simulation_spec.json` has been written with:

```json
{
  "model": "two_regime_bursts",
  "burst_size": {
    "family": "categorical",
    "values": [1, 2, 8],
    "probs": [0.5, 0.3333, 0.1667],
    "n": 6,
    "source": "extract_inter_arrival_times"
  },
  "intra_burst_iat": {
    "family": "triang",
    "params": {"c": 0.209064, "loc": 0.509594, "scale": 1.849395},
    "n": 9,
    "source": "extract_inter_arrival_times"
  },
  "inter_burst_gap": {
    "family": "triang",
    "params": {"c": 0.317696, "loc": 93.406176, "scale": 706.550449},
    "n": 5,
    "source": "extract_inter_arrival_times"
  }
}
```

## 6. Caveats

1. **Small sample:** Only 6 bursts and 5 inter-burst gaps were observed. The burst size distribution and inter-burst gap parameters have low confidence.
2. **Burst of 8:** One burst contained 8 cases (the first burst). This is an outlier relative to the other bursts (sizes 1–2). The categorical distribution captures it, but its probability estimate (0.17) is based on a single observation.
3. **Triangular fits:** With n=9 (intra) and n=5 (inter), triangular distributions are used as simple parametric approximations. More data would allow better distribution fitting.
