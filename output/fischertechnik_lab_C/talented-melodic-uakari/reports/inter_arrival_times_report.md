# Inter-Arrival Times Report — Fischertechnik Lab C

**Data:** `work_files/eventlog_cleaned.parquet` — 37 cases, window 2021-07-01 18:48:23.227 → 20:19:24 UTC (5,461.5 s).
**Release time definition:** first `scheduled` lifecycle row per case (case release, not service start — service start is delayed by queueing at `/hbw/unload`). All 37 cases fully observed; no censored cases excluded.
**Spec section written:** `arrivals` in `reports/simulation_spec.json` (model `two_regime_bursts`).

---

## 1. Overall IAT statistics (no gaps removed)

| Statistic | Value (s) |
|---|---|
| Cases / IATs | 37 / 36 |
| Span (first→last release) | 4,656.44 |
| Mean | 129.35 |
| Std | 264.36 |
| CV | 2.044 |
| Min | 0.510 |
| Median | 1.641 |
| Max | 989.276 |

The overall mean IAT (129.3 s) is a **mixture of two regimes** and must not be used as a single arrival rate: it would overstate the arrival rate by ~3× (37 cases / 4,656 s ≈ 1 per 126 s, but 11 of the 36 IATs are inter-burst gaps totalling 4,607 s).

## 2. Regime decomposition (two-regime, confirmed)

`extract_inter_arrival_times` finds `regime = two_regime` with a gap-to-burst ratio of **212.2×** (auto threshold 23.26 s). The extraction plan's explicit threshold of **30 s** (gap > 30 s starts a new burst) sits far above the max within-burst IAT (16.25 s) and below the min observed gap (33.30 s); segmentation is identical under any threshold in (16.25, 33.30) s, so it is robust.

### 2.1 Bursts (n = 12)

| Burst | Start (s) | Size |
|---|---|---|
| 1 | 0.000 | 9 |
| 2 | 996.979 | 1 |
| 3 | 1,413.797 | 5 |
| 4 | 1,910.088 | 5 |
| 5 | 2,608.796 | 2 |
| 6 | 2,744.979 | 2 |
| 7 | 2,811.406 | 2 |
| 8 | 3,099.485 | 1 |
| 9 | 3,985.241 | 1 |
| 10 | 4,018.538 | 5 |
| 11 | 4,115.210 | 1 |
| 12 | 4,636.694 | 3 |

**Burst size distribution** (n = 12): empirical mass function — 1: 0.3333, 2: 0.25, 3: 0.0833, 5: 0.25, 9: 0.0833; mean 3.083.
Candidate fits: geometric (p = 0.3243, KS p = 0.127) and negative-binomial (k = 4.49, p = 0.593, MLE) both fit acceptably, but with n = 12 the **empirical mass function is the safe default** (per extraction plan §1.3) and is what the spec uses.

### 2.2 Inter-burst gaps (n = 11)

Values (s): 989.276, 416.818, 492.682, 695.172, 134.766, 65.172, 286.532, 885.756, 33.297, 86.141, 521.484.

| Statistic | Value (s) |
|---|---|
| Mean | 418.827 |
| Median | 416.818 |
| Min / Max | 33.297 / 989.276 |
| Std / CV | 334.421 / 0.798 |

Goodness-of-fit (KS, parameters MLE/MOM):

| Family | Params | KS stat | KS p |
|---|---|---|---|
| **Exponential** | scale = 418.827 | **0.176** | **0.829** |
| Uniform | loc = 33.30, scale = 955.98 | 0.258 | 0.392 |
| Gamma | a = 0.494, loc = 33.30, scale = 587.64 | 0.296 | 0.240 |
| Lognormal | sigma = 11.03, loc = 33.30, scale = 8.38 | 0.457 | 0.013 |

**Exponential is the best fit** (lowest KS statistic, p = 0.83) and is the recommended parametric model for the gap process. **Small-sample caveat (n = 11):** all of exponential/uniform/gamma are statistically indistinguishable at this sample size; the exponential is preferred for its parsimony and its clean memoryless interpretation (time until the next release batch). The spec stores the empirical quantiles (21-point) as the primary model, with the exponential fit (scale = 418.827 s) as the parametric alternative.

### 2.3 Within-burst IATs (n = 25)

