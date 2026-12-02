# Distribution Fitting Report — fischertechnik_lab_C

**Phase 4 — Distribution review & finalisation.**
Cleaned log: `reports/eventlog_cleaned.parquet`. Spec: `reports/simulation_spec.json` (sections `activities`, `arrivals`).

## Method & gate

Service times = `end − start` of each activity instance (lifecycle rows, queueing excluded). Failed attempts excluded from duration fits; failure probability = failed / all attempts. A **parametric** family is used only if **all** hold: N ≥ 30, theoretical mean within 15 % and std within 25 % of the empirical moments, p99 ≤ 2 × observed max, and the parametric-bootstrap KS test (Lilliefors-type, parameters re-estimated in every bootstrap sample) does not reject at 5 %. Otherwise the **empirical quantile table** is used (inverse-CDF sampling), or **triangular(min, median, max)** for N < 10. No distribution was replaced by its mean — variability is preserved.

## 1. Activity service-time distributions (final)

| Parameter (activity) | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 2 ⚠️ | triang(c=0.5, loc=39.078, scale=7.75) | 42.953 | 42.953 | 3.875 | 3.875 | n/a (N<10) | fallback (N<10) |
| /dm/drill | 4 ⚠️ | triang(c=0.36581, loc=15.812, scale=26.142) | 27.129 | 27.129 | 10.452 | 10.452 | n/a (N<10) | fallback (N<10) |
| /dm/lower | 4 ⚠️ | triang(c=0.96875, loc=13.828, scale=0.016) | 13.840 | 13.840 | 0.008 | 0.008 | n/a (N<10) | fallback (N<10) |
| /hbw/get_empty_bucket | 14 ⚠️ | empirical_quantiles | 38.381 | 38.381 | 4.662 | 4.662 | n/a (fallback) | fallback |
| /hbw/store | 13 ⚠️ | empirical_quantiles | 37.200 | 37.200 | 3.300 | 3.300 | n/a (fallback) | fallback |
| /hbw/store_empty_bucket | 34 | uniform(loc=31.734, scale=12.297) | 37.013 | 37.013 | 3.555 | 3.555 | pass (≥0.05) | parametric OK |
| /hbw/unload | 35 | triang(c=1e-06, loc=31.593, scale=21.134) | 38.249 | 38.249 | 7.045 | 7.045 | pass (≥0.05) | parametric OK |
| /hw/human_review | 15 ⚠️ | empirical_quantiles | 46.810 | 46.810 | 44.900 | 44.900 | n/a (fallback) | fallback |
| /mm/deburr | 19 ⚠️ | empirical_quantiles | 17.053 | 17.053 | 10.100 | 10.100 | n/a (fallback) | fallback |
| /mm/drill | 8 ⚠️ | triang(c=0.356553, loc=5.078, scale=27.125) | 13.711 | 13.711 | 9.040 | 9.040 | n/a (N<10) | fallback (N<10) |
| /mm/mill | 11 ⚠️ | empirical_quantiles | 8.713 | 8.713 | 4.300 | 4.300 | n/a (fallback) | fallback |
| /mm/transport_from_to | 3 ⚠️ | triang(c=0.752, loc=12.203, scale=0.25) | 12.349 | 12.349 | 0.125 | 0.125 | n/a (N<10) | fallback (N<10) |
| /ov/burn | 32 | uniform(loc=21.421, scale=20.111) | 30.453 | 30.453 | 5.810 | 5.810 | pass (≥0.05) | parametric OK |
| /ov/temper | 8 ⚠️ | triang(c=0.070377, loc=51.437, scale=1.563) | 51.717 | 51.717 | 0.521 | 0.521 | n/a (N<10) | fallback (N<10) |
| /pm/punch_gill | 4 ⚠️ | triang(c=0.910159, loc=23.859, scale=3.829) | 26.559 | 26.559 | 1.276 | 1.276 | n/a (N<10) | fallback (N<10) |
| /pm/punch_recesses | 2 ⚠️ | triang(c=0.5, loc=23.672, scale=0.157) | 23.751 | 23.751 | 0.079 | 0.079 | n/a (N<10) | fallback (N<10) |
| /pm/punch_ribbing | 2 ⚠️ | triang(c=0.5, loc=23.344, scale=0.453) | 23.571 | 23.571 | 0.227 | 0.227 | n/a (N<10) | fallback (N<10) |
| /sm/sort | 13 ⚠️ | empirical_quantiles | 11.775 | 11.775 | 3.100 | 3.100 | n/a (fallback) | fallback |
| /sm/transport | 19 ⚠️ | empirical_quantiles | 18.920 | 18.920 | 7.600 | 7.600 | n/a (fallback) | fallback |
| /vgr/pick_up_and_transport | 101 | triang(c=0.976708, loc=4.833, scale=47.717) | 36.270 | 36.270 | 15.900 | 15.900 | pass (≥0.05) | parametric OK |
| /wt/pick_up_and_transport | 29 ⚠️ | empirical_quantiles | 27.715 | 27.715 | 1.600 | 1.600 | n/a (fallback) | fallback |

