# Distribution Fitting Report — fischertechnik_lab_C (run: lumpy-realistic-spider)

**Scope.** Review & finalisation of all distributions in spec `activities` (21 service-time
distributions + 2 failure probabilities + the `/vgr/pick_up_and_transport` per-resource split)
and `arrivals` (3 components of the `two_regime_bursts` model), plus validation of the
small-count proportion estimates (failure rates, WF_104 rework branch, WF_1106 drill branch).

**Basis.** 374 successful activity instances across 37 cases / 21 activities; 5 failed
instances excluded from duration fitting and used only for failure probabilities; no
window-edge censoring. All numbers copied verbatim from `fit_activity_durations`
(group_by=`activity` and `activity_resource`, `include_failures=False`) and
`extract_inter_arrival_times`.

## 1. Fitting gate (enforced by the tools)

A parametric family is used **only if all** hold:
- N ≥ 30;
- theoretical mean within 15 % of the empirical mean;
- theoretical std within 25 % of the empirical std;
- p99 ≤ 2 × observed max (tail gate);
- parametric-bootstrap KS test (Lilliefors-type: parameters re-estimated in every bootstrap
  sample, B=99) does not reject at 5 %.

Otherwise the **empirical quantile table** (inverse-CDF sampling) is used, or the bounded
**triangular(min, median, max)** for N < 10. No fallback was replaced by a rejected
parametric fit, and no distribution was replaced by its mean — variability is preserved.

## 2. Activity service times (spec `activities`)

| Activity | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 2 ⚠️ | triang(c=0.5, loc=39.975, scale=8.157) | 44.0535 | 44.0535 | 5.7679 | — | n/a | ⚠️ N<10 fallback |
| /dm/drill | 4 ⚠️ | triang(c=0.364541, loc=16.615, scale=26.126) | 27.9085 | 28.4983 | 10.9352 | — | n/a | ⚠️ N<10 fallback |
| /dm/lower | 4 ⚠️ | triang(c=0.350746, loc=14.74, scale=0.469) | 14.9395 | 14.9512 | 0.2369 | — | n/a | ⚠️ N<10 fallback |
| /hbw/get_empty_bucket | 14 ⚠️ | empirical_quantiles | 39.7212 | 39.7212 | 4.5675 | 4.5675 | n/a | ⚠️ N<30 fallback |
| /hbw/store | 13 ⚠️ | empirical_quantiles | 38.6098 | 38.6098 | 3.5667 | 3.5667 | n/a | ⚠️ N<30 fallback |
| /hbw/store_empty_bucket | 34 | uniform(loc=31.75091, scale=13.41109) | 38.2312 | 38.4565 | 3.6798 | 3.8714 | 0.72 | ✅ pass |
| /hbw/unload | 35 | triang(c=0.207748, loc=30.758417, scale=22.924758) | 39.3414 | 39.9875 | 5.2059 | 4.9388 | 0.20 | ✅ pass |
| /hw/human_review | 17 ⚠️ | empirical_quantiles | 42.5331 | 42.5331 | 52.9832 | 52.9832 | n/a | ⚠️ N<30 fallback |
| /mm/deburr | 19 ⚠️ | empirical_quantiles | 18.1099 | 18.1099 | 11.9525 | 11.9525 | n/a | ⚠️ N<30 fallback |
| /mm/drill | 8 ⚠️ | triang(c=0.354649, loc=6.163, scale=27.578) | 14.9125 | 18.6158 | 9.1715 | — | n/a | ⚠️ N<10 fallback |
| /mm/mill | 11 ⚠️ | empirical_quantiles | 9.8598 | 9.8598 | 4.7806 | 4.7806 | n/a | ⚠️ N<30 fallback |
| /mm/transport_from_to | 3 ⚠️ | triang(c=0.018989, loc=13.069, scale=3.265) | 14.178 | 14.178 | 1.8674 | — | n/a | ⚠️ N<10 fallback |
| /ov/burn | 32 | uniform(loc=22.318, scale=20.813) | 31.5192 | 32.7245 | 6.2123 | 6.0082 | 0.48 | ✅ pass |
| /ov/temper | 8 ⚠️ | triang(c=0.014878, loc=52.303, scale=7.36) | 53.6939 | 54.7928 | 2.6623 | — | n/a | ⚠️ N<10 fallback |
| /pm/punch_gill | 4 ⚠️ | triang(c=0.796028, loc=25.1, scale=3.422) | 27.3175 | 27.1487 | 1.5742 | — | n/a | ⚠️ N<10 fallback |
| /pm/punch_recesses | 2 ⚠️ | triang(c=0.5, loc=24.616, scale=0.172) | 24.702 | 24.702 | 0.1216 | — | n/a | ⚠️ N<10 fallback |
| /pm/punch_ribbing | 2 ⚠️ | triang(c=0.5, loc=24.21, scale=0.437) | 24.4285 | 24.4285 | 0.309 | — | n/a | ⚠️ N<10 fallback |
| /sm/sort | 13 ⚠️ | empirical_quantiles | 13.2453 | 13.2453 | 3.4167 | 3.4167 | n/a | ⚠️ N<30 fallback |
| /sm/transport | 19 ⚠️ | empirical_quantiles | 20.3293 | 20.3293 | 9.9607 | 9.9607 | n/a | ⚠️ N<30 fallback |
| /vgr/pick_up_and_transport | 101 | lognorm(s=0.009713, loc=-1330.456869, scale=1369.050953) | 38.6587 | 38.6587 | 13.3651 | 13.2983 | 0.10 | ✅ pass (pooled fallback) |
| /wt/pick_up_and_transport | 29 ⚠️ | empirical_quantiles | 31.6574 | 31.6574 | 2.3659 | 2.3659 | n/a | ⚠️ N<30 fallback |

