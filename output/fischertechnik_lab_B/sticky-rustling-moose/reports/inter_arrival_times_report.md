# Inter-Arrival / Release-Process Report (Phase 4, T3)

**Basis:** cleaned lifecycle log, 38 cases (all cases used, including the 3 failure-termination cases WF_104_9, WF_102_16, WF_102_17 — arrivals are real system inputs regardless of case outcome). Release time per case = earliest `scheduled` timestamp (first request). No censored cases (no case overlaps a window edge; initial WIP = 0). Window: 2021-06-30 15:24:34 → 17:03:37 UTC (5,943.7 s).

## 1. Overall IAT statistics (no gaps removed)

| Statistic | Value (s) |
|---|---|
| Cases / IATs | 38 / 37 |
| Span | 5,189.38 |
| Mean | 140.25 |
| Std | 280.42 |
| CV | 1.999 |
| Min | 0.563 |
| Median | 3.188 |
| Max | 1,336.65 |

The overall mean IAT (140.25 s) is **not** a usable model parameter: it mixes two strongly separated regimes (CV ≈ 2.0). A single exponential or single-mean renewal fit would destroy the burst structure.

## 2. Two-regime decomposition

The tool's burst/gap decomposition finds a clear two-regime structure (threshold 17.85 s, log-separation 0.882, gap-to-burst ratio ≈ 161.5):

| Regime | n | Mean (s) | Std (s) | CV | Median (s) | Min (s) | Max (s) |
|---|---|---|---|---|---|---|---|
| Intra-burst IAT | 24 | 2.444 | 2.381 | 0.975 | 1.443 | 0.563 | 9.873 |
| Inter-burst gap | 13 | 394.672 | 357.469 | 0.906 | 294.136 | 32.267 | 1,336.649 |

**Burst sizes** (14 bursts, mean 2.714):

| Size | 1 | 2 | 4 | 5 | 6 | 9 |
|---|---|---|---|---|---|---|
| Count | 8 | 1 | 2 | 1 | 1 | 1 |
| Prob | 0.5714 | 0.0714 | 0.1429 | 0.0714 | 0.0714 | 0.0714 |

Observed burst-size sequence: [4, 9, 4, 5, 1, 1, 1, 1, 6, 1, 1, 1, 2, 1].

## 3. Chosen model: `two_regime_bursts`

Evidence:
- `regimes.regime == "two_regime"` with gap-to-burst ratio ≈ 161.5 (gaps are ~2.7 min vs ~2.4 s within bursts).
- Control policy `release_rule` = "open (bursty releases)" — no WIP cap or completion-triggered release detected (lift 0.86 within 5 s), so `wip_controlled` is not applicable.
- Matches the topology report's burst/gap structure (14 bursts, mean size 2.7, within-burst IAT mean 2.4 s, gaps mean 394.7 s / median 294.1 s).

Spec `arrivals` written via `draft_arrivals_spec` (model `two_regime_bursts`), with all distributions copied verbatim from the tool output:
- `burst_size`: categorical, values [1, 2, 4, 5, 6, 9], probs [0.5714, 0.0714, 0.1429, 0.0714, 0.0714, 0.0714] (n=14).
- `intra_burst_iat`: empirical quantiles (n=24, mean 2.4435 s).
- `inter_burst_gap`: empirical quantiles (n=13, mean 394.6721 s).

Empirical quantiles are used (rather than parametric fits) because the samples are small (n=13–24) and the gap distribution is clearly right-skewed with a heavy tail (max 1,336.6 s); quantile sampling preserves the observed shape without overfitting. No observed case ids or timestamps are used as model inputs (no trace replay).

## 4. Notes / caveats
- The 13 inter-burst gaps include the long tail (up to 1,336.6 s); these are part of the arrival process and were **not** removed as outliers.
- Small-sample caveat: burst-size and gap estimates rest on 14 and 13 observations respectively; treat the tail of the gap distribution as low-confidence.
- The first burst (size 4) occurs at the window start; the spec's `initial_burst` is not set, so the simulation starts with the first burst drawn from the same burst-size distribution.
