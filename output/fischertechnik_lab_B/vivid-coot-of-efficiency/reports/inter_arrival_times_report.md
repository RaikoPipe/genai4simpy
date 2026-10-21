# Inter-Arrival Times Report — Fischertechnik Lab B

**Generated from**: `eventlog_cleaned.parquet` (1,383 rows, 38 cases)
**Observation window**: 2021-06-30 15:24:34 → 17:03:18 (~5,189 s ≈ 86 min)
**Arrival definition**: Earliest `time:timestamp` per case (first `scheduled` event)

---

## 1 Overall Inter-Arrival Statistics (No Gaps Removed)

| Metric | Value |
|---|---|
| Cases | 38 |
| Inter-arrival times (IATs) | 37 |
| Time span | 5,189.38 s |
| Mean IAT | 140.25 s |
| Std IAT | 280.42 s |
| CV | 1.999 |
| Median IAT | 3.19 s |
| Min IAT | 0.56 s |
| Max IAT | 1,336.65 s |
| Zero IATs | 0 |

The high CV (≈2.0) and large gap between median (3.19 s) and mean (140.25 s) indicate a **bimodal arrival process**: short intra-burst intervals mixed with long inter-burst gaps.

---

## 2 Regime Decomposition

The tool detected a **two-regime** arrival process with automatic threshold at **17.85 s** (log-separation = 0.882, gap-to-burst ratio = 161.5×).

### 2.1 Intra-Burst IATs (24 observations)

| Metric | Value |
|---|---|
| Count | 24 |
| Mean | 2.44 s |
| Std | 2.38 s |
| CV | 0.975 |
| Median | 1.44 s |
| Min | 0.56 s |
| Max | 9.87 s |

Cases within a burst arrive rapidly, typically within 1–3 seconds of each other.

### 2.2 Inter-Burst Gaps (13 observations)

| Metric | Value |
|---|---|
| Count | 13 |
| Mean | 394.67 s (~6.6 min) |
| Std | 357.47 s |
| CV | 0.906 |
| Median | 294.14 s (~4.9 min) |
| Min | 32.27 s |
| Max | 1,336.65 s (~22.3 min) |

Gaps between bursts range from ~30 seconds to over 22 minutes, with moderate variability (CV ≈ 0.91).

### 2.3 Burst Size Distribution (14 bursts)

| Metric | Value |
|---|---|
| Number of bursts | 14 |
| Mean burst size | 2.71 cases |
| Burst sizes | [4, 9, 4, 5, 1, 1, 1, 1, 6, 1, 1, 1, 2, 1] |

**Categorical distribution** (empirical):

| Burst Size | Probability |
|---|---|
| 1 | 0.5714 |
| 2 | 0.0714 |
| 4 | 0.1429 |
| 5 | 0.0714 |
| 6 | 0.0714 |
| 9 | 0.0714 |

Single-case bursts dominate (57%), but larger bursts of 4–9 cases do occur.

---

## 3 Chosen Arrival Model

**Model**: `two_regime_bursts`

**Rationale**:
- The `extract_inter_arrival_times` tool detected `regime: "two_regime"` with strong separation (gap-to-burst ratio = 161.5×).
- The CV of the overall IAT (1.999) is far too high for a simple renewal process.
- The control policy confirms `release_rule: "open (bursty releases)"` — no WIP cap.
- A two-regime burst model captures both the rapid within-burst arrivals and the long idle periods between bursts.

**Parameters written to spec** (`arrivals` section):
- `burst_size`: categorical over {1, 2, 4, 5, 6, 9} with empirical probabilities (n=14)
- `intra_burst_iat`: empirical quantiles, mean 2.44 s (n=24)
- `inter_burst_gap`: empirical quantiles, mean 394.67 s (n=13)

All distributions use `empirical_quantiles` (or `categorical` for burst size) to preserve the observed variability without parametric assumptions on small samples.

---

## 4 Variant Mix (38 cases)

| Variant | Count | Probability |
|---|---|---|
| WF_101 | 6 | 0.158 |
| WF_102 | 5 | 0.132 |
| WF_103 | 5 | 0.132 |
| WF_104 | 5 | 0.132 |
| WF_105 | 4 | 0.105 |
| WF_108 | 3 | 0.079 |
| WF_109 | 4 | 0.105 |
| WF_1106 | 4 | 0.105 |
| WF_1107 | 2 | 0.053 |

---

## 5 Notes

- **No censored cases excluded**: `initial_state.wip_at_start = 0` and all cases start within the observation window.
- **All 38 cases included**: Including 3 failure-only cases, as arrivals represent real system inputs regardless of downstream outcomes.
- **Empirical distributions used**: Small sample sizes (13 gaps, 24 intra-burst IATs, 14 bursts) make parametric fitting unreliable. Empirical quantiles preserve the full observed variability.
- **No trace replay**: The model generates synthetic arrivals from the fitted distributions; observed timestamps are not used as inputs.