**Parametric fits that passed the gate (N ≥ 30):** /hbw/store_empty_bucket (uniform),
/hbw/unload (triang), /ov/burn (uniform), /vgr/pick_up_and_transport (lognorm, pooled).
All four have `source` and `n` set, valid families, and fit means within the 15 % moment
tolerance of the empirical means. All other activities fall back to the empirical quantile
table (10 ≤ N < 30) or the bounded triangular (N < 10).

**Review outcome:** every `duration` in spec `activities` matches the gate's `best_fit`
verbatim (family, params, n, source). No corrections were required.

### 2.1 /vgr/pick_up_and_transport per-resource split (`duration.resource_durations`)

The extraction plan flags `/vgr/pick_up_and_transport` as the only activity with
resource-specific behaviour (vgr_2 = first pick-up, vgr_1 = subsequent pick-ups; the two
roles differ clearly in spread, CV 0.11 vs 0.43). `fit_activity_durations`
(group_by=`activity_resource`) confirms both per-resource fits pass the gate:

| Resource | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| vgr_1 | 65 | lognorm(s=0.141795, loc=-76.212534, scale=112.374844) | 37.2945 | 37.2977 | 16.2013 | 16.1764 | 0.07 | ✅ pass |
| vgr_2 | 36 | triang(c=0.768757, loc=29.080455, scale=20.167035) | 41.1218 | 40.9706 | 4.5497 | 4.3103 | 0.19 | ✅ pass |

The per-resource split is **kept** in `duration.resource_durations` (the simulator reads
this key); the pooled lognorm (n=101, mean 38.66 s) is retained as the top-level fallback.
Both per-resource entries match the gate verbatim.

### 2.2 Resource-specific check for the other activities

