# Inter-Arrival Times Report — Miniature Fluorescent Myna (Fischertechnik Lab C)

## 1. Overview

This report documents the extraction of inter-arrival times (IATs) for the case release process. Cases enter the system via `/hbw/unload` at the `hbw_2` resource. There is a **single global arrival process**: one order stream enters, then cases are routed to one of 9 process-model variants according to variant proportions.

**Data source:** `eventlog_cleaned.parquet` — 37 cases, 379 activity instances.
**Release timestamp:** Earliest `time:timestamp` per case (first `start` transition of `/hbw/unload`).
**Censored cases:** None (initial WIP = 0, all 37 cases are valid observations).

---

## 2. Overall Inter-Arrival Statistics (No Gaps Removed)

| Statistic | Value |
|-----------|-------|
| Total cases | 37 |
| Total IATs (n-1) | 36 |
| Observation span | 4656.44 s (~77.6 min) |
| Mean IAT | 129.35 s |
| Std dev | 264.36 s |
| Coefficient of variation (CV) | 2.04 |
| Median IAT | 1.64 s |
| Min IAT | 0.51 s |
| Max IAT | 989.28 s |
| Zero IATs | 0 |

The very high CV (2.04) and the large gap between median (1.64 s) and mean (129.35 s) indicate a **bimodal arrival process**: short inter-arrival times within bursts and long gaps between bursts.

---

## 3. Regime Decomposition

The automated decomposition (threshold = 23.26 s, log-separation = 0.888) identifies **two distinct regimes**:

### 3.1 Within-Burst IATs (25 observations)

| Statistic | Value |
|-----------|-------|
| Count | 25 |
| Mean | 1.97 s |
| Std dev | 3.11 s |
| CV | 1.57 |
| Median | 1.08 s |
| Min | 0.51 s |
| Max | 16.25 s |

Cases within a burst arrive very quickly, typically within 1–2 seconds of each other.

### 3.2 Between-Burst Gaps (11 observations)

| Statistic | Value |
|-----------|-------|
| Count | 11 |
| Mean | 418.83 s (~6.98 min) |
| Std dev | 334.42 s |
| CV | 0.80 |
| Median | 416.82 s |
| Min | 33.30 s |
| Max | 989.28 s |

Gaps between bursts average ~7 minutes, with substantial variability (CV = 0.80).

### 3.3 Burst Sizes (12 bursts)

| Statistic | Value |
|-----------|-------|
| Number of bursts | 12 |
| Mean burst size | 3.08 |
| Burst size distribution | [9, 1, 5, 5, 2, 2, 2, 1, 1, 5, 1, 3] |
| Categorical probs | {1: 0.333, 2: 0.250, 3: 0.083, 5: 0.250, 9: 0.083} |

One burst contains 9 cases (the initial burst at system startup). The remaining 11 bursts range from 1–5 cases.

### 3.4 Regime Separation Quality

- **Gap-to-burst ratio:** 212.2× (gap mean / burst mean)
- **Log separation:** 0.888 (well-separated regimes)
- **Detection threshold:** 23.26 s (automatically computed)

The large gap-to-burst ratio and clear log separation confirm the two-regime model is appropriate.

---

## 4. Chosen Arrival Model

**Model: `two_regime_bursts`**

**Rationale:**
1. The CV of 2.04 far exceeds the threshold for a simple renewal process.
2. The automated decomposition finds two well-separated regimes (log separation = 0.888).
3. The gap-to-burst ratio of 212× confirms distinct burst and gap processes.
4. The `control_policies.release_rule` is "open (bursty releases)" — not WIP-capped.
5. 12 bursts of mean size 3.08 cases, spaced ~419 s apart, with intra-burst spacing of ~2 s.

### 4.1 Model Parameters (written to spec `arrivals`)

| Component | Family | Parameters | Source |
|-----------|--------|------------|--------|
| `burst_size` | categorical | values=[1,2,3,5,9], probs=[0.333, 0.250, 0.083, 0.250, 0.083] | extract_inter_arrival_times (n=12) |
| `intra_burst_iat` | empirical_quantiles | mean=1.97 s, 21 quantiles | extract_inter_arrival_times (n=25) |
| `inter_burst_gap` | empirical_quantiles | mean=418.83 s, 21 quantiles | extract_inter_arrival_times (n=11) |

---

## 5. Important Notes

1. **No gaps removed:** The long gaps between bursts are part of the arrival process. Removing them would overstate the arrival rate. The two-regime model preserves both regimes.

2. **Small sample size:** Only 12 bursts and 11 gap observations. Distribution fitting is constrained; empirical quantiles are used to preserve the observed distribution shape without parametric assumptions.

3. **Initial burst:** The first burst contains 9 cases, which may reflect system startup behavior. This is included in the burst size distribution as observed.

4. **Not completion-triggered:** Only 8.1% of releases occur within 5 s of a completion. The process is modeled as an open release, not a closed-loop WIP-controlled system.

5. **No trace replay:** The model uses fitted distributions (empirical quantiles + categorical), not observed timestamps. Simulation will generate stochastic arrivals matching the observed statistical properties.
