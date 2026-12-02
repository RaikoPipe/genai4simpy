# Inter-Arrival Time Analysis — Fischertechnik Lab C

## 1. Overview

| Metric | Value |
|---|---|
| Total cases (arrivals) | 37 |
| Observation window | 2021-07-01 18:48:23 → 20:05:59 UTC (~78 min) |
| Time span | 4656.4 s |
| Overall mean IAT | 129.3 s |
| Overall median IAT | 1.6 s |
| Overall CV | 2.04 |
| Detected regime | **Two-regime (bursty)** |

**Arrival times** are defined as the `time:timestamp` of the `scheduled` lifecycle event for the first activity (`/hbw/unload`) of each case. No censored cases were excluded (initial WIP = 0).

## 2. Regime Decomposition

The inter-arrival time distribution is highly bimodal (CV = 2.04, median = 1.6 s vs. mean = 129.3 s), indicating a bursty arrival process. The tool's automatic decomposition identified **two distinct regimes** separated by a data-driven threshold of **23.3 s** (log-separation = 0.888, gap-to-burst ratio = 212.2×).

### 2.1 Within-Burst IATs (intra-burst)

| Statistic | Value |
|---|---|
| Count | 25 |
| Mean | 1.97 s |
| Std | 3.11 s |
| CV | 1.57 |
| Median | 1.08 s |
| Min | 0.51 s |
| Max | 16.25 s |

Within-burst inter-arrival times are short (median ~1 s), reflecting rapid sequential release of cases within a batch. The distribution is stored as empirical quantiles (n=25).

### 2.2 Between-Burst Gaps (inter-burst)

| Statistic | Value |
|---|---|
| Count | 11 |
| Mean | 418.8 s (~7 min) |
| Std | 334.4 s |
| CV | 0.80 |
| Median | 416.8 s |
| Min | 33.3 s |
| Max | 989.3 s (~16.5 min) |

Gaps between bursts are long (mean ~7 min) with moderate variability (CV = 0.80). The small sample (n=11) limits parametric fitting; empirical quantiles are stored.

### 2.3 Burst Sizes

| Statistic | Value |
|---|---|
| Number of bursts | 12 |
| Mean burst size | 3.1 cases |
| Distribution | Categorical |

**Burst size distribution:**

| Size | Count | Probability |
|---|---|---|
| 1 | 4 | 0.333 |
| 2 | 3 | 0.250 |
| 3 | 1 | 0.083 |
| 5 | 3 | 0.250 |
| 9 | 1 | 0.083 |

The observed burst sizes are: `[9, 1, 5, 5, 2, 2, 2, 1, 1, 5, 1, 3]`.

The first burst (size 9) is notably large and contains one representative from each of the 9 variants. This likely represents the initial system loading. The remaining 11 bursts have sizes 1–5.

## 3. Variant Mix at Arrival

| Variant | Count | Probability |
|---|---|---|
| WF_1106 | 6 | 0.162 |
| WF_102 | 5 | 0.135 |
| WF_103 | 5 | 0.135 |
| WF_101 | 4 | 0.108 |
| WF_105 | 4 | 0.108 |
| WF_1107 | 4 | 0.108 |
| WF_104 | 3 | 0.081 |
| WF_108 | 3 | 0.081 |
| WF_109 | 3 | 0.081 |

9 distinct variants observed. WF_1106 is the most frequent (16.2%), while WF_104, WF_108, and WF_109 are the least frequent (8.1% each).

## 4. Chosen Arrival Model

**Model: `two_regime_bursts`**

Rationale:
- The automatic regime detection identified a clear two-regime structure (CV = 2.04, gap-to-burst ratio = 212×).
- The control policy confirms `release_rule: "open (bursty releases)"`.
- A simple renewal process would be inappropriate given the extreme bimodality of the IAT distribution.

The simulation should generate arrivals as:
1. Sample a gap from the inter-burst gap distribution → wait
2. Sample a burst size from the categorical distribution
3. For each case in the burst, sample an intra-burst IAT and release the case

## 5. Assumptions and Limitations

1. **Small sample sizes:** Only 12 bursts (11 gaps) and 25 within-burst IATs. Empirical quantiles are stored rather than fitted parametric distributions.
2. **First burst (size 9):** May represent initial system loading rather than a typical burst. The simulation designer may wish to treat the first burst separately (e.g., as an initial batch) and use the remaining 11 bursts for the gap/size distributions.
3. **No censored cases:** All 37 cases arrived during the observation window (initial WIP = 0).
4. **Burst threshold:** The tool used a data-driven threshold of 23.3 s (not the 30 s heuristic from the extraction plan). This is justified by the clear separation in the log-IAT histogram.
5. **Variant independence:** Variant assignment is modeled as independent of burst membership. No evidence of variant-specific burst patterns was detected (sample too small to confirm).
