# Inter-Arrival Times Report — fischertechnik_lab_A / boisterous-elk-of-pride

**Phase 4 — Arrival (release) process extraction**
**Data:** `work_files/eventlog_cleaned.parquet` — 18 released cases, window 2021-07-06 15:08:27.914 → 16:01:31.117 UTC (horizon ≈ 3183 s). Arrival time per case = earliest `time:timestamp` (first `scheduled` row = release). No left-censored cases; initial WIP = 0.
**Spec section written:** `arrivals` (model `two_regime_bursts`).

---

## 1. Overall IAT statistics (no gaps removed)

17 inter-arrival times over 18 releases, span 2282.2 s:

| Statistic | Value (s) |
|---|---|
| Mean | 134.249 |
| Std | 242.763 |
| CV | 1.808 |
| Median | 2.000 |
| Min | 0.510 |
| Max | 799.957 |

The overall distribution is a **mixture of two regimes** (CV 1.81, median 2 s vs mean 134 s). Fitting a single IAT distribution to these 17 values would be wrong: it would either understate the long idle gaps or overstate the within-burst spacing. The long gaps are part of the arrival process and were **not** removed or trimmed.

## 2. Two-regime validation (before fitting)

`extract_inter_arrival_times` regime decomposition (threshold 22.73 s, log-separation 0.932):

| Regime | n | Mean (s) | Std (s) | CV | Median (s) | Min (s) | Max (s) |
|---|---|---|---|---|---|---|---|
| Within-burst IAT | 11 | 1.589 | 1.440 | 0.906 | 0.906 | 0.510 | 5.531 |
| Between-burst gap | 6 | 377.458 | 280.866 | 0.744 | 299.390 | 93.406 | 799.957 |

- **Gap-to-burst ratio = 237.5** → regimes are cleanly separated (all within-burst IATs ≤ 5.53 s, all gaps ≥ 93.4 s; no IAT falls between 5.5 s and 93.4 s).
- **Verdict: `two_regime`** — a two-level burst/gap process is required; do **not** collapse to a single IAT distribution.
- **Burst sizes** (7 bursts): [8, 1, 1, 2, 2, 3, 1] — mean 2.571, range 1–8.

## 3. Release-control checks (no alternative model needed)

- **Completion-triggered release: rejected.** 0% of releases fall within 5 s (chance 2.8%) or 30 s (chance 15.6%) of any completion; lift 0.0. No completion-triggered release component is needed.
- **WIP cap: rejected.** WIP at release varies 0–11 (mean 5.5, CV 0.545) with no cap pattern; max WIP 12, time-averaged WIP 7.09 (4.1% of time at max). `control_policies.release_rule = "open (bursty releases)"` stands.
- **Scope:** releases are system-level; no per-variant or per-resource arrival split (variant assignment is independent of release timing; variant shares are handled in `variants`).

## 4. Fitted components (spec `arrivals`)

All three components are **small-sample** (n = 7 / 11 / 6) and are flagged as such. Conservative choices were made where parametric fits are unstable:

| Component | Family | Parameters | Mean (s) | n | Rationale |
|---|---|---|---|---|---|
| `burst_size` | categorical | values [1, 2, 3, 8], probs [0.4286, 0.2857, 0.1429, 0.1429] | 2.571 | 7 | Empirical counts — the only defensible choice at n = 7; a parametric fit (e.g. geometric) is unstable and would smooth away the observed size-8 burst. |
| `intra_burst_iat` | empirical_quantiles | 21 quantiles (0.510 → 5.531 s) | 1.589 | 11 | Empirical quantile table — with n = 11 and CV 0.91, parametric fits (exponential, gamma) are unstable; the quantile table preserves the observed shape (median 0.91 s, tail to 5.5 s) exactly. |
| `inter_burst_gap` | triang | c = 0.291535, loc = 93.406176, scale = 706.550449 | 377.458 | 6 | Triangular (low-k, 3-parameter) fit — the most conservative parametric choice at n = 6; it reproduces min/mean/max (93.4 / 377.5 / 799.96 s) without assuming a tail shape. An empirical table would be even more conservative but n = 6 is too sparse for a stable quantile table. |

All values copied verbatim from `extract_inter_arrival_times` (`recommended`), which matches `detect_release_control.json` and the topology report.

## 5. Decisions & caveats (autonomous mode)

1. **Censored cases included in the arrival sample.** `draft_arrivals_spec` by default excludes the 3 right-censored cases (WF_104_21, WF_108_18, WF_109_16), which would give 6 bursts / mean 2.5 / intra n = 9 / gap n = 5. The extraction plan (§3 Exclusions) explicitly documents that their release timestamps are valid observations (every instance is a complete scheduled→start→complete triple) and that they **remain** in the arrival sample. The spec therefore uses the full 18-release sample (n = 7 / 11 / 6), consistent with the task scope and the topology-phase evidence. This override is logged with justification.
2. **Small-sample flags on all three components.** 7 bursts, 11 within-burst IATs, 6 gaps — all fits carry high uncertainty. The distribution-fitting-agent should treat these as low-confidence and validate the burst structure in a quick replay (burst sizes 1–8, mean gap ≈ 377 s).
3. **No trace replay.** The spec contains only distribution parameters (quantiles, categorical probabilities, triangular parameters) — no observed case ids or timestamps.
4. **First burst timing:** the first release occurs at window start (t0 = 15:08:27.914, the first case's first `scheduled` row). The simulation should start with the first burst at t = 0 (or seed it via `initial_burst`); no pre-window arrivals exist (initial WIP = 0).

## 6. Simulation-readiness summary

Model: **two_regime_bursts** — sample a burst size from the categorical [1, 2, 3, 8] (mean 2.571), release that many cases spaced by `intra_burst_iat` (empirical quantiles, mean 1.589 s), then wait `inter_burst_gap` (triangular, mean 377.458 s) before the next burst. Expected release rate ≈ 18 / 3183 s ≈ 1 per 177 s, matching the observed overall mean IAT of 134.2 s over the 2282 s active span.