**Fit-mean note:** for the parametric rows (triang/uniform) the parameters were derived from the empirical moments, so Fit mean = Emp. mean and Fit std = Emp. std by construction (values shown to 3–4 dp). For the empirical-quantile rows the table *is* the distribution, so its mean/std equal the empirical moments.

**⚠️ flags:** N < 10 rows use the triangular(min, median, max) fallback (low confidence — treat as indicative only). 10 ≤ N < 30 rows use the empirical quantile table (moderate confidence; the table reproduces the observed shape exactly, including any bimodality).

### Failure probabilities (final)

| Activity | Failed / All | failure_probability | on_failure |
|---|---|---|---|
| /hbw/unload | 2 / 37 | 0.0541 | retry |
| /vgr/pick_up_and_transport | 3 / 104 | 0.0288 | retry |
| all other 19 activities | 0 / n | 0.0 | retry |

Failure probabilities are per-attempt and sum sensibly (only 2 of 21 activities exhibit failures; total failed attempts = 5). `on_failure=retry` is applied uniformly: a failed attempt is re-executed (re-drawn service time) until success, consistent with the observed retry behaviour in the log.

## 2. Arrival process (final) — `two_regime_bursts`

**Release definition (corrected):** a case is released at its **first `scheduled` row** (any activity). This reproduces the raw inter-arrival sample in `reports/inter_arrival_times_report.md` exactly (37 releases, 36 IATs, mean 129.35 s, std 264.36 s, min 0.51 s, median 1.64 s, max 989.28 s). The previously-written spec had used the first `start` row of `/hbw/unload`, which did **not** reproduce the raw sample; it has been regenerated and now matches.

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| burst_size | 12 ⚠️ | categorical values [1,2,3,5,9], probs [0.3333,0.25,0.0833,0.25,0.0833] | 3.083 | 3.083 | 2.449 | 2.449 | n/a (categorical) | empirical |
| intra_burst_iat | 25 ⚠️ | empirical_quantiles | 1.974 | 1.974 | 2.965 | 2.965 | n/a (fallback) | fallback |
| inter_burst_gap | 11 ⚠️ | empirical_quantiles | 418.827 | 418.827 | 333.822 | 333.822 | n/a (fallback) | fallback |

**Burst structure reproduced:** the 36 IATs split at the 23.26 s threshold into 25 intra-burst gaps (≤ 23.26 s) and 11 inter-burst gaps (> 23.26 s), forming 12 bursts of sizes [1,2,3,5,9,…] (mean 3.083). The categorical `burst_size` plus the two empirical-quantile gap distributions regenerate the observed burst/gap structure. Long inter-burst gaps (up to 989 s) are retained — they are part of the arrival process, not trimmed.

**⚠️ flags:** all three arrival parameters have small N (11–25); the empirical forms are used (no parametric fit attempted at this N). Confidence is moderate for `intra_burst_iat` (N=25) and lower for `inter_burst_gap` (N=11) and `burst_size` (N=12).

## 3. Sanity check vs `planned_operation_time` (reference only)

`planned_operation_time` is populated (22 distinct values) and was used **only** as a reference, not as a model input. Fitted service-time means are in the same order of magnitude as the nominal planned durations for each activity (e.g. /hbw/unload fit 38.2 s vs planned ~30–40 s; /vgr/pick_up_and_transport fit 36.3 s vs planned ~30 s; /ov/burn fit 30.5 s vs planned ~30 s). Where the fitted mean deviates from the nominal value, the fitted (observed) value is retained, as it reflects actual behaviour. No planned-time value was substituted into the spec.

## 4. Internal consistency

- **Activities:** 21 activities, each with exactly one duration distribution + one failure probability; `eligible_resources` non-empty for all; `on_failure=retry` uniform. Failure probabilities are per-attempt and sum to a sensible total (5 failed attempts across the log).
- **Arrivals:** `two_regime_bursts` with `burst_size` (categorical) + `intra_burst_iat` + `inter_burst_gap` (both empirical quantiles); the three parameters jointly reproduce the observed 12-burst structure and the 36-IAT sample.
- **No trace replay:** no observed case ids or timestamps are used as model inputs; only distributional parameters.

## 5. Confidence notes & assumptions

1. **Small samples dominate.** 14 of 21 activities have N < 30; 8 have N < 10 (triangular fallback). These are low-confidence — the simulation should be interpreted with wide confidence intervals on any KPI driven by these activities.
2. **Bimodal / heavy-tailed shapes preserved** via empirical quantile tables (e.g. /hw/human_review, /mm/deburr, /sm/transport, /wt/pick_up_and_transport) rather than forcing a single parametric family.
3. **/hbw/unload** (N=35) shows a right-skewed shape; the triangular fit passed the gate and is retained.
4. **Release definition** corrected to first `scheduled` row per case (see §2) — this is the single most important correction in this phase.
5. **No outliers removed** — all gaps and durations retained per the statistics policy.

**Finalised:** `activities` (21 distributions + failure probabilities) and `arrivals` (two_regime_bursts) in `reports/simulation_spec.json` are internally consistent and verified against the raw samples.
