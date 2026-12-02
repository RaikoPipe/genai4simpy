# Inter-Arrival Times Report — Case Release (Arrival) Process, Fischertechnik Lab B

Phase 4, Extraction E4. Release time per case = scheduled timestamp of the case's first instance (`/hbw/unload` on hbw_2). No censored cases (initial WIP = 0, no left censoring), so all 38 cases are included.

## 1. Release-time series (38 releases)

Window: 2021-06-30 15:24:34.013 → 17:03:37.726 UTC (horizon 5943.71 s). First release at t0 (offset 0.0 s); last release at offset 5189.38 s.

| # | Case | Release (UTC) | Offset (s) | IAT (s) | Regime |
|---|------|---------------|-----------:|--------:|--------|
| 1 | WF_101_13 | 15:24:34.013 | 0.000 | — | burst 1 |
| 2 | WF_102_14 | 15:24:35.384 | 1.371 | 1.371 | intra |
| 3 | WF_103_14 | 15:24:36.496 | 2.483 | 1.112 | intra |
| 4 | WF_104_7 | 15:24:37.811 | 3.798 | 1.315 | intra |
| 5 | WF_101_14 | 15:38:56.468 | 862.455 | 858.657 | **gap** |
| 6 | WF_102_15 | 15:38:57.356 | 863.342 | 0.888 | intra |
| 7 | WF_103_15 | 15:38:58.323 | 864.310 | 0.967 | intra |
| 8 | WF_104_8 | 15:38:58.886 | 864.872 | 0.563 | intra |
| 9 | WF_105_8 | 15:38:59.590 | 865.576 | 0.704 | intra |
| 10 | WF_1106_6 | 15:39:00.296 | 866.283 | 0.706 | intra |
| 11 | WF_108_7 | 15:39:02.140 | 868.127 | 1.844 | intra |
| 12 | WF_109_5 | 15:39:02.893 | 868.880 | 0.752 | intra |
| 13 | WF_1107_6 | 15:39:09.589 | 875.576 | 6.696 | intra |
| 14 | WF_102_16 | 16:01:26.238 | 2212.224 | 1336.649 | **gap** |
| 15 | WF_101_15 | 16:01:27.946 | 2213.933 | 1.708 | intra |
| 16 | WF_104_9 | 16:01:30.275 | 2216.262 | 2.329 | intra |
| 17 | WF_103_16 | 16:01:31.790 | 2217.777 | 1.515 | intra |
| 18 | WF_104_10 | 16:09:30.007 | 2695.993 | 478.216 | **gap** |
| 19 | WF_105_9 | 16:09:35.862 | 2701.849 | 5.856 | intra |
| 20 | WF_1106_7 | 16:09:36.515 | 2702.501 | 0.652 | intra |
| 21 | WF_108_8 | 16:09:41.902 | 2707.889 | 5.388 | intra |
| 22 | WF_109_6 | 16:09:51.775 | 2717.762 | 9.873 | intra |
| 23 | WF_102_17 | 16:10:53.725 | 2779.712 | 61.950 | **gap** |
| 24 | WF_101_16 | 16:14:07.078 | 2963.065 | 193.353 | **gap** |
| 25 | WF_103_17 | 16:18:06.301 | 3202.287 | 239.223 | **gap** |
| 26 | WF_102_18 | 16:21:15.915 | 3391.902 | 189.614 | **gap** |
| 27 | WF_109_7 | 16:30:00.646 | 3926.633 | 524.731 | **gap** |
| 28 | WF_1107_7 | 16:30:04.868 | 3930.854 | 4.222 | intra |
| 29 | WF_1106_8 | 16:30:05.491 | 3931.478 | 0.624 | intra |
| 30 | WF_105_10 | 16:30:06.141 | 3932.128 | 0.650 | intra |
| 31 | WF_101_17 | 16:30:09.147 | 3935.134 | 3.006 | intra |
| 32 | WF_104_11 | 16:30:11.863 | 3937.850 | 2.716 | intra |
| 33 | WF_108_9 | 16:30:44.131 | 3970.117 | 32.267 | **gap** |
| 34 | WF_103_18 | 16:35:38.266 | 4264.253 | 294.136 | **gap** |
| 35 | WF_109_8 | 16:38:57.701 | 4463.688 | 199.435 | **gap** |
| 36 | WF_101_18 | 16:46:00.886 | 4906.872 | 423.184 | **gap** |
| 37 | WF_105_11 | 16:46:04.074 | 4910.060 | 3.188 | intra |
| 38 | WF_1106_9 | 16:51:03.396 | 5189.382 | 299.322 | **gap** |

## 2. Overall IAT statistics (no gaps removed)

n = 37 IATs: mean 140.254 s, std 280.417 s, CV 1.999, median 3.188 s, min 0.563 s, max 1336.649 s, skewness 2.741.

The overall mean mixes two regimes and must not be used as a single exponential rate.

## 3. Burst segmentation

Two-regime decomposition (tool `extract_inter_arrival_times`, corroborated by `detect_release_control`):

