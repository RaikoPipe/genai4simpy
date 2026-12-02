# Inter-Arrival Times Report — Arrival / Release Process

**Phase 4 deliverable.** Spec section `arrivals` written as `two_regime_bursts`.

## 1. Data basis

- **All 38 cases** used, including the 3 failure-only cases (WF_102_16, WF_102_17, WF_104_9) — arrivals are real system inputs regardless of outcome.
- Release time per case = timestamp of its first `scheduled` row of `/hbw/unload` (the first activity), relative to t0 = 2021-06-30T15:24:34.013477+00:00.
- No censored cases to exclude (0 right/left-censored per extraction plan §1).
- First release at t_rel = 0.0 s (the first burst starts exactly at the window start); last release at t_rel = 5189.38 s.
- 37 IATs over a span of 5189.38 s.

## 2. Overall IAT statistics (no gaps removed)

| Statistic | Value (s) |
|---|---|
| n IATs | 37 |
| Mean | 140.254 |
| Std | 280.417 |
| CV | 1.999 |
| Median | 3.188 |
| Min | 0.563 |
| Max | 1336.649 |

The overall CV ≈ 2.0 and the huge min/max spread confirm the arrival process is **not** a single renewal process. The mixed mean IAT (140.25 s) is a mixture of two regimes and must **not** be used as a single exponential — it would misrepresent both the fast within-burst releases and the long idle gaps.

## 3. Regime decomposition (re-derived from the IAT sequence)

**Threshold:** 17.849 s (the tool's two-regime split; = 7.3× the within-burst mean of 2.4435 s). IAT < 17.849 s → within-burst; IAT ≥ 17.849 s → inter-burst gap.

**Sensitivity:** the segmentation is stable — thresholds of 10, 15, 17.849, 20, 25 and 30 s all yield the identical 14 bursts with identical sizes, because the observed IATs have a clean hole between 9.87 s (largest within-burst IAT) and 32.27 s (smallest gap).

**Result:** **14 bursts** (matches the topology evidence of 14 bursts, gap:burst ratio ≈ 161.5).

Burst sizes in order: [4, 9, 4, 5, 1, 1, 1, 1, 6, 1, 1, 1, 2, 1]

| Component | n | Mean (s) | Std (s) | CV | Median (s) | Min (s) | Max (s) |
|---|---|---|---|---|---|---|---|
| Within-burst IATs | 24 | 2.4435 | 2.3815 | 0.975 | 1.443 | 0.563 | 9.873 |
| Inter-burst gaps | 13 | 394.6721 | 357.4692 | 0.906 | 294.136 | 32.267 | 1336.649 |
| Burst sizes | 14 | 2.714 | 2.19 | — | 1 | 1 | 9 |

Gap:burst mean ratio = 394.67 / 2.44 = **161.5** — consistent with the topology report.

## 4. Distribution fits

### 4.1 Within-burst IATs (n = 24)

| Candidate | Parameters | KS D | KS p |
|---|---|---|---|
| **Exponential (chosen)** | scale = 2.4435 (rate = 0.409241 /s) | 0.2056 | 0.2285 |
| Gamma | a = 0.758, scale = 1.8605 | — | 0.0010 |
| Weibull | c = 0.704, scale = 2.2725 | — | 0.0141 |
| Uniform | (0.563, 9.873) | — | 0.0000 |

Exponential passes KS (p = 0.23); gamma and Weibull are rejected. CV ≈ 0.975 ≈ 1 is exactly the exponential signature.

### 4.2 Inter-burst gaps (n = 13)

| Candidate | Parameters | KS D | KS p |
|---|---|---|---|
| **Exponential (chosen)** | scale = 394.6721 (rate = 0.002534 /s) | 0.2276 | 0.4454 |
| Weibull | c = 0.957, scale = 424.84 | — | 0.5096 |
| Gamma | a = 0.595, scale = 464.52 | — | 0.0155 |
| Uniform | (32.27, 1336.65) | — | 0.0039 |

Exponential passes KS (p = 0.45); gamma and uniform rejected. Weibull also passes but with c ≈ 0.96 it is statistically indistinguishable from exponential; the simpler exponential is preferred. **Low-sample caveat:** n = 13, so the fit is flagged low-confidence; the exponential is the most parsimonious passing model.

### 4.3 Burst sizes (n = 14)

Observed counts: {1: 8, 2: 1, 4: 2, 5: 1, 6: 1, 9: 1}; mean 2.714, max 9.

| Candidate | Parameters | χ² | df | p |
|---|---|---|---|---|
| **Categorical (chosen)** | P(1)=0.5714, P(2)=0.0714, P(4)=0.1429, P(5)=0.0714, P(6)=0.0714, P(9)=0.0714 | — | — | — |
| Geometric | p = 0.3684 | 6.053 | 5 | 0.301 |
| Negative binomial | r = 0.348, p = 0.169 | 4.077 | 4 | 0.396 |

With only 14 observations, parametric discrete fits are underdetermined (both geometric and nbinom pass χ² but with very different shapes). The **empirical categorical** is chosen: it reproduces the observed burst-size distribution exactly, is the only defensible choice at n = 14, and is what the spec schema supports. Flagged low-confidence; a geometric with p ≈ 0.37 is a reasonable alternative if a parametric form is required downstream.

## 5. Chosen model and why

**`two_regime_bursts`** (spec section `arrivals`):

- `burst_size`: categorical {1: 0.5714, 2: 0.0714, 4: 0.1429, 5: 0.0714, 6: 0.0714, 9: 0.0714}, mean 2.714, n = 14
- `intra_burst_iat`: exponential, scale 2.4435 s (rate 0.409241 /s), n = 24
- `inter_burst_gap`: exponential, scale 394.6721 s (rate 0.002534 /s), n = 13

**Why:** the IAT sequence shows two cleanly separated regimes (161.5× mean ratio, empty IAT band 9.9–32.3 s, CV ≈ 2.0 overall). A single renewal model cannot represent both the rapid within-burst releases (mean 2.44 s) and the long idle periods (mean 394.7 s). The release rule is **open** (no WIP cap, no completion trigger — per control_policies), so no conditional arrival parameters are needed.

**Effective arrival rate:** 38 cases / 5189.38 s = **0.007323 /s** (≈ 1 case per 136.6 s on average). The model reproduces this: E[cases per burst] / E[cycle] = 2.714 / (394.67 + 2.714×2.4435) = 2.714 / 401.32 = 0.00676 /s (≈ 8% below the observed rate, an artifact of the finite window and the first burst at t = 0).

## 6. Assumptions (autonomous-mode resolutions)

1. **Threshold 17.849 s** for burst segmentation — the tool's two-regime split; verified stable across [10, 30] s (identical 14 bursts).
2. **First burst at t_rel = 0.0 s** — the first case is released exactly at the window start; the model starts with an immediate first burst (no initial delay parameter), consistent with `initial_state.wip_at_start = 0` and the observed data.
3. **Categorical burst sizes** instead of a parametric discrete fit — n = 14 is too small to discriminate between geometric and negative binomial; the empirical distribution is exact and schema-supported.
4. **Exponential for both continuous components** — both pass KS; simpler than the also-passing Weibull (c ≈ 0.96 ≈ 1) for the gaps.
5. **No gaps removed** — the long inter-burst gaps are part of the arrival process (idle periods between production batches), not outliers.