Per the extraction plan, all activities other than `/vgr/pick_up_and_transport` are pooled
per activity (hbw_1/hbw_2, pm_1, hw_1, dm_2 are 1:1 with their activities; the ov/mm/wt/sm
line pairs show no resource-specific behaviour). The `activity_resource` fit was run to
confirm. Notable per-resource differences exist but rest on small per-resource samples and
are **kept pooled** per the binding plan decision:

- /mm/mill: mm_1 (n=7, mean 6.43 s) vs mm_2 (n=4, mean 15.86 s) — both N<10; pooled
  empirical table (n=11) retained.
- /sm/transport: sm_1 (n=9, mean 25.04 s, CV 0.53) vs sm_2 (n=10, mean 16.09 s, CV 0.03) —
  pooled empirical table (n=19) retained.
- /wt/pick_up_and_transport: wt_1 (n=14, mean 29.58 s) vs wt_2 (n=15, mean 33.60 s) —
  pooled empirical table (n=29) retained.
- /ov/burn: ov_1 (n=14, mean 28.45 s) vs ov_2 (n=18, mean 33.90 s) — pooled uniform (n=32)
  retained (passes gate).
- /mm/deburr: mm_1 (n=14, mean 19.06 s) vs mm_2 (n=5, mean 15.45 s) — pooled empirical
  table (n=19) retained.

These are flagged as low-confidence pooled estimates; the per-resource means differ because
the two production lines (track 1 vs track 2) serve different variants/workpieces, not
because of a resource effect. No spec change.

## 3. Failure probabilities (scrap — case ends)

| Activity | failures / attempts | p | 95% CI (Clopper–Pearson) | on_failure |
|---|---|---|---|---|
| /hbw/unload | 2 / 37 | 0.0541 | [0.0066, 0.1819] | scrap |
| /vgr/pick_up_and_transport | 3 / 104 | 0.0288 | [0.0060, 0.0820] | scrap |

- /hbw/unload: 2 failed instances on hbw_2 (HTTP 401, "workpiece not found").
- /vgr: 3 failed instances, all on vgr_1 (HTTP 418). Modelled **per activity** (not
  resource-specific) per the binding context decision; the resource-specific rate would be
  3/68 = 0.0441 (95% CI [0.0092, 0.1236]) on vgr_1 and 0 on vgr_2.
- All other activities: 0 failures, `failure_probability = 0.0`, `on_failure = "retry"`.
- Small-count estimates: CIs are wide; treat as order-of-magnitude scrap rates.

Both values match spec `activities` verbatim.

## 4. Arrival process (spec `arrivals`, model `two_regime_bursts`)

Single global order stream into hbw: 37 case start times (first `/hbw/unload` per case).
The two-regime test finds a clear separation (threshold 23.26 s, gap-to-burst ratio 212.2)
→ burst/gap process, not a single renewal with the mixed mean IAT (129.3 s).

| Component | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| burst_size | 12 ⚠️ | categorical {1,2,3,5,9} → {0.3333, 0.25, 0.0833, 0.25, 0.0833} | 3.083 | 3.083 | 2.47 | 2.47 | n/a | ⚠️ small-sample categorical (kept verbatim) |
| intra_burst_iat | 25 ⚠️ | empirical_quantiles | 1.9737 | 1.9737 | 3.11 | 3.11 | n/a | ⚠️ N<30 fallback (kept) |
| inter_burst_gap | 11 ⚠️ | empirical_quantiles | 418.8268 | 418.8268 | 334.42 | 334.42 | n/a | ⚠️ N<30 fallback (kept) |

- **Inter-burst gap (n=11):** empirical quantiles kept verbatim (binding decision — no
  parametric smoothing). 95% CI on the mean ≈ 194–644 s (t-based). The long gaps are part
  of the arrival process and were not trimmed.
- **Intra-burst spacing (n=25):** empirical quantiles kept. 95% CI on the mean ≈ 0.7–3.3 s.
  One outlier (16.25 s) dominates the upper tail; retained (no documented data defect).
