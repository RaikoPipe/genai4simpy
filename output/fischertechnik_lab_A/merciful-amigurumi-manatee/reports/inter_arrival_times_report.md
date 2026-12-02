# Inter-Arrival Times Report — Case Release (Arrival) Process

**Phase 4 — Arrival / release process extraction**
**Data basis:** `eventlog_cleaned.parquet`, 18 cases, window 2021-07-06 15:08:27.914751 → 16:01:31.117 UTC (T = 3183.2 s).
**Release time definition:** `time:timestamp` of the `scheduled` row of each case's first activity (`/hbw/unload`), relative to t0 = 2021-07-06 15:08:27.914751 UTC. This is the release (not service start) — service start is delayed by queueing at hbw.
**Tool evidence:** `extract_inter_arrival_times` (case_col=`case`, timestamp_col=`time:timestamp`, all 18 cases, no exclusions) → regime = `two_regime`.

---

## 1. Case release times (raw, n = 18, for validation)

| # | Case | Release (s from t0) |
|---|---|---|
| 1 | WF_101_30 | 0.000 |
| 2 | WF_102_31 | 0.906 |
| 3 | WF_103_29 | 2.562 |
| 4 | WF_105_21 | 4.046 |
| 5 | WF_1106_21 | 4.687 |
| 6 | WF_1107_16 | 5.500 |
| 7 | WF_108_17 | 6.010 |
| 8 | WF_109_15 | 6.906 |
| 9 | WF_104_20 | 640.403 |
| 10 | WF_1106_22 | 1440.359 |
| 11 | WF_103_30 | 1758.234 |
| 12 | WF_105_22 | 1760.593 |
| 13 | WF_101_31 | 1899.703 |
| 14 | WF_102_32 | 1900.390 |
| 15 | WF_1107_17 | 1993.797 |
| 16 | WF_104_21 | 1999.328 |
| 17 | WF_108_18 | 2001.328 |
| 18 | WF_109_16 | 2282.234 |

All 18 cases are included, including the 3 right-censored cases (WF_104_21, WF_108_18, WF_109_16): their release timestamps are fully observed inside the window (plan §2: censored cases are *included* in arrivals; only routing/variant-mix excludes them). No left-censored cases exist (wip_at_start = 0).

## 2. Overall IAT statistics (no gaps removed)

17 IATs between the 18 releases:

| Statistic | Value (s) |
|---|---|
| mean | 134.249 |
| median | 2.000 |
| std | 242.763 |
| CV | 1.808 |
| min | 0.510 |
| max | 799.957 |

The overall mean IAT mixes two regimes and must **not** be used as a single exponential (or any single-family) IAT — the CV of 1.81 and the 237× gap-to-burst ratio make that wrong by construction.

## 3. Regime decomposition (burst segmentation)

**Threshold: 90 s.** Note: the extraction plan's "gap threshold ≈ 300 s" is a misstatement — 300 s is the *median* of the 6 inter-burst gaps, not the segmentation threshold. A threshold of 90 s (any value in (5.53, 93.41] s) reproduces the same structure) exactly reproduces the topology report's 7-burst structure: 7 bursts, 11 intra-burst IATs, 6 inter-burst gaps. The `extract_inter_arrival_times` tool independently finds the same two-regime split (tool threshold 22.73 s, log-separation 0.932).

### 3.1 Burst sizes (n = 7) — empirical, confidence: medium

| Burst | Size |
|---|---|
| 1 | 8 |
| 2 | 1 |
| 3 | 1 |
| 4 | 2 |
| 5 | 2 |
| 6 | 3 |
| 7 | 1 |

Empirical distribution: P(1) = 0.4286, P(2) = 0.2857, P(3) = 0.1429, P(8) = 0.1429. Mean 2.571, range 1–8, CV 0.975.
Bootstrap 95% CI on mean (1000 resamples): [1.29, 4.58].

### 3.2 Intra-burst inter-arrival times (n = 11) — empirical, confidence: medium

