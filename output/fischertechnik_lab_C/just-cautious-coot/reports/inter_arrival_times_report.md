# Inter-Arrival Times Report — fischertechnik_lab_C

**Phase 4 — Arrival / release process extraction (spec section `arrivals`)**
Status: **final, persisted** — spec `arrivals` written (`two_regime_bursts` + variant mix); raw samples stored at `work_files/arrival_samples.json` for the distribution-fitting agent.

## 1. Sample Definition

- **Release time per case** = `ts(scheduled)` of the case's first activity `/hbw/unload` (per extraction plan §3.2). All 37 cases have a `/hbw/unload` scheduled row; variant is constant per case (0 cases with >1 variant).
- **No censored cases** (`excluded_from_estimation` empty; initial WIP = 0) → nothing excluded; n = 37.
- **t = 0 is the first release** (window starts with the first release; no pre-window arrivals).
- **Release control: open, bursty, no WIP cap** (topology report §5.3, confirmed): WIP at release 0–8, max WIP 9; completion-triggered release not supported (within-30 s lift 0.75 < 1).
- **No gaps removed** — the long inter-burst gaps are part of the arrival process.

## 2. Overall IAT Statistics (n = 36, no gaps removed)

| Statistic | Value (s) |
|---|---|
| n | 36 |
| Mean | 129.3455 |
| Median | 1.6406 |
| Min | 0.5101 |
| Max | 989.2759 |
| Std | 264.3586 |
| CV | 2.0438 |
| Span (first→last release) | 4656.4386 s |

The high CV (2.04) and the median/mean ratio (~1.3%) signal a strongly non-exponential, bursty arrival process — a single renewal distribution would be a poor model.

## 3. Regime Decomposition (two_regime)

`extract_inter_arrival_times` finds **two well-separated regimes**: threshold 23.261 s, gap-to-burst ratio 212.2, log-separation 0.888.

### 3.1 Inter-burst gap IATs (n = 11)

| Statistic | Value (s) |
|---|---|
| n | 11 |
| Mean | 418.8268 |
| Median | 416.8179 |
| Min | 33.2966 |
| Max | 989.2759 |
| Std | 334.421 |
| CV | 0.7985 |

Raw samples (s): 989.276, 416.818, 492.682, 695.172, 134.766, 65.172, 286.532, 885.756, 33.297, 86.141, 521.484.

### 3.2 Within-burst IATs (n = 25)

| Statistic | Value (s) |
|---|---|
| n | 25 |
| Mean | 1.9737 |
| Median | 1.0783 |
| Min | 0.5101 |
| Max | 16.2498 |
| Std | 3.105 |
| CV | 1.5732 |

Raw samples (s): 0.922, 0.655, 0.510, 1.959, 0.890, 0.938, 1.078, 0.750, 0.526, 1.099, 0.938, 1.047, 1.397, 0.655, 0.557, 0.927, 1.416, 1.256, 1.547, 3.562, 3.438, 1.735, 1.797, 16.250, 3.494.

### 3.3 Burst sizes (n = 12 bursts)

Sizes in order: **9, 1, 5, 5, 2, 2, 2, 1, 1, 5, 1, 3** (sum = 37).

| Statistic | Value |
|---|---|
| n_bursts | 12 |
| Mean | 3.0833 |
| Median | 2.0 |
| Min | 1 |
| Max | 9 |
| CV | 0.7999 |

Categorical distribution (verbatim from `extract_inter_arrival_times`): P(1)=0.3333, P(2)=0.25, P(3)=0.0833, P(5)=0.25, P(9)=0.0833.

## 4. Variant Mix (P(variant), n = 37 released cases)

Re-verified from the log (`value_counts` of `process_model_id` over the 37 cases); matches the extraction plan and the spec `variants` section exactly.

| Variant | n | P(variant) |
|---|---|---|
| WF_101 | 4 | 0.1081 |
| WF_102 | 5 | 0.1351 |
| WF_103 | 5 | 0.1351 |
| WF_104 | 3 | 0.0811 |
| WF_105 | 4 | 0.1081 |
| WF_108 | 3 | 0.0811 |
| WF_109 | 3 | 0.0811 |
| WF_1106 | 6 | 0.1622 |
| WF_1107 | 4 | 0.1081 |

Note: WF_104 has no complete case in the window (all 3 cases early-exit; see spec `assumptions`), but all 3 count toward the release mix.

## 5. Chosen Model & Rationale

**Model: `two_regime_bursts`** (spec `arrivals`), per the confirmed topology decision (open release, no WIP cap, burst/gap structure preserved):

1. `regimes.regime == "two_regime"` with a 212× gap-to-burst separation — a single renewal/exponential model cannot represent this (overall CV 2.04, median 1.64 s vs mean 129.3 s).
2. **Inter-burst gap** — empirical quantiles, n = 11, mean 418.8268 s (copied verbatim from `recommended.inter_burst_gap`).
3. **Within-burst IAT** — empirical quantiles, n = 25, mean 1.9737 s (copied verbatim from `recommended.intra_burst_iat`).
4. **Burst size** — categorical {1: 0.3333, 2: 0.25, 3: 0.0833, 5: 0.25, 9: 0.0833}, n = 12, mean 3.083 (copied verbatim from `recommended.burst_size`).
5. **Variant mix** — categorical over the 9 variants (table above), n = 37.
6. **No WIP cap** — `release_rule` recorded as open/bursty; no `wip_cap` field.
7. **No trace replay** — only distributional parameters (quantiles, categorical probabilities) are stored; observed case ids and absolute timestamps are not model inputs. t = 0 = first release.

Empirical-quantile families are used for the IAT components because n = 11/25 is too small for reliable parametric fits; the distribution-fitting agent will fit candidate parametric forms to the raw samples (AIC/BIC + KS/AD) and may replace them.

## 6. Handoff to Distribution-Fitting Agent

Raw samples (and release times relative to t = 0) stored at **`work_files/arrival_samples.json`**:
- `intra_burst_iat_s` (n = 25), `inter_burst_gap_s` (n = 11), `burst_sizes` (n = 12), `release_times_rel_s` (n = 37), `variant_mix` (counts + probabilities).
- Small-sample flags: gap IATs n = 11 and burst sizes n = 12 → per plan §3.5, prefer simple parametric forms (exponential / constant-at-mean) and flag for review.
