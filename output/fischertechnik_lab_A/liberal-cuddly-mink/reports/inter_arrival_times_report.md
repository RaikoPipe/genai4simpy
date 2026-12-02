# Inter-Arrival Times Report — fischertechnik_lab_A

Run dir: `/beegfs2/scratch/rreider/genai4simpy/output/fischertechnik_lab_A/liberal-cuddly-mink`
Window: 2021-07-06 15:08:27.91 → 16:01:31.12 UTC (T = 3183.2 s). 18 cases, all releases observed (no censored releases; initial WIP = 0).
Arrival time per case = earliest `time:timestamp` (first request / release), per the confirmed extraction plan.

## 1. Overall IAT statistics (no gaps removed)

17 inter-arrival times over the 18 releases:

| Statistic | Value (s) |
|---|---|
| Mean | 134.25 |
| Median | 2.00 |
| Min | 0.51 |
| Max | 799.96 |
| Std | 242.76 |
| CV | 1.808 |

The high CV (1.81) with a median (2.0 s) far below the mean (134.2 s) signals a strongly non-homogeneous arrival process. Per the confirmed plan, the mixed mean IAT of 134.2 s is **not** a usable parameter; the long gaps are part of the arrival process and were not removed.

## 2. Regime decomposition (two-regime, confirmed)

`extract_inter_arrival_times` finds a clean two-regime structure (threshold 22.73 s; log-separation 0.932; gap-to-burst ratio 237.5):

- **Intra-burst IATs** (within a sub-burst): n = 11, mean 1.589 s, median 0.906 s, min 0.51 s, max 5.53 s, CV 0.906.
- **Inter-burst gaps** (between sub-bursts): n = 6, mean 377.46 s, median 299.39 s, min 93.41 s, max 799.96 s, CV 0.744.
- **Burst sizes** (cases per sub-burst): 7 sub-bursts, sizes [8, 1, 1, 2, 2, 3, 1], mean 2.571.

Sub-burst timeline (t relative to first release):

| Sub-burst | Size | Span (s) |
|---|---|---|
| 1 | 8 | 0.00 – 6.91 |
| 2 | 1 | 640.40 |
| 3 | 1 | 1440.36 |
| 4 | 2 | 1758.23 – 1760.59 |
| 5 | 2 | 1899.70 – 1900.39 |
| 6 | 3 | 1993.80 – 2001.33 |
| 7 | 1 | 2282.23 |

The sub-burst structure is preserved — not collapsed to a single burst of 8.

## 3. Phase 2 (steady-state arrivals) — finding

The 7 sub-bursts span the **entire** observed window: the last release occurs at t = 2282.23 s and the window ends at 3183.20 s, with no releases in between. There is therefore **no separate steady-state sample** after the initial burst phase — the bursty sub-burst structure persists for the whole observation window, and the Phase 2 IAT sample is empty. **Accepted (user-confirmed, Phase 4 follow-up):** the extracted sub-burst process (burst size + inter-burst gaps + intra-burst IATs) models the release process over the full observed window; no separate steady-state distribution is fitted because the data show no distinct steady-state regime. The mixed mean IAT (134.2 s) was not used anywhere.

## 4. Chosen model and why

**Model: `two_regime_bursts`** (spec section `arrivals`), per the confirmed plan and the tool's two-regime verdict, with the user-confirmed startup-burst correction:

- **`initial_burst` (fixed startup condition):** the opening sub-burst of 8 cases (t = 0–6.91 s, near-simultaneous) is treated as a **fixed initial burst of 8**, not a stochastic draw. Its intra-burst IATs are covered by the top-level `intra_burst_iat` (7 of the 11 samples come from this burst).
- **`burst_size` (stochastic, subsequent sub-bursts):** empirical categorical over the **remaining 6 sub-bursts** (sizes [1, 1, 2, 2, 3, 1]): values [1, 2, 3], probs [0.5, 0.3333, 0.1667], mean 1.6667, n = 6. The opening 8 is excluded from this distribution (it is the fixed startup condition, not a repeatable event).
- **`intra_burst_iat`:** empirical quantiles, 21-point table, mean 1.5894 s, n = 11 (verbatim from `extract_inter_arrival_times`).
- **`inter_burst_gap`:** triangular, c = 0.291535, loc = 93.406176 s, scale = 706.550449 s, mean 377.4584 s, n = 6 (verbatim from `extract_inter_arrival_times`).

Rationale:
- **Startup burst:** a Poisson(2.571) check gives P(size = 8) = 0.0036, so the opening burst of 8 is an outlier of any smooth family; modelling it as a fixed startup condition (rather than a 14.3% stochastic event) avoids overfitting a one-off observation while preserving its near-simultaneous timing via the intra-burst IAT table.
- **Intra-burst IAT:** empirical quantiles. With n = 11, parametric fits are all statistically acceptable (see §5) but the sample is too small to justify a family choice; the quantile table preserves the observed variability (including the 5.53 s outlier) exactly.
- **Inter-burst gap:** triangular (simple 3-parameter family, as recommended for small samples). n = 6 is small; the fit is anchored to the observed min (93.41 s) and max (799.96 s) with the mode placed to match the mean (377.46 s).

## 5. Fit diagnostics (small-sample caution)

**Intra-burst IAT (n = 11):**

| Family | KS statistic | KS p-value |
|---|---|---|
| expon (scale 1.0798) | 0.238 | 0.487 |
| gamma (a 0.529, scale 1.706) | 0.191 | 0.749 |
| weibull_min (c 0.804, scale 1.172) | 0.204 | 0.681 |
| lognorm | 0.473 | 0.009 (rejected) |
| triang | 0.728 | 0.000 (rejected) |

Shapiro–Wilk p = 0.001 (non-normal). Exponential, gamma and Weibull all pass KS; empirical quantiles chosen for sample-size reasons.

**Inter-burst gap (n = 6):**

| Family | KS statistic | KS p-value |
|---|---|---|
| expon (scale 284.05) | 0.185 | 0.962 |
| gamma (a 0.801, scale 233.56) | 0.314 | 0.496 |
| weibull_min (c 0.982, scale 240.97) | 0.223 | 0.867 |
| triang (c 0.292, loc 93.41, scale 706.55) | 0.382 | 0.271 |
| lognorm | 0.462 | 0.108 |

Shapiro–Wilk p = 0.383. All simple families pass; triangular chosen (simple, bounded by observed min/max, matches mean). With n = 6, all diagnostics have low power — treat the gap distribution as indicative, not precise.

**Burst size (n = 6, excluding the fixed startup burst):** empirical categorical (see §4); the opening burst of 8 is handled as a fixed startup condition, not part of this distribution.

## 6. Caveats

- All stochastic samples are small (burst size n = 6, intra-burst IAT n = 11, inter-burst gap n = 6); fit diagnostics have low power and the distributions should be revisited if more log windows become available.
- The opening sub-burst (size 8, t = 0–6.91 s) is modelled as a **fixed startup condition** (user-confirmed), not as a stochastic event; the stochastic burst-size distribution is fitted on the remaining 6 sub-bursts (mean size 1.667).
- No steady-state (Phase 2) regime was observed within the window (Phase 2 sample empty, accepted); the burst model is extrapolated to cover the full horizon.
- No trace replay: the spec contains only distribution parameters, no observed case ids or timestamps.
