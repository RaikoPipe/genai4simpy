# Distribution Fitting Report (Finalized)

## 1. Scope

| Property | Value |
|---|---|
| Activity instances (successful) | 374 |
| Failed instances (excluded) | 5 |
| Distinct activities | 21 |
| Arrival bursts | 12 |
| Cases | 37 |
| Fitting tool | `fit_activity_durations` (service times), `extract_inter_arrival_times` (arrivals) |
| Parametric gate threshold | N ≥ 30, mean within 15 %, std within 25 %, p99 ≤ 2× max, bootstrap KS p > 0.05 |

## 2. Gate Criteria (Enforced)

A parametric family is used **only** when ALL of the following hold:

| Criterion | Threshold |
|---|---|
| Sample size | N ≥ 30 |
| Theoretical mean vs empirical | Within 15 % |
| Theoretical std vs empirical | Within 25 % |
| Tail check (p99) | ≤ 2 × observed max |
| Bootstrap KS test (Lilliefors-corrected, B=99) | p > 0.05 |

When any criterion fails, the recommendation falls back to **empirical_quantiles** (inverse-CDF sampling) for N ≥ 10, or **triangular(min, median, max)** for N < 10.

## 3. Activity Service-Time Distributions

### 3.1 Parametric Fits (Gate Passed)

Four activities have N ≥ 30 and passed all gate criteria:

| Activity | N | Family | Params | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|---|
| /hbw/store_empty_bucket | 34 | uniform | loc=31.734, scale=12.297 | 37.01 | 37.88 | 3.70 | 3.55 | 0.26 | ✅ PASS |
| /hbw/unload | 35 | triang | loc=31.593, c=1e-06, scale=21.134 | 38.25 | 38.64 | 5.22 | 4.98 | 0.27 | ✅ PASS |
| /ov/burn | 32 | uniform | loc=21.421, scale=20.111 | 30.45 | 31.48 | 6.05 | 5.81 | 0.17 | ✅ PASS |
| /vgr/pick_up_and_transport | 101 | triang | loc=4.833, c=0.977, scale=47.717 | 36.27 | 36.27 | 11.97 | 11.12 | 0.09 | ✅ PASS |

### 3.2 Empirical Quantile Fallbacks (10 ≤ N < 30)

Eight activities have 10–29 observations. No parametric fit passed the gate (all rejected by N < 30 rule). Empirical quantile tables are used:

| Activity | N | Emp. mean | Emp. std | CV | Gate |
|---|---|---|---|---|---|
| ⚠️ /hbw/get_empty_bucket | 14 | 38.38 | 4.23 | 0.11 | N < 30 → empirical_quantiles |
| ⚠️ /hbw/store | 13 | 37.20 | 3.44 | 0.09 | N < 30 → empirical_quantiles |
| ⚠️ /hw/human_review | 15 | 46.81 | 54.25 | 1.16 | N < 30 → empirical_quantiles |
| ⚠️ /mm/deburr | 19 | 17.05 | 12.00 | 0.70 | N < 30 → empirical_quantiles |
| ⚠️ /mm/mill | 11 | 8.71 | 4.45 | 0.51 | N < 30 → empirical_quantiles |
| ⚠️ /sm/sort | 13 | 11.78 | 3.35 | 0.28 | N < 30 → empirical_quantiles |
| ⚠️ /sm/transport | 19 | 18.92 | 9.82 | 0.52 | N < 30 → empirical_quantiles |
| ⚠️ /wt/pick_up_and_transport | 29 | 27.72 | 1.69 | 0.06 | N < 30 → empirical_quantiles |

### 3.3 Triangular Fallbacks (N < 10)

Nine activities have fewer than 10 observations. Triangular(min, median, max) is used:

| Activity | N | Emp. mean | Emp. std | CV | Gate |
|---|---|---|---|---|---|
| ⚠️ /dm/cylindrical_drill | 2 | 42.95 | 5.48 | 0.13 | N < 10 → triang |
| ⚠️ /dm/drill | 4 | 27.13 | 10.93 | 0.40 | N < 10 → triang |
| ⚠️ /dm/lower | 4 | 13.84 | 0.008 | 0.001 | N < 10 → triang |
| ⚠️ /mm/drill | 8 | 13.71 | 9.06 | 0.66 | N < 10 → triang |
| ⚠️ /mm/transport_from_to | 3 | 12.35 | 0.13 | 0.01 | N < 10 → triang |
| ⚠️ /ov/temper | 8 | 51.72 | 0.52 | 0.01 | N < 10 → triang |
| ⚠️ /pm/punch_gill | 4 | 26.56 | 1.81 | 0.07 | N < 10 → triang |
| ⚠️ /pm/punch_recesses | 2 | 23.75 | 0.11 | 0.005 | N < 10 → triang |
| ⚠️ /pm/punch_ribbing | 2 | 23.57 | 0.32 | 0.01 | N < 10 → triang |