- **Burst size (n=12):** categorical kept verbatim (binding decision — no capping of the
  size-9 burst). 95% CI on the mean ≈ 1.5–4.6. Probabilities are single-count estimates
  (size 9 and size 3 each occur once); the tail is uncertain.
- All three components have `source` and `n` set and match the tool output verbatim.

**Review outcome:** spec `arrivals` matches the tool output verbatim. No corrections
required.

## 5. Small-count proportion estimates (validated with 95% Clopper–Pearson CIs)

| Quantity | k / n | p | 95% CI | Note |
|---|---|---|---|---|
| /hbw/unload failure (scrap) | 2 / 37 | 0.0541 | [0.0066, 0.1819] | in spec `activities` |
| /vgr/pick_up_and_transport failure (scrap) | 3 / 104 | 0.0288 | [0.0060, 0.0820] | in spec `activities` (per activity) |
| WF_104 rework-loop entry | 1 / 3 | 0.333 | [0.0084, 0.9057] | ⚠️ low-confidence (3 partial cases, 0 complete) |
| WF_1106 drill branch p(/dm/drill) | 4 / 6 | 0.667 | [0.2228, 0.9567] | ⚠️ low-confidence (4 drill vs 2 cylindrical_drill) |

- **WF_104 rework-loop entry:** of the 3 partial WF_104 cases, only WF_104_18 (23 steps)
  entered the rework loop (second /ov/burn + /wt + /mm/mill + /sm/sort cycle after
  /hw/human_review); WF_104_17 (16 steps) and WF_104_19 (6 steps) did not. Observed entry
  rate = 1/3 = 0.333, kept as the branch probability per the binding decision and flagged
  low-confidence (0 complete cases).
- **WF_1106 drill branch:** of the 6 WF_1106 cases, 4 show /dm/drill and 2 show
  /dm/cylindrical_drill at the same branch position → p(/dm/drill) = 4/6 = 0.667, flagged
  low-confidence.

## 6. Exclusions & data quality

- **5 failed instances** (2× /hbw/unload, 3× /vgr/pick_up_and_transport): excluded from
  duration fitting; used only for failure probabilities.
- **0.03 s /hbw/unload outlier** (event 2322, WF_101_28): verified to be one of the 2
  failed /hbw/unload attempts (HTTP error, duration 0.031 s); already excluded from the
  success-duration fit (n=35, min=31.6242 s). No additional removal needed.
- **/ov/burn:** fitted to observed durations (mean 31.52 s), not `planned_operation_time`
  (222 s) — the twin models actual behaviour.
- **Flagged long values kept (real variability, not removed):** /hw/human_review max
  186.444 s (CV 1.25, human-paced), /mm/deburr max 67.428 s, /sm/transport max 60.303 s,
  /vgr/pick_up_and_transport max 82.647 s.
- **Waiting times** (e.g. /hbw/unload mean 465 s) are queueing effects of the
  priority/FIFO disciplines in `control_policies` — no separate extraction.

## 7. Finalisation summary

- All 21 activity service-time distributions, the /vgr per-resource split, both failure
  probabilities, and all 3 arrival components in spec `activities` and `arrivals` were
  verified against the fitting gate and the tool output. **Every entry matches verbatim;
  no spec corrections were required.**
- 4 parametric fits passed the gate (N ≥ 30, moment/tail/bootstrap-KS): /hbw/store_empty_bucket
  (uniform), /hbw/unload (triang), /ov/burn (uniform), /vgr/pick_up_and_transport (lognorm,
  pooled) — plus the 2 per-resource vgr fits (lognorm vgr_1, triang vgr_2).
- 17 activities use the empirical quantile table (10 ≤ N < 30) or the bounded triangular
  (N < 10) fallback, all flagged ⚠️ above.
- Small-count proportions (failure rates, WF_104 rework, WF_1106 drill) validated with
  Clopper–Pearson CIs and flagged low-confidence where the sample is small.