Values (s): 0.922, 0.655, 0.510, 1.959, 0.890, 0.938, 1.078, 0.750, 0.526, 1.099, 0.938, 1.047, 1.397, 0.655, 0.557, 0.927, 1.416, 1.256, 1.547, 3.562, 3.438, 1.735, 1.797, 16.250, 3.494.

| Statistic | Value (s) |
|---|---|
| Mean | 1.974 |
| Median | 1.078 |
| Min / Max | 0.510 / 16.250 |
| Std / CV | 3.105 / 1.573 |

Goodness-of-fit (KS):

| Family | Params | KS stat | KS p |
|---|---|---|---|
| **Lognormal** | sigma = 1.331, loc = 0.478, scale = 0.602 | **0.148** | **0.589** |
| Exponential | scale = 1.974 | 0.228 | 0.127 |
| Gamma | a = 0.264, loc = 0.510, scale = 6.082 | 0.292 | 0.022 |
| Uniform | loc = 0.510, scale = 15.740 | 0.766 | <0.001 |

The distribution is **right-skewed with a tight core** (18 of 25 values ≤ 1.83 s) plus a few outliers (3.4–3.6 s and one 16.25 s). Lognormal is the best fit (KS p = 0.59); exponential is a close, simpler alternative (p = 0.13). The plan's "near-constant" hypothesis is only partially supported — a constant (mean 1.97 s) would understate the tight core (median 1.08 s). The spec stores the empirical quantiles (21-point) as the primary model, with lognormal (sigma = 1.331, loc = 0.478, scale = 0.602) as the recommended parametric fit.

### 2.4 First-release offset

The first case (WF_101_25) is released **exactly at t0** (offset = 0.0 s), and the first burst of 9 cases completes within 7.7 s of t0. The log window therefore starts mid-burst; the simulation should start with the first burst released at t = 0 (size drawn from the burst-size distribution, or fixed at 9 for a warm-start matching the trace).

## 3. Chosen model and why

**Model: `two_regime_bursts`** (spec `arrivals`):

- **Release rule:** open (no WIP cap, no completion trigger — verified in topology phase; `control_policies.release_rule = "open (bursty releases)"`), so `wip_controlled` is not applicable.
- **Burst size:** empirical categorical mass function over {1, 2, 3, 5, 9} with probs {0.3333, 0.25, 0.0833, 0.25, 0.0833} (mean 3.083, n = 12). Empirical default per plan §1.3 — n = 12 is too small to trust a parametric discrete fit.
- **Inter-burst gap:** empirical quantiles (n = 11, mean 418.83 s); recommended parametric fit **exponential, scale = 418.827 s** (KS p = 0.83).
- **Within-burst IAT:** empirical quantiles (n = 25, mean 1.974 s); recommended parametric fit **lognormal (sigma = 1.331, loc = 0.478, scale = 0.602)** (KS p = 0.59).
- **Initial burst:** offset 0.0 s from t0 (first case released at t0; first burst size 9).

**Why not the alternatives:**
- *Single renewal process on the mixed mean IAT (129.3 s):* rejected — CV 2.04 and a 212× regime separation; a single exponential would generate arrivals inside the observed 33–989 s gaps, inflating the arrival rate ~3×.
- *`wip_controlled`:* rejected — release is open; max WIP 9 is a consequence of burst size, not a cap (no completion-triggered release observed).
- *Constant within-burst IAT:* rejected in favour of the empirical/lognormal model — the core is tight (median 1.08 s) but the tail (up to 16.25 s) is material.

**No trace replay:** the spec contains only distribution parameters (mass functions, quantiles, fit parameters) — no observed case ids or timestamps.

## 4. Assumptions (documented)

1. Release time = first `scheduled` row per case (case enters the system), not the `start` row (service start, delayed by queueing).
2. Burst segmentation threshold = 30 s; segmentation is invariant for any threshold in (16.25, 33.30) s given the 212× regime separation.
3. The 11 inter-burst gaps are part of the arrival process (idle periods between release batches) — never trimmed as outliers.
4. Small samples (n = 11 gaps, n = 12 bursts, n = 25 intra-burst IATs): parametric fits are preliminary; empirical quantiles are the primary spec model, parametric fits are the recommended alternatives for simulation.
5. The first burst (9 cases at t0) is modelled as an initial burst at offset 0 s; whether the true process had a preceding gap before t0 is unobservable (window starts at t0).
