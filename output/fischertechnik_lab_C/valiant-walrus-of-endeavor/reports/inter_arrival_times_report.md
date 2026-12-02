# Inter-Arrival Times Report — Fischertechnik Lab C (Phase 4)

**Basis:** `eventlog_cleaned.parquet` (37 cases, window 2021-07-01 18:48:23.227 → 20:19:24.734 UTC, 5,461.5 s). Release time per case = earliest `time:timestamp` of the case (the `scheduled` row of its first activity instance). No censored cases to exclude (`detect_censoring`: 0 left/right-censored).

## 1. Overall IAT statistics (no gaps removed)

| Statistic | Value (s) |
|---|---|
| Cases (arrivals) | 37 |
| IAT observations | 36 |
| Span (first → last release) | 4,656.44 |
| Mean | 129.35 |
| Std | 264.36 |
| CV | 2.04 |
| Min | 0.51 |
| Median | 1.64 |
| Max | 989.28 |
| Zero IATs | 0 |

The high CV (2.04) and the bimodal spread (median 1.64 s vs. max 989.3 s) indicate a non-homogeneous arrival process. The long gaps are **not** outliers — they are the idle periods between release batches and are retained.

## 2. Regime decomposition

`extract_inter_arrival_times` found a **two_regime** structure (threshold 23.26 s, log-separation 0.888, gap-to-burst ratio ≈ 212.2):

| Component | n | Mean (s) | Std (s) | CV | Median (s) | Min (s) | Max (s) |
|---|---|---|---|---|---|---|---|
| Within-burst IAT | 25 | 1.97 | 3.11 | 1.57 | 1.08 | 0.51 | 16.25 |
| Inter-burst gap IAT | 11 | 418.83 | 334.42 | 0.80 | 416.82 | 33.30 | 989.28 |
| Burst size | 12 bursts | 3.08 | — | — | — | 1 | 9 |

- **Burst sizes (12 observations):** 9, 1, 5, 5, 2, 2, 2, 1, 1, 5, 1, 3 → categorical {1: 0.3333, 2: 0.25, 3: 0.0833, 5: 0.25, 9: 0.0833}, mean 3.08.
- **Within-burst IAT:** tight, mostly 0.5–3.5 s with one 16.25 s outlier (kept; no data defect).
- **Inter-burst gap IAT:** mean 418.8 s (≈ 7 min), median 416.8 s, range 33.3–989.3 s.

## 3. Chosen model: `two_regime_bursts`

**Why:** the regime test returned `two_regime` with a gap-to-burst ratio of ≈ 212 — a single renewal process on the mixed mean IAT (129.3 s) would understate the idle gaps and overstate the release rate. `control_policies.release_rule` is "open (bursty releases)" — no WIP cap, so `wip_controlled` does not apply.

Spec `arrivals` (written via `draft_arrivals_spec`, numbers copied verbatim from `extract_inter_arrival_times`):

- `burst_size`: categorical, values [1, 2, 3, 5, 9], probs [0.3333, 0.25, 0.0833, 0.25, 0.0833], n = 12.
- `intra_burst_iat`: empirical_quantiles (21 quantiles), mean 1.9737 s, n = 25.
- `inter_burst_gap`: empirical_quantiles (21 quantiles), mean 418.8268 s, n = 11.

Empirical quantiles are used for the two IAT components because n (25 and 11) is too small for reliable parametric fits; the quantile tables preserve the observed variability (including the 16.25 s within-burst outlier and the 33.3 s short gap) without trimming.

## 4. Variant mix (confirmed, no per-variant arrival process)

Release mix over all 37 released cases (verified from the log, matches the spec's expected mix):

| Variant | Count | Share |
|---|---|---|
| WF_1106 | 6 | 0.1622 |
| WF_102 | 5 | 0.1351 |
| WF_103 | 5 | 0.1351 |
| WF_101 | 4 | 0.1081 |
| WF_105 | 4 | 0.1081 |
| WF_1107 | 4 | 0.1081 |
| WF_104 | 3 | 0.0811 |
| WF_108 | 3 | 0.0811 |
| WF_109 | 3 | 0.0811 |

**No per-variant arrival process is modelled:** 37 releases split across 9 variants (3–6 each) is far too little data, and there is no evidence of variant-specific release timing (releases of different variants interleave within the same bursts).

## 5. Decisions & assumptions

1. **Release = first `scheduled` row per case** (request queued at the first resource), not the `start` row — service start is delayed by queueing and would bias IATs.
2. **First release coincides with window start** (18:48:23.227 = earliest timestamp in the log) and initial WIP = 0, so the arrival process is the sole case source; no left-censoring adjustment needed.
3. **Gaps retained, not trimmed** — the 11 inter-burst gaps (up to 989.3 s) are part of the arrival process; the mixed mean IAT of 129.3 s is reported for reference only and is **not** used as a model parameter.
4. **No WIP cap** — `release_rule` is open; `wip_controlled` model not applicable.
5. **Empirical quantiles over parametric fits** for the IAT components (small n); burst size as a categorical (12 observations).
