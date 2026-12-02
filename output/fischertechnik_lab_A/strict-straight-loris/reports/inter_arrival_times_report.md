# Inter-Arrival Times Report

## 1. Overview

| Property | Value |
|---|---|
| Source | `eventlog_cleaned.parquet` |
| Cases used | 15 (3 right-censored excluded: WF_104_21, WF_108_18, WF_109_16) |
| Inter-arrival times computed | 14 |
| Time span | 1993.80 s (~33.2 min) |
| Arrival model | **Two-regime burst model** |

## 2. Methodology

### 2.1 Arrival Time Definition

Case arrival time = earliest `time:timestamp` where `lifecycle:transition = 'scheduled'` and `lifecycle:state = 'assigned'`, grouped by `case`. This captures the release/scheduling of each case into the system, not the service start at the first resource (which is delayed by queueing).

### 2.2 Exclusions

Three right-censored cases excluded from estimation:
- **WF_104_21** — cut by window end
- **WF_108_18** — cut by window end
- **WF_109_16** — cut by window end

These cases may have left-censored arrival times (already in system at window start) and are excluded per the extraction plan.

### 2.3 Computation

1. Extract earliest scheduled timestamp per case
2. Sort chronologically
3. Compute consecutive differences (inter-arrival times)
4. Apply two-regime decomposition (burst vs. gap) using automated threshold detection

## 3. Global Inter-Arrival Statistics (No Gaps Removed)

| Statistic | Value |
|---|---|
| N (IATs) | 14 |
| Mean | 142.41 s |
| Std Dev | 261.13 s |
| CV | 1.83 |
| Median | 1.57 s |
| Min | 0.51 s |
| Max | 799.96 s |

**Interpretation:** The very high CV (1.83) and the large gap between median (1.57 s) and mean (142.41 s) indicate a strongly bimodal arrival process. The median is pulled down by intra-burst IATs, while the mean is inflated by inter-burst gaps. This is characteristic of bursty arrivals.

## 4. Two-Regime Decomposition

The automated decomposition identifies **two distinct regimes** separated by a threshold of **14.84 s**:

| Regime | N | Mean (s) | Std (s) | CV | Median (s) | Min (s) | Max (s) |
|---|---|---|---|---|---|---|---|
| **Intra-burst IAT** | 9 | 1.11 | 0.61 | 0.55 | 0.90 | 0.51 | 2.36 |
| **Inter-burst gap** | 5 | 396.77 | 309.53 | 0.78 | 317.88 | 93.41 | 799.96 |

### 4.1 Regime Separation Quality

| Metric | Value |
|---|---|
| Log separation | 0.95 |
| Gap-to-burst ratio | 358.8× |

The gap-to-burst ratio of 358.8× confirms strong separation between the two regimes. Inter-burst gaps are ~359× longer than intra-burst IATs.

### 4.2 Burst Size Distribution

| Burst Size | Count | Probability |
|---|---|---|
| 1 | 3 | 0.50 |
| 2 | 2 | 0.33 |
| 8 | 1 | 0.17 |
| **Mean** | — | **2.50** |
| **Total bursts** | **6** | — |

The first burst contains 8 cases (the initial near-simultaneous burst noted in the extraction plan). The remaining 5 bursts are small (1–2 cases each).

## 5. Chosen Arrival Model

### 5.1 Model: `two_regime_bursts`

**Rationale:**
- CV = 1.83 (highly variable, inconsistent with simple renewal)
- Two-regime decomposition finds clear separation (log separation = 0.95, gap-to-burst ratio = 358.8×)
- Release rule is "open (bursty releases)" — no WIP cap observed
- 6 bursts with varying sizes (1, 2, or 8 cases)

### 5.2 Model Parameters

#### Burst Size (categorical)

| Size | Probability |
|---|---|
| 1 | 0.5000 |
| 2 | 0.3333 |
| 8 | 0.1667 |

- **Mean:** 2.50 cases per burst
- **N:** 6 observed bursts
- **Source:** `extract_inter_arrival_times`

#### Intra-Burst IAT (triangular)

Cases within a burst arrive with short spacing:

| Parameter | Value |
|---|---|
| Family | Triangular |
| Lower bound (loc) | 0.51 s |
| Mode (c) | 0.21 (relative position) |
| Range (scale) | 1.85 s |
| Upper bound | 2.36 s |
| Mean | 1.11 s |
| N | 9 observations |
| Source | `extract_inter_arrival_times` |

#### Inter-Burst Gap (triangular)

Gaps between bursts are long and variable:

| Parameter | Value |
|---|---|
| Family | Triangular |
| Lower bound (loc) | 93.41 s |
| Mode (c) | 0.32 (relative position) |
| Range (scale) | 706.55 s |
| Upper bound | 799.96 s |
| Mean | 396.77 s |
| N | 5 observations |
| Source | `extract_inter_arrival_times` |

### 5.3 Simulation Generation Logic

1. Sample a **burst size** K from the categorical distribution {1, 2, 8}
2. Generate K arrivals spaced by **intra-burst IAT** samples (triangular)
3. After the burst, wait for an **inter-burst gap** (triangular) before the next burst
4. Repeat

## 6. Limitations

| Issue | Impact |
|---|---|
| Small sample (15 cases, 6 bursts) | Low confidence in burst size distribution; the size-8 burst is a single observation |
| Triangular fits with few points | Intra-burst IAT (n=9) and inter-burst gap (n=5) are fitted with limited data |
| Initial burst (size 8) may not repeat | The first burst may reflect system startup rather than steady-state behavior |
| Right-censored cases excluded | 3 cases excluded; their arrival times are unknown |

## 7. Spec Section Written

The `arrivals` section of `simulation_spec.json` has been written with the two-regime burst model parameters. See the spec for exact parameter values.
