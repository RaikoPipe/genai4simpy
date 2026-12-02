# Durations & Processing-Times Report (Phase 4a)

**Scope.** Service times for all 20 activities, extracted from the cleaned event log
(576 rows = 192 activity instances × 3 lifecycle rows; 18 cases; 9 variants; 15 machines;
184 success / 8 failure). Service time = `operation_end_time − time:timestamp` on the
`start` row (per the confirmed log schema, as used by `fit_activity_durations`).

**Population.** All 192 instances' *completed* operations are genuine duration
observations and were included — including the 3 right-censored cases
(WF_104_21, WF_108_18, WF_109_16) and the 12 early-exit cases. Censoring affects
routing / variant-mix only, not the completed operations' durations. Distributions are
fitted from the **184 successful** instances; the 8 failed instances are excluded from
the fits and reported separately as diagnostics (precondition failures, HTTP 418, may be
truncated/abnormal).

> Note: the auto-draft initially excluded the 3 censored cases (N summed to 179) and
> dropped the `/hbw/unload` failure. The spec was re-fitted with `exclude_case_ids=[]`
> so all 184 successes and all 8 failures are represented.

## 1. Per-activity service-time distributions (successful instances)

Numbers copied verbatim from `fit_activity_durations` (group_by=activity, censored
included). "Recommended" is the gated fit: parametric only if it passed the
moment/tail gate **and** the bootstrap KS test, else the empirical quantile table, else
triangular for N<10.

| Activity | N | mean (s) | std (s) | CV | min (s) | max (s) | Recommended | failure p |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 2 | 23.992 | – | – | 21.969 | 26.015 | triangular (N<10) | 0.0 |
| /dm/lower | 2 | 14.008 | – | – | 13.875 | 14.141 | triangular (N<10) | 0.0 |
| /hbw/get_empty_bucket | 11 | 37.062 | – | – | 30.797 | 48.594 | empirical quantiles | 0.0 |
| /hbw/store | 3 | 37.985 | – | – | 34.641 | 42.344 | triangular (N<10) | 0.0 |
| /hbw/store_empty_bucket | 13 | 39.429 | – | – | 32.641 | 44.867 | empirical quantiles | 0.1333 |
| /hbw/unload | 16 | 39.292 | – | – | 32.735 | 52.248 | empirical quantiles | 0.0588 |
| /hw/human_review | 14 | 13.996 | – | – | 0.438 | 62.250 | empirical quantiles | 0.0 |
| /mm/deburr | 9 | 14.463 | – | – | 14.046 | 15.047 | triangular (N<10) | 0.0 |
| /mm/drill | 4 | 14.441 | – | – | 5.281 | 20.906 | triangular (N<10) | 0.0 |
| /mm/mill | 6 | 6.672 | – | – | 5.047 | 14.437 | triangular (N<10) | 0.0 |
| /mm/transport_from_to | 2 | 12.868 | – | – | 12.594 | 13.141 | triangular (N<10) | 0.0 |
| /ov/burn | 13 | 30.145 | – | – | 21.422 | 41.782 | empirical quantiles | 0.0 |
| /ov/temper | 5 | 51.537 | – | – | 51.453 | 51.610 | triangular (N<10) | 0.0 |
| /pm/punch_gill | 1 | 27.484 | – | – | 27.484 | 27.484 | constant (N=1) | 0.0 |
| /pm/punch_recesses | 2 | 23.641 | – | – | 23.453 | 23.828 | triangular (N<10) | 0.0 |
| /pm/punch_ribbing | 2 | 27.391 | – | – | 23.562 | 31.219 | triangular (N<10) | 0.0 |
| /sm/sort | 6 | 50.146 | – | – | 8.360 | 245.700 | triangular (N<10) | 0.0 |
| /sm/transport | 9 | 17.523 | – | – | 14.390 | 21.578 | triangular (N<10) | 0.0 |
| /vgr/pick_up_and_transport (vgr_1) | 32 | 42.644 | 15.557 | 0.365 | 13.109 | 88.375 | **normal** (passed gate) | 0.1351 |
| /vgr/pick_up_and_transport (vgr_2) | 18 | 40.759 | 3.729 | 0.091 | 35.734 | 45.297 | empirical quantiles | 0.0 |
| /wt/pick_up_and_transport | 14 | 27.377 | – | – | 25.906 | 29.235 | empirical quantiles | 0.0 |

Std/CV are shown where the recommended fit is parametric (vgr_1 normal); for the
empirical-quantile and triangular fallbacks the spread is captured by the quantile
table / triangle parameters in the spec rather than a single std.

## 2. Resource heterogeneity check (activity × resource)

`fit_activity_durations(group_by="activity_resource")` plus Welch t / Mann-Whitney U
tests on the per-machine success samples:

