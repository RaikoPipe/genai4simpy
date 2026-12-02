# Inter-Arrival Times Report — Fischertechnik Lab A (Phase 4b)

**Data basis:** `eventlog_cleaned.parquet` — 18 cases, arrival time = first `scheduled` row per case (case release). All 18 releases are fully observed; the 3 right-censored cases (WF_104_21, WF_108_18, WF_109_16) are censored at *completion*, not at release, so they are **included** in the arrival process (their release offsets are 1999.3 s, 2001.3 s, 2282.2 s — well inside the 3183 s window). No gaps were removed.

## 1. Overall IAT statistics (no gaps removed)

| Statistic | Value (s) |
|---|---|
| n IATs | 17 |
| Span (first→last release) | 2282.23 |
| Mean | 134.25 |
| Std | 242.76 |
| CV | 1.81 |
| Min | 0.51 |
| Median | 2.00 |
| Max | 799.96 |

The high CV (1.81) and the two-regime decomposition below show the overall mean IAT is a **mixture** of two very different processes and must not be used as a single arrival distribution.

## 2. Regime decomposition (threshold 22.73 s; gap/burst ratio ≈ 237)

| Regime | n | Mean (s) | Median (s) | Min (s) | Max (s) | Std (s) | CV |
|---|---|---|---|---|---|---|---|
| Within-burst IAT | 11 | 1.589 | 0.906 | 0.510 | 5.531 | 1.440 | 0.91 |
| Inter-burst gap | 6 | 377.46 | 299.39 | 93.41 | 799.96 | 280.87 | 0.74 |
| **Burst sizes** | 7 bursts | 2.571 | 1 | 1 | 8 | — | — |

Burst sizes observed: **8, 1, 1, 2, 2, 3, 1** (the initial burst of 8 cases at window start, then 6 later bursts).

Release offsets (s from window start): 0.0, 0.9, 2.6, 4.0, 4.7, 5.5, 6.0, 6.9 | 640.4 | 1440.4 | 1758.2, 1760.6 | 1899.7, 1900.4 | 1993.8, 1999.3, 2001.3 | 2282.2.

## 3. Chosen model: `two_regime_bursts`

Evidence: `regime == "two_regime"` with a 237× gap-to-burst separation; `control_policies.release_rule` = "open (bursty releases)" — no WIP cap, no completion-triggered release (0% of releases within 5 s/30 s of any completion). Therefore the arrival process is modelled as three independent sub-processes (spec section `arrivals`):

| Parameter | Family | Parameters | Mean (s) | n | 95% CI (mean) | Confidence |
|---|---|---|---|---|---|---|
| `inter_burst_gap` | triang | c=0.2915, loc=93.406, scale=706.550 | 377.46 | 6 | [82.7, 672.2] | **LOW** (< 5 obs rule: 6 obs, but CI is very wide; flagged low-confidence per plan 1.3) |
| `burst_size` | categorical | P(1)=0.4286, P(2)=0.2857, P(3)=0.1429, P(8)=0.1429 | 2.571 | 7 | [0.25, 4.89] | medium (7 obs; empirical frequencies) |
| `intra_burst_iat` | empirical_quantiles | 21 quantiles (min 0.510 … max 5.531) | 1.589 | 11 | [0.62, 2.56] | medium (11 obs) |

Fit checks: gaps vs exponential — KS p=0.88 (not rejected); within-burst IATs vs exponential — KS p=0.32 (not rejected). The triang family for gaps and empirical quantiles for within-burst IATs are the conservative small-sample choices; the gap process could equally be exponential with rate 1/377.46 s⁻¹ (95% CI [0.00149, 0.01209] s⁻¹).

**Variant mix:** not re-extracted — the spec `variants` probabilities (share of 15 non-censored releases) are used as-is.

## 4. Assumptions and caveats (autonomous run)

1. **Censored cases included in arrivals.** Censoring affects routing/variant-mix only; all 18 release times are observed. (The `draft_arrivals_spec` tool's default exclusion was overridden for this reason; numbers above are the verbatim `recommended` values from `extract_inter_arrival_times` on all 18 cases.)
2. **Gap process is low-confidence:** only 6 observations over a 53-minute window; the bursty pattern may partly be an artefact of the short window. The wide CI [82.7, 672.2] s on the gap mean should be carried into any sensitivity analysis.
3. **Initial burst of 8** at window start is treated as a genuine burst (not left-censoring: `initial_state.wip_at_start = 0` and the first release is at t=0.0 s).
4. **No trace replay:** the spec contains only distribution parameters, not observed arrival times.
