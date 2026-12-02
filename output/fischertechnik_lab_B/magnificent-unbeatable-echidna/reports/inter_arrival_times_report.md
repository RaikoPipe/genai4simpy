# Inter-Arrival Times Report — fischertechnik_lab_B / magnificent-unbeatable-echidna

**Phase 4 — Arrival (release) process extraction**
Source: `work_files/eventlog_cleaned.parquet`. Release time per case = timestamp of the case's first `scheduled` row (queue entry). 38 releases, window 2021-06-30 15:24:34.013 → 17:03:37.726 UTC (T = 5943.7 s). No censored cases (0 left/right censoring, 0 initial WIP), so no exclusions.

## 1. Overall IAT statistics (no gaps removed)

| Statistic | Value (s) |
|---|---|
| n cases / IATs | 38 / 37 |
| Span (first→last release) | 5189.38 |
| Mean | 140.25 |
| Std | 280.42 |
| CV | 1.999 |
| Min | 0.563 |
| Median | 3.188 |
| Max | 1336.65 |

The overall mean IAT (140.25 s) is **not** a usable model parameter: CV ≈ 2.0 and the distribution is strongly bimodal. The long gaps between bursts are part of the arrival process and were kept (never trimmed).

## 2. Regime decomposition

The tool's two-regime test finds a clean separation (threshold 17.85 s, log-separation 0.88, gap-to-burst ratio ≈ 161.5) → **two_regime**.

| Regime | n | Mean (s) | Std (s) | CV | Median (s) | Min (s) | Max (s) |
|---|---|---|---|---|---|---|---|
| Within-burst IAT | 24 | 2.444 | 2.381 | 0.975 | 1.443 | 0.563 | 9.873 |
| Between-burst gap | 13 | 394.672 | 357.469 | 0.906 | 294.136 | 32.267 | 1336.649 |

- **Bursts:** 14, sizes `[4, 9, 4, 5, 1, 1, 1, 1, 6, 1, 1, 1, 2, 1]` (sum 38), mean 2.714, max 9.
- **Between-burst gaps (13):** 858.66, 1336.65, 478.22, 61.95, 193.35, 239.22, 189.61, 524.73, 32.27, 294.14, 199.43, 423.18, 299.32 s. This is the dominant time scale (mean ≈ 395 s vs ≈ 2.4 s within bursts).
- **Within-burst IATs (24):** mostly 0.56–3.2 s with a few outliers up to 9.87 s (CV ≈ 0.98, roughly exponential-like).

## 3. Chosen model: `two_regime_bursts`

Rationale:
- `regimes.regime == "two_regime"` with a 161× gap-to-burst ratio — a single renewal/exponential IAT would misrepresent the process by ~2 orders of magnitude in the burst regime.
- `control_policies.release_rule` = "open (bursty releases)"; no WIP cap and no completion-triggered release detected (lift 0.86 < 1 within 5 s) → the process stays **open**; no `wip_controlled` model.
- No observed arrival times are replayed; the model is a generative burst process.

Spec `arrivals` (written via `draft_arrivals_spec`, numbers copied verbatim from `extract_inter_arrival_times`):

| Component | Family | Parameters | n |
|---|---|---|---|
| `burst_size` | categorical | values [1, 2, 4, 5, 6, 9], probs [0.5714, 0.0714, 0.1429, 0.0714, 0.0714, 0.0714], mean 2.714 | 14 |
| `intra_burst_iat` | empirical_quantiles | 21 quantiles (0.563 → 9.873 s), mean 2.4435 | 24 |
| `inter_burst_gap` | empirical_quantiles | 21 quantiles (32.27 → 1336.65 s), mean 394.6721 | 13 |

Empirical-quantile (empirical CDF) families are used for the two time processes because samples are small (n = 13, 24) and the gap distribution is clearly non-exponential (CV 0.91 but heavy right tail: max 1336.65 s ≈ 3.4× the mean); the distribution-fitting-agent may substitute a fitted parametric family (e.g. lognormal/gamma for gaps, exponential for intra-burst IATs) if goodness-of-fit supports it.

## 4. Variant mix verification

Empirical mix of the 38 releases vs spec `variants` probabilities:

| Variant | Empirical | Spec | Diff |
|---|---|---|---|
| WF_101 | 0.1579 | 0.1579 | 0.0 |
| WF_102 | 0.1316 | 0.1316 | 0.0 |
| WF_103 | 0.1316 | 0.1316 | 0.0 |
| WF_104 | 0.1316 | 0.1316 | 0.0 |
| WF_105 | 0.1053 | 0.1053 | 0.0 |
| WF_108 | 0.0789 | 0.0789 | 0.0 |
| WF_109 | 0.1053 | 0.1053 | 0.0 |
| WF_1106 | 0.1053 | 0.1053 | 0.0 |
| WF_1107 | 0.0526 | 0.0526 | 0.0 |

**No deviation** — the empirical mix matches the spec probabilities exactly (spec values were derived from this same 38-case sample). Bursts are variant-heterogeneous (each multi-case burst contains distinct variants), so variant assignment is independent of burst membership; the existing spec `variants` probabilities are retained unchanged.

## 5. Assumptions (autonomous mode)

1. Release time = first `scheduled` row per case (queue entry), per the extraction plan; this is the arrival into the system, not service start.
2. The 17.85 s regime threshold (tool-derived) cleanly separates the two regimes; no IAT was removed or trimmed.
3. The first burst (size 4) starts at the window start; the process is treated as open with no initial-burst offset parameter (the first release coincides with t0).
4. Small samples (13 gaps, 24 intra-burst IATs, 14 bursts) → empirical-quantile distributions as the safe default; parametric refitting is delegated to the distribution-fitting-agent.
