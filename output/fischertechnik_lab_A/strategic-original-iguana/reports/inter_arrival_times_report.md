# Inter-Arrival Times Report

## 1. Overview

This report documents the extraction of inter-arrival times (IAT) between case releases from the cleaned event log. The arrival process is modeled as a **two-regime burst process** (initial burst + steady-state arrivals with gaps).

| Attribute | Value |
|---|---|
| Total cases in log | 18 |
| Cases excluded (censored) | 4 (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) |
| Cases used for IAT analysis | 14 |
| Inter-arrival intervals | 13 |
| Time span | ~1900 s (31.7 min) |

## 2. Extraction Method

- **Arrival time per case:** Earliest `time:timestamp` where `lifecycle:transition = 'scheduled'` and `lifecycle:state = 'scheduled'`.
- **Grouping:** By `case` column; earliest timestamp per case taken as release time.
- **Sorting:** Cases ordered chronologically by release time.
- **IAT computation:** Difference between consecutive case release times.
- **Excluded cases:** WF_104_21, WF_108_18, WF_109_16, WF_1107_17 (left-censored; in-progress at log start).

## 3. Overall IAT Statistics (No Gaps Removed)

| Statistic | Value |
|---|---|
| Mean IAT | 146.18 s |
| Std Dev | 271.39 s |
| Coefficient of Variation (CV) | 1.86 |
| Median | 1.48 s |
| Min | 0.51 s |
| Max | 799.96 s |
| Zero IATs | 0 |

The high CV (1.86 >> 1) indicates a highly variable arrival process with two distinct regimes: short intra-burst intervals and long inter-burst gaps.

## 4. Regime Decomposition

The algorithm detected a **two-regime** arrival pattern with a threshold of 18.12 s separating intra-burst IATs from inter-burst gaps.

### 4.1 Intra-Burst IATs (9 observations)

Short intervals between cases within the same burst.

| Statistic | Value |
|---|---|
| Count | 9 |
| Mean | 1.11 s |
| Std Dev | 0.61 s |
| CV | 0.55 |
| Median | 0.90 s |
| Min | 0.51 s |
| Max | 2.36 s |

### 4.2 Inter-Burst Gaps (4 observations)

Long intervals between bursts.

| Statistic | Value |
|---|---|
| Count | 4 |
| Mean | 472.61 s (7.9 min) |
| Std Dev | 299.00 s |
| CV | 0.63 |
| Median | 475.69 s |
| Min | 139.11 s |
| Max | 799.96 s |

### 4.3 Burst-Size Distribution (5 bursts)

| Burst Size | Frequency | Probability |
|---|---|---|
| 1 | 2 | 0.40 |
| 2 | 2 | 0.40 |
| 8 | 1 | 0.20 |
| **Mean** | **2.8** | |

Burst sizes observed: [8, 1, 1, 2, 2]. The first burst of 8 cases corresponds to the initial near-simultaneous release (Phase 1).

### 4.4 Regime Separation Quality

| Metric | Value |
|---|---|
| Log separation | 0.96 |
| Gap-to-burst ratio | 427.4 |

The large gap-to-burst ratio (427x) confirms clear separation between the two regimes.

## 5. Chosen Arrival Model

**Model: `two_regime_bursts`**

**Rationale:**
- The CV of 1.86 far exceeds 1.0, indicating a non-renewal process.
- The algorithm detected two distinct regimes with a clear threshold (18.12 s).
- The gap-to-burst ratio of 427 confirms that intra-burst and inter-burst intervals are well-separated.
- The extraction plan explicitly identifies a two-phase pattern: initial burst (8 cases) followed by steady-state arrivals.

### 5.1 Model Parameters

**Burst Size (categorical):**
- Values: [1, 2, 8]
- Probabilities: [0.4, 0.4, 0.2]
- Mean: 2.8

**Intra-Burst IAT (triangular):**
- Location (min): 0.51 s
- Mode offset: 0.21 (mode ≈ 0.72 s)
- Scale (range): 1.85 s (max ≈ 2.36 s)
- Mean: 1.11 s

**Inter-Burst Gap (triangular):**
- Location (min): 139.11 s
- Mode offset: 0.51 (mode ≈ 476.19 s)
- Scale (range): 660.85 s (max ≈ 799.96 s)
- Mean: 472.61 s

## 6. Notes

- The initial burst of 8 cases (Phase 1) is included in the burst-size distribution but represents a startup condition. In simulation, this can be modeled as an initial batch or as the first burst drawn from the distribution.
- The steady-state phase (Phase 2, cases 9–18) consists of 4 smaller bursts (sizes 1, 1, 2, 2) separated by gaps of 139–800 s.
- Triangular distributions are used for both intra-burst IAT and inter-burst gap due to small sample sizes (n=9 and n=4 respectively). These should be revisited with more data if available.
- Censored cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) were excluded as they were in-progress at log start and may have incomplete timing data.