Values (s): 0.906, 1.656, 1.485, 0.641, 0.813, 0.510, 0.896, 2.359, 0.687, 5.531, 2.000.
Mean 1.589, median 0.906, min 0.510, max 5.531, CV 0.906.
Bootstrap 95% CI on mean: [0.91, 2.46] s.
Modelled as empirical quantiles (21-point quantile table in spec) — resample observed values.

### 3.3 Inter-burst gaps (n = 6) — empirical, confidence: low

Values (s): 633.497, 799.957, 317.875, 139.110, 93.406, 280.906.
Mean 377.458, median 299.390, min 93.406, max 799.957, CV 0.744.
Bootstrap 95% CIs (1000 resamples): mean [177.3, 599.0] s; median [116.3, 716.7] s.
Modelled as empirical quantiles (6-point table in spec) — resample observed values.

**Secondary option (clearly labelled, NOT the default):** lognormal fit to the 6 gaps (loc = 0): shape = 0.7608, scale = 289.441 → median 289.4 s, mean 386.6 s; KS test p = 0.966 (no rejection, but n = 6 gives the test almost no power). A floored lognormal (floor = 60 s: shape 1.0769, scale 199.941, median 199.9 s, mean 357.1 s) is also possible but the floor is arbitrary at n = 6. Per plan §3.4, empirical resampling is the default; the lognormal is offered only as a smoothness option if the simulator cannot resample.

### 3.4 First-release offset from t0

**0.000 s** (fixed). The first case (WF_101_30) is released exactly at t0 — the window start coincides with the first release.

## 4. Chosen model and why

**Model: `two_regime_bursts`** (spec section `arrivals`):

- `burst_size`: categorical {1: 0.4286, 2: 0.2857, 3: 0.1429, 8: 0.1429}, n = 7 — empirical.
- `intra_burst_iat`: empirical quantiles, mean 1.589 s, n = 11 — empirical.
- `inter_burst_gap`: empirical quantiles, mean 377.458 s, n = 6 — empirical.
- `first_release_offset_s`: 0.0 (fixed).

Why:
1. The tool's regime test returns `two_regime` with a 237× gap-to-burst ratio; a single-IAT model (exponential or otherwise) is wrong by construction.
2. `control_policies.release_rule` = "open (bursty releases)" — no WIP cap, so `wip_controlled` does not apply.
3. n = 6–7 for bursts/gaps is below the parametric threshold (n ≥ 10, plan §3.1); empirical resampling preserves the observed burstiness (including the 8-case burst and the 800 s gap) without inventing shape parameters.
4. No observed arrival times are replayed: the spec contains only distributions (empirical quantiles / categorical probabilities) and the fixed first-release offset.

## 5. Assumptions (autonomous run, recorded)

1. **Segmentation threshold 90 s** (not the plan's "≈300 s", which is the median gap). Any threshold in (5.53, 93.41] s yields the identical 7-burst structure; 90 s is the clean round number inside that range.
2. **Right-censored cases included in arrivals** (plan §2): their release timestamps are fully observed in-window. The `draft_arrivals_spec` tool's default (which excluded them, giving 6 bursts / 9 intra / 5 gaps) was overridden with justification; the spec now matches the 18-case / 7-burst structure confirmed by `extract_inter_arrival_times`.
3. **Empirical resampling** for all three components per plan §3.4; the lognormal gap fit is a labelled secondary option only.
4. **First release at t0** (offset 0.0 s) is treated as a fixed model input, not a random variable (single observation).
5. **Confidence flags:** burst_size medium (n = 7), intra_burst_iat medium (n = 11), inter_burst_gap low (n = 6). Empirical resampling cannot generalise beyond the observed range (gap max 800 s, burst max 8); the wide bootstrap CIs on the gap mean ([177, 599] s) reflect this.

## 6. Validation targets

- 18 releases in 3183.2 s → long-run release rate ≈ 18 / 3183.2 s ≈ 1 case / 176.9 s (window includes the 901 s tail after the last release; burst-structure validation should compare burst sizes, intra-burst IATs and gaps separately, not the pooled rate).
- 7 bursts, mean burst size 2.57, mean intra-burst IAT 1.59 s, mean inter-burst gap 377.5 s.
