# Inter-Arrival Times Report — Fischertechnik Lab B

**Phase:** 4b — Inter-Arrival Times Extraction
**Dataset:** 38 workpiece cases, 1,383 event log rows
**Observation window:** ~5,189 s (~86 min of active arrivals)
**Extraction tool:** `extract_inter_arrival_times`

---

## 1. Overview

Arrival times are defined as the earliest `time:timestamp` per case (first `/hbw/unload` activity). All 38 cases are included, including 3 failure-only cases, as these represent genuine system inputs. No cases were excluded (no left/right censoring detected).

---

## 2. Global Inter-Arrival Time Statistics

| Statistic | Value |
|---|---|
| Cases | 38 |
| Inter-arrival intervals | 37 |
| Time span | 5,189.38 s |
| Mean IAT | 140.25 s |
| Std dev | 280.42 s |
| Coefficient of variation (CV) | 1.999 |
| Median | 3.19 s |
| Min | 0.56 s |
| Max | 1,336.65 s |
| Zero IATs | 0 |

**Interpretation:** The very high CV (~2.0) and the large gap between median (3.19 s) and mean (140.25 s) indicate a **bimodal arrival process**: short intra-burst intervals mixed with long inter-burst gaps. A single renewal distribution would be inappropriate.

---

## 3. Regime Decomposition

The tool identified a **two-regime** structure using a threshold of **17.85 s** (IQR-based separation).

| Metric | Value |
|---|---|
| Regime classification | **two_regime** |
| Log separation | 0.882 |
| Gap-to-burst ratio | 161.5× |
| Threshold | 17.85 s |

### 3.1 Intra-Burst IATs (within bursts)

| Statistic | Value |
|---|---|
| Count | 24 intervals |
| Mean | 2.44 s |
| Std dev | 2.38 s |
| CV | 0.975 |
| Median | 1.44 s |
| Min | 0.56 s |
| Max | 9.87 s |

### 3.2 Inter-Burst Gaps (between bursts)

| Statistic | Value |
|---|---|
| Count | 13 gaps |
| Mean | 394.67 s |
| Std dev | 357.47 s |
| CV | 0.906 |
| Median | 294.14 s |
| Min | 32.27 s |
| Max | 1,336.65 s |

### 3.3 Burst Size Distribution

| Statistic | Value |
|---|---|
| Number of bursts | 14 |
| Mean burst size | 2.71 cases |
| Burst sizes (in order) | [4, 9, 4, 5, 1, 1, 1, 1, 6, 1, 1, 1, 2, 1] |
| Min burst size | 1 |
| Max burst size | 9 |

**Burst size frequency:**

| Size | Count | Probability |
|---|---|---|
| 1 | 8 | 57.1% |
| 2 | 1 | 7.1% |
| 4 | 2 | 14.3% |
| 5 | 1 | 7.1% |
| 6 | 1 | 7.1% |
| 9 | 1 | 7.1% |

---

## 4. Chosen Arrival Model

**Model:** `two_regime_bursts`

**Rationale:**
- The `extract_inter_arrival_times` tool classified the regime as `two_regime` with a gap-to-burst ratio of 161.5× and log separation of 0.882.
- The control policy `release_rule` is "open (bursty releases)" — no WIP cap.
- The high CV (1.999) and bimodal distribution (median 3.19 s vs. mean 140.25 s) confirm that a single renewal process would misrepresent the arrival dynamics.
- The compound burst model captures both the short intra-burst spacing (~2.4 s) and the long inter-burst gaps (~395 s).

**Spec parameters written to `arrivals` section:**

| Parameter | Family | Key Values | Source |
|---|---|---|---|
| `burst_size` | categorical | values=[1,2,4,5,6,9], probs=[0.5714, 0.0714, 0.1429, 0.0714, 0.0714, 0.0714] | extract_inter_arrival_times (n=14) |
| `intra_burst_iat` | empirical_quantiles | mean=2.44 s, 21 quantiles | extract_inter_arrival_times (n=24) |
| `inter_burst_gap` | empirical_quantiles | mean=394.67 s, 21 quantiles | extract_inter_arrival_times (n=13) |

---

## 5. Simulation Implementation Notes

The arrival process should be implemented as:

1. **Generate inter-burst gap** from `inter_burst_gap` distribution → wait this duration
2. **Generate burst size** from `burst_size` categorical distribution → determine how many cases arrive in this burst
3. **For each case in burst** (except the first), generate an **intra-burst IAT** from `intra_burst_iat` distribution → wait this duration before releasing the next case
4. Repeat from step 1

This preserves the observed bursty arrival pattern without replaying observed timestamps.

---

## 6. Data Quality Notes

- **No censored cases:** All 38 cases have complete arrival timestamps within the observation window.
- **No zero IATs:** All inter-arrival intervals are positive (min = 0.56 s).
- **Small sample caution:** Only 13 inter-burst gaps and 24 intra-burst IATs were observed. The empirical quantile distributions preserve the observed variability without parametric assumptions. For longer simulation runs, these distributions should be validated against additional data.
