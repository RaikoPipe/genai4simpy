# Inter-Arrival Times Report — Fischertechnik Lab A

**Generated:** 2025-07-09
**Data:** `eventlog_cleaned.parquet` (15 uncensored cases used for arrival analysis)
**Observation window:** 2021-07-06 15:08:27 → 16:01:51 UTC (~53.4 min)

---

## 1 Methodology

- **Arrival definition:** First activity per case (`/hbw/unload` at `hbw_2`), using the `scheduled` lifecycle transition timestamp (`time:timestamp`).
- **Excluded cases:** 3 right-censored cases (`WF_104_21`, `WF_108_18`, `WF_109_16`) excluded from arrival analysis per extraction plan.
- **Cases analyzed:** 15 cases → 14 inter-arrival times (IATs).
- **Regime detection:** Threshold-based decomposition into intra-burst IATs and inter-burst gaps (threshold = 14.84 s, log separation = 0.95).

---

## 2 Overall IAT Statistics (No Gaps Removed)

| Statistic | Value |
|-----------|-------|
| Cases | 15 |
| IAT count | 14 |
| Time span | 1993.8 s (~33.2 min) |
| Mean IAT | 142.4 s |
| Std dev | 261.1 s |
| Coefficient of variation | 1.83 |
| Median | 1.57 s |
| Min | 0.51 s |
| Max | 799.96 s |

The very high CV (1.83) and the large gap between median (1.57 s) and mean (142.4 s) indicate a **bimodal arrival process**: short intra-burst intervals mixed with long inter-burst gaps.

---

## 3 Regime Decomposition

### 3.1 Detection Results

| Metric | Value |
|--------|-------|
| Regime | **two_regime** |
| Threshold | 14.84 s |
| Log separation | 0.95 |
| Gap-to-burst ratio | 358.8× |

The gap-to-burst ratio of 358.8× confirms a clear separation between intra-burst and inter-burst intervals.

### 3.2 Intra-Burst IATs (9 observations)

| Statistic | Value |
|-----------|-------|
| Count | 9 |
| Mean | 1.11 s |
| Std dev | 0.61 s |
| CV | 0.55 |
| Median | 0.90 s |
| Min | 0.51 s |
| Max | 2.36 s |

Cases within a burst arrive very quickly, typically within 1–2 seconds of each other.

### 3.3 Inter-Burst Gaps (5 observations)

| Statistic | Value |
|-----------|-------|
| Count | 5 |
| Mean | 396.77 s (~6.6 min) |
| Std dev | 309.53 s |
| CV | 0.78 |
| Median | 317.88 s (~5.3 min) |
| Min | 93.41 s (~1.6 min) |
| Max | 799.96 s (~13.3 min) |

Gaps between bursts range from ~1.6 to ~13.3 minutes, with substantial variability.

### 3.4 Burst Size Distribution (6 bursts)

| Burst Size | Frequency | Probability |
|------------|-----------|-------------|
| 1 | 3 | 0.50 |
| 2 | 2 | 0.33 |
| 8 | 1 | 0.17 |
| **Mean** | | **2.5** |

Burst sizes: `[8, 1, 1, 2, 2, 1]`. One large burst of 8 cases was observed; the remaining 5 bursts are small (1–2 cases).

---

## 4 Chosen Arrival Model

**Model:** `two_regime_bursts`

**Rationale:**
- The extraction tool detected a clear two-regime structure (log separation = 0.95, gap-to-burst ratio = 358.8×).
- The `control_policies.release_rule` is "open (bursty releases)" — not WIP-capped.
- A single renewal process would be inappropriate given the bimodal IAT distribution (CV = 1.83).

### 4.1 Model Parameters

| Component | Distribution | Parameters | Mean | N |
|-----------|-------------|------------|------|---|
| **Burst size** | Categorical | values=[1, 2, 8], probs=[0.5, 0.333, 0.167] | 2.5 | 6 |
| **Intra-burst IAT** | Triangular | a=0.51, c=0.72, b=2.36 | 1.11 s | 9 |
| **Inter-burst gap** | Triangular | a=93.41, c=127.68, b=800.0 | 396.77 s | 5 |

Triangular distributions were chosen for both IAT components due to the small sample sizes (n=9 and n=5). The mode parameter `c` is derived from the empirical distribution shape.

---

## 5 Simulation Interpretation

The arrival process is modeled as:

1. **Wait** for an inter-burst gap (drawn from the gap distribution, mean ~6.6 min).
2. **Generate** a burst of `k` cases (drawn from the burst size distribution, mean 2.5).
3. **Release** cases within the burst spaced by intra-burst IATs (mean ~1.1 s).
4. **Repeat** from step 1.

This reproduces the observed pattern where cases arrive in quick groups separated by long idle periods, consistent with the physical lab setup where an operator loads multiple workpieces at once, then pauses before the next batch.

---

## 6 Caveats

1. **Very small sample:** Only 6 bursts and 5 gaps observed. The gap distribution (n=5) and burst size distribution (n=6) have high uncertainty.
2. **Single large burst:** One burst of 8 cases dominates the burst size distribution. This may be an outlier or may reflect genuine operational variability.
3. **Triangular fit:** With n=5 for gaps, the triangular distribution is a rough approximation. The simulation should be validated against additional data if available.
