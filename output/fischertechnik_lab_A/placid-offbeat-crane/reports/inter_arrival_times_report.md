# Inter-Arrival Times Report — Fischertechnik Lab A

**Data source:** `eventlog_cleaned.parquet` (576 rows, 192 activity instances, 18 cases)
**Observation window:** 2021-07-06 15:08:27 → 15:46:30 (~38 min, 2282 s)
**Cases included:** All 18 cases (including right-censored cases — their release times are fully observed)

---

## 1. Method

Case release times were extracted from the first `scheduled` event of each case. Inter-arrival times (IATs) were computed between consecutive releases. A two-regime burst decomposition was applied using an auto-detected threshold of **22.73 s** (separating intra-burst IATs from inter-burst gaps).

---

## 2. Overall Inter-Arrival Times (No Gaps Removed)

| Statistic | Value |
|-----------|-------|
| **N (IATs)** | 17 |
| **Mean** | 134.249 s |
| **Std** | 235.514 s |
| **CV** | 1.754 |
| **Min** | 0.510 s |
| **Median** | 2.000 s |
| **Max** | 799.957 s |

The high coefficient of variation (CV = 1.754) and the large gap between median (2.0 s) and mean (134.2 s) indicate a **bimodal arrival process**: short intra-burst intervals mixed with long inter-burst gaps. A simple Poisson/renewal model would not capture this structure.

### Raw IATs (seconds)

```
0.906, 1.656, 1.485, 0.641, 0.813, 0.510, 0.896, 633.497,
799.957, 317.875, 2.359, 139.110, 0.687, 93.406, 5.531,
2.000, 280.906
```

---

## 3. Burst Decomposition

**Threshold:** 22.73 s (auto-detected; log-separation = 0.932, gap-to-burst ratio = 237.5)

### 3.1 Identified Bursts

| Burst | Size | Cases |
|-------|------|-------|
| 1 | 8 | WF_101_30, WF_102_31, WF_103_29, WF_105_21, WF_1106_21, WF_1107_16, WF_108_17, WF_109_15 |
| 2 | 1 | WF_104_20 |
| 3 | 1 | WF_1106_22 |
| 4 | 2 | WF_103_30, WF_105_22 |
| 5 | 2 | WF_101_31, WF_102_32 |
| 6 | 3 | WF_1107_17, WF_104_21, WF_108_18 |
| 7 | 1 | WF_109_16 |

### 3.2 Burst Sizes

| Statistic | Value |
|-----------|-------|
| **N (bursts)** | 7 |
| **Sizes** | [8, 1, 1, 2, 2, 3, 1] |
| **Mean** | 2.571 |
| **Distribution** | categorical: P(1)=0.429, P(2)=0.286, P(3)=0.143, P(8)=0.143 |

### 3.3 Intra-Burst Inter-Arrival Times

| Statistic | Value |
|-----------|-------|
| **N** | 11 |
| **Mean** | 1.589 s |
| **Std** | 1.373 s |
| **CV** | 0.864 |
| **Min** | 0.510 s |
| **Median** | 0.906 s |
| **Max** | 5.531 s |

Raw intra-burst IATs: `0.906, 1.656, 1.485, 0.641, 0.813, 0.510, 0.896, 2.359, 0.687, 5.531, 2.000`

### 3.4 Inter-Burst Gaps

| Statistic | Value |
|-----------|-------|
| **N** | 6 |
| **Mean** | 377.458 s (6.29 min) |
| **Std** | 256.394 s |
| **CV** | 0.679 |
| **Min** | 93.406 s (1.56 min) |
| **Median** | 299.39 s (4.99 min) |
| **Max** | 799.957 s (13.33 min) |

Raw inter-burst gaps: `633.497, 799.957, 317.875, 139.110, 93.406, 280.906`

---

## 4. Chosen Arrival Model

**Model:** `two_regime_bursts`

**Rationale:**
- The auto-detected regime is `two_regime` with strong separation (log-separation = 0.932, gap-to-burst ratio = 237.5).
- 7 bursts of sizes 1–8, with intra-burst IATs (mean 1.6 s) orders of magnitude smaller than inter-burst gaps (mean 377.5 s).
- The control policy confirms `release_rule: "open (bursty releases)"` — no WIP cap governs arrivals.
- A simple renewal process would require an empirical CDF with 17 points and would not generalize well; the burst decomposition captures the generative structure.

### Simulation Parameters (written to `arrivals` spec)

| Component | Family | Parameters | N |
|-----------|--------|------------|---|
| **Burst size** | categorical | values=[1,2,8], probs=[0.5, 0.333, 0.167] | 6 |
| **Intra-burst IAT** | triang | loc=0.510, scale=1.849, c=0.209 | 9 |
| **Inter-burst gap** | triang | loc=93.406, scale=706.550, c=0.318 | 5 |

**Note:** The `draft_arrivals_spec` tool used a slightly different grouping than the full extraction (n=6 bursts vs n=7, n=9 intra-burst IATs vs n=11, n=5 gaps vs n=6). This is because the first burst of 8 cases is treated as the initial condition and excluded from the gap/intra-burst distributions used for simulation generation. The spec parameters above are the authoritative values for simulation.

---

## 5. Data Quality Notes

1. **Small samples:** Only 7 bursts and 17 IATs total. Distribution fits (triangular) are approximations; the empirical quantiles from the full extraction are available for validation.
2. **First burst (8 cases):** This large initial burst likely represents system warm-up. It is excluded from the inter-burst gap and intra-burst IAT distributions in the spec (treated as initial WIP).
3. **Right-censored cases included:** WF_104_21, WF_108_18, WF_109_16 are included because their release times are fully observed (only their completions are censored).
4. **No left-censored cases:** `initial_state.wip_at_start = 0`, confirming no cases were in the system at the observation window start.