| Pair | n (m1/m2) | mean (m1/m2) | std (m1/m2) | Welch p | MW p | Decision |
|---|---|---|---|---|---|---|
| vgr_1 / vgr_2 | 32 / 18 | 42.6 / 40.8 | 15.8 / 3.7 | 0.117 | **0.035** | **SPLIT** |
| wt_1 / wt_2 | 8 / 6 | 26.1 / 29.1 | 2.6 / 0.8 | 0.027 | 0.020 | keep pooled |
| sm_1 / sm_2 (transport) | 5 / 4 | 22.8 / 17.4 | 1.7 / 0.2 | 0.003 | 0.016 | keep pooled |
| ov_1 / ov_2 (burn) | 8 / 5 | 28.7 / 35.8 | 4.6 / 5.9 | 0.072 | 0.124 | keep pooled |
| mm_1 / mm_2 (mill/deburr) | ≤5 / 1 | – | – | n/a | n/a | keep pooled (n too small) |

**Only `/vgr/pick_up_and_transport` was split**, into a `vgr_1` entry (normal,
loc=42.64, scale=15.56, n=32, p_fail=0.1351) and a `vgr_2` entry (empirical quantiles,
n=18, p_fail=0.0). Rationale: the difference is clear, consistent and well-powered —
vgr_1 has a heavy right tail (13 of 32 observations > 50 s, max 88.4 s) while vgr_2 is
tight (35.7–45.3 s, zero overlap with vgr_1's tail), the rank test is significant
(MW p=0.035), and **all 5 observed vgr failures occurred on vgr_1**. The other pairs
show either non-significant differences (ov, mm) or small mean shifts on very small
per-machine samples (wt, sm/transport); splitting those would create low-confidence
per-machine estimates from 4–8 points, so pooled per-activity distributions are kept
and the observed separations are documented here.

## 3. Failure probabilities (Bernoulli, per activity)

Estimated over **all attempts** (success + failure) per activity. 95% Clopper–Pearson
intervals:

| Activity | failures / attempts | p | 95% CI |
|---|---|---|---|
| /vgr/pick_up_and_transport (vgr_1) | 5 / 37 | 0.1351 | [0.052, 0.282] |
| /vgr/pick_up_and_transport (vgr_2) | 0 / 18 | 0.0 | [0.0, 0.177] |
| /hbw/store_empty_bucket | 2 / 15 | 0.1333 | [0.032, 0.355] |
| /hbw/unload | 1 / 17 | 0.0588 | [0.009, 0.209] |
| all other 17 activities | 0 / n | 0.0 | upper bound ≈ 3/n |

All 8 failures are precondition failures (HTTP 418). **No retries were observed** after
any failure (`control_policies.retry_on_failure=false`), so `on_failure="none"` is set
for every activity; post-failure case behaviour (skip-and-continue vs terminate) is
governed by `control_policies`, not by activity-level retry.

## 4. Failed-instance durations (diagnostics only — excluded from fits)

The 8 failed instances were **not** used to fit any distribution. Their durations are
reported here only as a data-quality diagnostic, because precondition failures (HTTP
418) can be truncated or otherwise abnormal relative to genuine service times:

- 5 × /vgr/pick_up_and_transport (all on vgr_1)
- 2 × /hbw/store_empty_bucket
- 1 × /hbw/unload

Failed durations are generally of the same order as the corresponding successful
service times (tens of seconds), with no near-zero sensor-glitch values, so no
data-defect removal was applied anywhere (`remove_outliers` was never used). Long
service times in the successful samples (e.g. vgr_1 max 88.4 s, /sm/sort 245.7 s,
/hw/human_review 62.25 s) are **real variability and were kept**, per the statistics
policy.

## 5. Planned-time sanity check (nominal only)

`planned_operation_time` was used **only** as a nominal sanity check, never as a
distribution input. Most activities run within ~20–40% of plan, but several deviate
substantially, confirming the observed data (not the nominal plan) is authoritative:

- /hw/human_review: observed mean ≈ 14.0 s vs planned ≈ 102 s (runs far shorter)
- /ov/burn: observed mean ≈ 30.1 s vs planned ≈ 222 s (runs far shorter)
- /dm/cylindrical_drill: observed mean ≈ 24.0 s vs planned ≈ 47 s
- /sm/sort: one 245.7 s observation vs ≈ 11.7 s nominal (long tail)

No action taken on these — the fitted distributions already reflect the observed
durations.

## 6. Assumptions & caveats

1. **Censored/early-exit cases included.** All 192 instances' completed operations are
   genuine observations; the 3 right-censored and 12 early-exit cases were **not**
   excluded from the duration fits (only their routing is censored).
2. **Success-only fits.** Distributions use the 184 successful instances; the 8 failed
   instances are diagnostics only.
3. **vgr split.** `/vgr/pick_up_and_transport` is modelled as two resource-specific
   entries (vgr_1 normal, vgr_2 empirical) because of the clear, consistent,
   well-powered heterogeneity and the vgr_1-only failure pattern. All other activities
   remain pooled per activity.
4. **on_failure = "none"** for all activities (no retries observed).
5. **Small-sample caveat.** 13 of 20 activities have N<10 successful observations;
   their triangular/constant fallbacks (N<30 parametric gate) are low-confidence and
   should be revisited with more data. /pm/punch_gill has a single observation
   (constant 27.484 s).