## 4. Arrival Process Distributions

The arrival process uses a **two_regime_bursts** model with three distributions:

| Parameter | N | Recommended | Emp. mean | Gate |
|---|---|---|---|---|
| burst_size | 12 | categorical {1:0.333, 2:0.250, 3:0.083, 5:0.250, 9:0.083} | 3.08 | ⚠️ N < 30 → categorical (empirical) |
| intra_burst_iat | 25 | empirical_quantiles | 1.97 | ⚠️ N < 30 → empirical_quantiles |
| inter_burst_gap | 11 | empirical_quantiles | 418.83 | ⚠️ N < 30 → empirical_quantiles |

All three arrival distributions use empirical representations due to small sample sizes (12 bursts, 25 intra-burst IATs, 11 inter-burst gaps).

## 5. Resource-Specific Analysis

The extraction plan flagged `/vgr/pick_up_and_transport` for potential resource-specific fitting (vgr_1 vs vgr_2). The resource-specific analysis reveals:

| Resource | N | Mean | Std | CV |
|---|---|---|---|---|
| vgr_1 | 65 | 34.23 | 14.23 | 0.42 |
| vgr_2 | 36 | 39.96 | 4.18 | 0.10 |

**Decision: Keep pooled fit.** Both resource-specific fits failed the parametric gate (no family passed bootstrap KS for either resource). The pooled triang (N=101) passed all gate criteria and provides a single, statistically validated distribution. The pooled fit captures the combined variability of both resources.

Other multi-resource activities (`/ov/burn`, `/mm/mill`, `/mm/deburr`, `/sm/sort`, `/sm/transport`, `/wt/pick_up_and_transport`) were also checked. All have small per-resource samples (N < 20 each) and are correctly modelled with pooled distributions.

## 6. Failure Probabilities

| Activity | Total Attempts | Failures | Failure Probability |
|---|---|---|---|
| /hbw/unload | 37 | 2 | 0.0541 |
| /vgr/pick_up_and_transport | 104 | 3 | 0.0288 |
| All other activities | — | 0 | 0.0000 |

Total: 5 failures out of 379 instances (1.32 %). Failures are precondition errors (HTTP 418) or authorization errors (HTTP 401).

## 7. Spec Verification

All 21 activity distributions and 3 arrival distributions in the spec have been verified:

- ✅ Every distribution has `source` set (`fit_activity_durations` or `extract_inter_arrival_times`)
- ✅ Every distribution has `n` set to the correct sample size
- ✅ Every parametric family is valid (uniform, triang, categorical)
- ✅ Every empirical mean matches the fitting tool output
- ✅ No observed case IDs or timestamps appear as model inputs
- ✅ All parametric fits passed the gate; all fallbacks are justified by N < 30

**No corrections to the spec were necessary.** The `activities` and `arrivals` sections are confirmed as final.

## 8. Risk Notes

1. **Low-confidence estimates (N < 15):** 14 of 21 activities have fewer than 15 observations. Their distributions should be treated as provisional and refined with more data.
2. **High variability activities:** `/hw/human_review` (CV=1.16), `/mm/deburr` (CV=0.70), `/sm/transport` (CV=0.52) have high coefficients of variation driven by outliers (185.06s, 66.56s, 58.33s respectively). These outliers are retained as genuine process variability.
3. **Near-constant activities:** `/dm/lower` (CV=0.001), `/ov/temper` (CV=0.01), `/wt/pick_up_and_transport` (CV=0.06) have very low variability. Their triangular/empirical fits are essentially deterministic.
4. **Arrival process uncertainty:** Only 12 bursts and 11 gaps were observed. The inter-burst gap distribution (mean 419s, range 33–989s) has high uncertainty.
5. **WF_104 variant:** No complete cases; late-stage activities for this variant are unavailable.
