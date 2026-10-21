# Inter-Arrival Times Report — Fischertechnik Lab A

**Phase:** 4b — Inter-Arrival Time Extraction
**Observation window:** 2021-07-06 15:08:27 → 16:01:31 UTC (~53 min, 3183 s)
**Cases analysed:** 15 (3 right-censored cases excluded: WF_104_21, WF_108_18, WF_109_16)

---

## 1 Methodology

- **Release time per case:** earliest `time:timestamp` on the `scheduled` lifecycle transition (first activity per case).
- **Inter-arrival times (IATs):** differences between consecutive case release times, sorted chronologically.
- **Excluded cases:** WF_104_21, WF_108_18, WF_109_16 (right-censored at window end).
- **No gaps removed:** long gaps between bursts are part of the arrival process and are retained.

---

## 2 Overall IAT Statistics (No Gaps Removed)

| Statistic | Value |
|-----------|-------|
| Cases (arrivals) | 15 |
| Observation span | 1993.80 s |
| IAT count | 14 |
| Mean IAT | 142.41 s |
| Std dev | 261.13 s |
| Coefficient of variation (CV) | 1.83 |
| Median IAT | 1.57 s |
| Min IAT | 0.51 s |
| Max IAT | 799.96 s |
| Zero IATs | 0 |

The high CV (1.83) and the large gap between median (1.57 s) and mean (142.41 s) indicate a **strongly bimodal** arrival process: short intra-burst spacings mixed with long inter-burst gaps.

---

## 3 Regime Decomposition (Two-Regime Burst Model)

The IAT distribution is decomposed into two regimes using a threshold of **14.84 s** (log-separation = 0.95, gap-to-burst ratio = 358.8).

### 3.1 Intra-Burst IATs (9 observations)

| Statistic | Value |
|-----------|-------|
| Count | 9 |
| Mean | 1.11 s |
| Std dev | 0.61 s |
| CV | 0.55 |
| Median | 0.90 s |
| Min | 0.51 s |
| Max | 2.36 s |

Cases within a burst are released very quickly, typically within 1–2 seconds of each other.

### 3.2 Inter-Burst Gaps (5 observations)

| Statistic | Value |
|-----------|-------|
| Count | 5 |
| Mean | 396.77 s (~6.6 min) |
| Std dev | 309.53 s |
| CV | 0.78 |
| Median | 317.88 s (~5.3 min) |
| Min | 93.41 s (~1.6 min) |
| Max | 799.96 s (~13.3 min) |

Gaps between bursts range from ~1.5 min to ~13.3 min, with a mean of ~6.6 min.

### 3.3 Burst-Size Distribution (6 bursts)

| Statistic | Value |
|-----------|-------|
| Number of bursts | 6 |
| Mean burst size | 2.5 |
| Burst sizes observed | [8, 1, 1, 2, 2, 1] |
| Distribution | Categorical: P(1)=0.50, P(2)=0.33, P(8)=0.17 |

One large burst of 8 cases was observed; the remaining 5 bursts had sizes 1–2.

---

## 4 Chosen Arrival Model

**Model:** `two_regime_bursts`

**Rationale:**
- The IAT CV of 1.83 far exceeds the threshold for a simple renewal process (CV ≈ 1 for exponential).
- The two-regime decomposition cleanly separates 9 intra-burst IATs (mean 1.11 s) from 5 inter-burst gaps (mean 396.77 s), with a gap-to-burst ratio of 358.8.
- The `control_policies.release_rule` is "open (bursty releases)" — no WIP cap governs arrivals.
- A single renewal process would fail to capture the bimodal structure and would either overestimate short-term arrival rates or underestimate long gaps.

### Model Parameters

| Component | Family | Parameters | Mean | N |
|-----------|--------|------------|------|---|
| **Burst size** | categorical | values=[1, 2, 8], probs=[0.50, 0.33, 0.17] | 2.5 | 6 |
| **Intra-burst IAT** | triang | loc=0.51, c=0.21, scale=1.85 | 1.11 s | 9 |
| **Inter-burst gap** | triang | loc=93.41, c=0.32, scale=706.55 | 396.77 s | 5 |

### Simulation Interpretation

The arrival process is simulated as:
1. Draw a gap from the inter-burst gap distribution → time until next burst arrives.
2. Draw a burst size from the categorical distribution → number of cases in the burst.
3. Space cases within the burst using the intra-burst IAT distribution.

---

## 5 Assumptions

1. **Release time definition:** The `scheduled` timestamp of the first activity per case is used as the case arrival time. This reflects when the case was released into the system.
2. **No WIP cap:** The release rule is "open (bursty releases)" — arrivals are not governed by a WIP limit.
3. **Right-censored cases excluded:** WF_104_21, WF_108_18, WF_109_16 are excluded from IAT estimation as they were in-progress at the window end.
4. **Triangular distributions:** Both intra-burst IAT and inter-burst gap are modeled with triangular distributions fitted to the observed min/mean/max. With small sample sizes (n=9 and n=5), parametric simplicity is preferred over complex fits.
5. **Burst-size categorical:** The burst-size distribution is modeled as a categorical distribution over the observed values {1, 2, 8}. With only 6 bursts, more granular modeling is not justified.
