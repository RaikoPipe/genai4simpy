# Inter-Arrival Times Report

**Data source:** `eventlog_cleaned.parquet` (18 cases, 192 activity instances)
**Case column:** `case` | **Timestamp column:** `time:timestamp`
**Arrival definition:** Earliest `time:timestamp` per case (first activity start)

---

## 1. Overall Inter-Arrival Statistics

| Statistic | Value |
|-----------|-------|
| Cases | 18 |
| IAT observations | 17 |
| Time span | 2282.2 s (~38 min) |
| Mean IAT | 134.2 s |
| Std dev | 242.8 s |
| CV | 1.81 |
| Min IAT | 0.51 s |
| Median IAT | 2.0 s |
| Max IAT | 799.96 s |

**Interpretation:** The very high coefficient of variation (CV = 1.81) and the large gap between median (2.0 s) and mean (134.2 s) indicate a **two-regime arrival process**: short inter-arrival times within bursts and long gaps between bursts.

---

## 2. Regime Decomposition

The arrival process was decomposed into two regimes using a threshold of **22.73 s** (IATs below this are within-burst; above are between-burst gaps).

### 2.1 Within-Burst IAT

| Statistic | Value |
|-----------|-------|
| Observations | 11 |
| Mean | 1.59 s |
| Std dev | 1.44 s |
| CV | 0.91 |
| Median | 0.91 s |
| Range | 0.51 – 5.53 s |

Cases arrive in rapid succession within bursts, typically spaced 0.5–5.5 seconds apart.

### 2.2 Between-Burst Gap IAT

| Statistic | Value |
|-----------|-------|
| Observations | 6 |
| Mean | 377.46 s (~6.3 min) |
| Std dev | 280.87 s |
| CV | 0.74 |
| Median | 299.39 s (~5.0 min) |
| Range | 93.41 – 799.96 s |

Gaps between bursts range from ~1.5 min to ~13.3 min.

### 2.3 Burst Size Distribution

| Statistic | Value |
|-----------|-------|
| Number of bursts | 7 |
| Mean burst size | 2.57 cases |
| Burst sizes | [8, 1, 1, 2, 2, 3, 1] |

The first burst contains 8 cases (initial warm-up batch). Subsequent bursts are small (1–3 cases).

### 2.4 Regime Separation Quality

| Metric | Value |
|--------|-------|
| Log separation | 0.932 |
| Gap-to-burst ratio | 237.5× |

The large gap-to-burst ratio (237.5×) confirms strong separation between the two regimes.

---

## 3. Chosen Arrival Model

**Model:** `two_regime_bursts`

**Rationale:**
- CV = 1.81 >> 1.0 (not a simple renewal process)
- Clear bimodal IAT distribution with 237.5× gap-to-burst ratio
- Log separation = 0.932 (good separation)
- Control policy confirms "open (bursty releases)" — not WIP-capped or completion-triggered

### 3.1 Spec Parameters

| Component | Distribution | Parameters | n |
|-----------|-------------|------------|---|
| **Burst size** | Categorical | values: [1, 2, 8], probs: [0.50, 0.33, 0.17] | 6 |
| **Intra-burst IAT** | Triangular | loc=0.51, c=0.209, scale=1.85 | 9 |
| **Inter-burst gap** | Triangular | loc=93.41, c=0.318, scale=706.55 | 5 |

**Note:** The initial burst of 8 cases is treated as a warm-up batch and excluded from the burst size distribution. The remaining 6 bursts have sizes [1, 1, 2, 2, 3, 1].

---

## 4. Confidence Assessment

| Component | Observations | Confidence | Notes |
|-----------|-------------|------------|-------|
| Intra-burst IAT | 9 | **Low-Medium** | Small sample; triangular fit is reasonable but uncertain |
| Inter-burst gap | 5 | **Low** | Very few observations; triangular fit is highly uncertain |
| Burst size | 6 | **Low** | Small sample; categorical distribution may not generalize |

**Overall confidence: Low.** The small number of bursts (7 total, 6 after warm-up) limits the reliability of all three distributions. The triangular distributions are used as conservative approximations given the limited data. More observation windows would significantly improve confidence.

---

## 5. Recommendations for Simulation

1. **Use the two-regime burst model** as specified — do not collapse into a single renewal process.
2. **Sensitivity analysis:** Given low confidence in gap distribution, test with wider gap ranges (e.g., 100–900 s) to assess impact on throughput and utilization.
3. **Initial burst:** The first burst of 8 cases should be modeled as an initial condition or warm-up batch, not as part of the stochastic arrival process.
4. **Future data collection:** Extend observation windows to capture more bursts (target: 15+ bursts) for more reliable parameter estimation.
