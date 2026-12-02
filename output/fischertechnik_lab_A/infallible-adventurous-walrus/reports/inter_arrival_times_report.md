# Inter-Arrival Times Report — Fischertechnik Lab A

## 1. Overview

- **Total cases observed:** 18
- **Observation window:** 2021-07-06 15:08:27 – 15:46:30 UTC (≈ 2282 s)
- **Arrival timestamp column:** `time:timestamp` (first `scheduled` lifecycle transition per case)
- **Censored cases excluded:** None (all 18 cases have observable release timestamps)

## 2. Overall Inter-Arrival Time Statistics (No Gaps Removed)

| Statistic | Value |
|-----------|-------|
| Number of IATs | 17 |
| Mean | 134.25 s |
| Std Dev | 242.76 s |
| Coefficient of Variation | 1.81 |
| Min | 0.51 s |
| Median | 2.00 s |
| Max | 799.96 s |

The high CV (1.81) and bimodal distribution (many near-zero IATs mixed with large gaps) indicate a **two-regime arrival process**: bursts of near-simultaneous releases separated by long idle periods.

## 3. Two-Phase Decomposition

### 3.1 Initial Burst (Cases 1–8)

The first 8 cases arrive within a ~7-second window at system start:

| Case | Arrival Time | IAT (s) |
|------|-------------|---------|
| WF_101_30 | 15:08:27.91 | — |
| WF_102_31 | 15:08:28.82 | 0.91 |
| WF_103_29 | 15:08:30.48 | 1.66 |
| WF_105_21 | 15:08:31.96 | 1.48 |
| WF_1106_21 | 15:08:32.60 | 0.64 |
| WF_1107_16 | 15:08:33.41 | 0.81 |
| WF_108_17 | 15:08:33.92 | 0.51 |
| WF_109_15 | 15:08:34.82 | 0.90 |

**Initial burst IAT statistics:**
- n = 7 IATs
- Mean = 0.99 s
- Std = 0.39 s
- Range: 0.51 – 1.66 s
- Fitted: Exponential(scale=0.9865)

### 3.2 Steady-State Phase (Cases 9–18)

After a 633 s gap, the remaining 10 cases arrive in 7 bursts:

| Burst | Cases | Size | Gap from Previous (s) | Within-Burst IATs (s) |
|-------|-------|------|----------------------|----------------------|
| 1 | WF_104_20 | 1 | 633.50 | — |
| 2 | WF_1106_22 | 1 | 800.00 | — |
| 3 | WF_103_30, WF_105_22 | 2 | 317.87 | 2.36 |
| 4 | WF_101_31, WF_102_32 | 2 | 139.11 | 0.69 |
| 5 | WF_1107_17, WF_104_21, WF_108_18 | 3 | 93.41 | 5.53, 2.00 |
| 6 | WF_109_16 | 1 | 280.91 | — |

**Steady-state within-burst IAT statistics:**
- n = 4 IATs
- Mean = 2.64 s
- Std = 1.78 s
- Range: 0.69 – 5.53 s
- Fitted: Exponential(scale=2.6444)

**Steady-state between-burst gap statistics:**
- n = 6 gaps
- Mean = 377.46 s
- Std = 256.39 s
- Range: 93.41 – 799.96 s
- Fitted: Lognormal(s=0.7608, scale=289.44)

**Burst size distribution:**
- Size 1: 4/7 (57.1%)
- Size 2: 2/7 (28.6%)
- Size 3: 1/7 (14.3%)
- Mean = 1.57 cases per burst

## 4. Chosen Arrival Model

**Model:** `two_regime_bursts`

**Rationale:**
1. The `extract_inter_arrival_times` tool detected a clear two-regime structure (CV = 1.81, gap-to-burst ratio = 237.5×).
2. The initial burst of 8 cases is a one-time startup condition, modeled separately.
3. Steady-state arrivals follow a bursty pattern: categorical burst sizes, exponential within-burst IATs, and lognormal between-burst gaps.
4. No WIP-capped or completion-triggered release mechanism was detected (`control_policies.release_rule = "open (bursty releases)"`).

**Spec parameters (written to `arrivals` section):**

| Parameter | Family | Parameters | Mean | n |
|-----------|--------|-----------|------|---|
| Initial burst size | Fixed | — | 8 | — |
| Initial burst IAT | expon | scale=0.9865 | 0.99 s | 7 |
| Steady-state burst size | categorical | {1: 0.571, 2: 0.286, 3: 0.143} | 1.57 | 7 |
| Within-burst IAT | expon | scale=2.6444 | 2.64 s | 4 |
| Between-burst gap | lognorm | s=0.7608, scale=289.44 | 377.46 s | 6 |

## 5. Caveats

- **Small sample sizes:** Within-burst IATs (n=4) and between-burst gaps (n=6) are based on limited observations. Distribution fits should be validated with additional data.
- **Initial burst:** The first 8-case burst may reflect a specific startup procedure rather than a repeatable pattern. It is modeled separately and should not be repeated in steady-state simulation.
- **Gap variability:** The lognormal fit for gaps has high variance (CV ≈ 0.68). The minimum gap (93 s) and maximum gap (800 s) span nearly an order of magnitude.