- **Regime: two_regime** — log separation 0.882, gap-to-burst mean ratio 161.5.
- **Threshold: 17.849 s** (tool-derived, between max intra-burst IAT 9.873 s and min gap 32.267 s).
  - Note: the plan's suggested 60 s threshold would mis-segment: the 32.267 s gap (WF_108_9) would be classified intra-burst, merging bursts 12 and 13 and yielding 13 bursts instead of 14. The 17.849 s threshold reproduces the confirmed 14-burst structure exactly.
- **Intra-burst IAT**: n = 24, mean 2.444 s, std 2.381 s, CV 0.975, median 1.443 s, min 0.563 s, max 9.873 s, skew 1.662.
- **Inter-burst gap IAT**: n = 13, mean 394.672 s, std 357.469 s, CV 0.906, median 294.136 s, min 32.267 s, max 1336.649 s, skew 1.565.
- **Burst sizes** (14 bursts): [4, 9, 4, 5, 1, 1, 1, 1, 6, 1, 1, 1, 2, 1] — mean 2.714, max 9, total 38.

Burst start offsets (s): 0.0, 862.5, 2212.2, 2696.0, 2779.7, 2963.1, 3202.3, 3391.9, 3926.6, 3970.1, 4264.3, 4463.7, 4906.9, 5189.4.

## 4. Candidate distributions per component

### 4.1 Burst size (n = 14)
Observed counts: 1×7, 2×1, 4×2, 5×1, 6×1, 9×1 (mean 2.714).

| Candidate | Params | KS D | KS p |
|---|---|---:|---:|
| Geometric | p = 0.3784 | 0.307 | 0.114 |
| Poisson | λ = 2.643 | 0.312 | 0.104 |
| **Empirical categorical (chosen)** | see spec | — | — |

Both parametric fits are not rejected, but with n = 14 neither is well identified (the geometric cannot produce the observed 9 without a heavy tail it does not have, and the Poisson mean 2.643 ≠ sample mean 2.714). **Chosen: empirical categorical** — values [1, 2, 4, 5, 6, 9], probs [0.5714, 0.0714, 0.1429, 0.0714, 0.0714, 0.0714] (verbatim from tool). Small-sample caveat: 8 of 14 probabilities rest on a single observation.

### 4.2 Intra-burst IAT (n = 24)

| Candidate | Params | KS D | KS p |
|---|---|---:|---:|
| Exponential | λ = 0.40924 (mean 2.444 s) | 0.206 | 0.228 |
| Lognormal | shape 1.586, scale 0.745 | 0.091 | 0.977 |
| **Empirical quantiles (chosen)** | 21-point quantile table | — | — |

Exponential is not rejected (CV ≈ 0.975 ≈ 1 is consistent), but the lognormal fits better and n = 24 is small. **Chosen: empirical quantiles** (verbatim from tool) — robust, no parametric assumption, preserves the observed shape including the 9.87 s tail.

### 4.3 Inter-burst gap IAT (n = 13)

| Candidate | Params | KS D | KS p |
|---|---|---:|---:|
| Exponential | λ = 0.00253 (mean 394.67 s) | 0.228 | 0.445 |
| Lognormal | shape 10.214, scale 14.449 | 0.451 | 0.006 |
| **Empirical quantiles (chosen)** | 21-point quantile table | — | — |

Exponential is not rejected (CV 0.906 ≈ 1); the fitted lognormal is rejected (p = 0.006) and its shape parameter (10.2) is an artifact of the tiny sample. **Chosen: empirical quantiles** (verbatim from tool). Small-sample caveat: n = 13 — the 95th percentile (1049.9 s) and max (1336.6 s) are single observations; the empirical table is the least-committal choice. An exponential with mean 394.67 s is an acceptable simpler alternative if the simulator prefers parametric forms.

## 5. Chosen model

**`two_regime_bursts`** (spec section `arrivals`):

- `burst_size`: categorical, values [1, 2, 4, 5, 6, 9], probs [0.5714, 0.0714, 0.1429, 0.0714, 0.0714, 0.0714], mean 2.714, n = 14.
- `intra_burst_iat`: empirical quantiles, mean 2.444 s, n = 24.
- `inter_burst_gap`: empirical quantiles, mean 394.672 s, n = 13.
- `initial_burst`: deterministic size 4 (first observed burst at t0, 4 cases within 3.8 s); initial WIP = 0 preserved — the burst is released at simulation time 0.

Why: the two regimes are strongly separated (ratio 161.5, log separation 0.882) and the 14-burst structure is reproduced exactly; a single renewal process cannot represent sub-second-to-10 s intra-burst spacing alongside 32–1337 s gaps. Release rule is open (no WIP cap, no completion-triggered release — `detect_release_control` verdict "open (bursty releases)"), so no controller parameters are needed.

## 6. Validation hooks (for Phase 5)

- Simulated burst count/size distribution vs the 14 observed bursts (sizes above) over a comparable ~5944 s window.
- Simulated intra-burst IAT mean ≈ 2.44 s and gap IAT mean ≈ 394.7 s.
- Overall release rate ≈ 38 cases / 5944 s ≈ 0.0064 cases/s (mean IAT 140.25 s).
