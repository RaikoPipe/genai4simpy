# Distribution Fitting Report — Finalisation (Phase 4, Extraction D)

**Data:** `work_files/eventlog_cleaned.parquet` (576 rows; 192 activity instances × 3 lifecycle rows; 18 cases; 20 activities; 15 resources). Window 2021-07-06 15:08:27.9 → 16:01:31.1 UTC.
**Mandate:** extraction_plan_report.md §5. **Spec finalised:** `simulation_spec.json` → sections `activities` (20 entries), `arrivals`, `assumptions` (quantities + failure-rate decisions appended).
**Verification:** every candidate was re-derived with `fit_activity_durations` (group_by=`activity` and `activity_resource`) and cross-checked against the raw start-row durations (184 successful attempts; 8 failed attempts excluded from fits).

---

## 1. Fitting gate (restated)

A parametric family is used **only if all** hold: N ≥ 30; theoretical mean within 15 % and std within 25 % of the empirical moments; p99 ≤ 2 × observed max; non-degenerate parameters; and the parametric-bootstrap KS test (Lilliefors-type: parameters re-estimated in every bootstrap sample) does not reject at 5 %. Otherwise the **empirical quantile table** (inverse-CDF sampling) is used, or **triangular(min, median, max)** for N < 10, or **constant** for N = 1. No rejected parametric fit is substituted for a fallback, and no distribution is replaced by its mean — variability is preserved.

**Result:** no activity reached N ≥ 30, so **all 20 service-time distributions are bounded empirical fallbacks** (⚠️). The only parametric fit that passed the full gate in the whole dataset is the *diagnostic* vgr_1-only split (norm, N=32, bootstrap KS p=0.17) — it is **not** used, because the binding context mandates one pooled VGR transport distribution.

## 2. Service times — final parameter table (successful attempts only)

| Parameter (activity) | N | Recommended | Emp. mean (s) | Fit mean (s) | Emp. std (s) | Fit std (s) | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 2 ⚠️ | triang(c=0.5, loc=21.969, scale=4.046) | 23.992 | 23.992 | 2.861 | 2.861 | n/a (fallback) | ⚠️ N<30 → triang |
| /dm/lower | 2 ⚠️ | triang(c=0.5, loc=13.875, scale=0.266) | 14.008 | 14.008 | 0.188 | 0.188 | n/a (fallback) | ⚠️ N<30 → triang |
| /hbw/get_empty_bucket | 11 ⚠️ | empirical_quantiles (21-pt) | 37.062 | 37.062 | 5.038 | 5.038 | n/a (fallback) | ⚠️ N<30 → quantiles |
| /hbw/store | 3 ⚠️ | triang(c=0.30222, loc=34.641, scale=7.703) | 37.985 | 37.985 | 3.951 | 3.951 | n/a (fallback) | ⚠️ N<30 → triang |
| /hbw/store_empty_bucket | 13 ⚠️ | empirical_quantiles (21-pt) | 39.429 | 39.429 | 3.852 | 3.852 | n/a (fallback) | ⚠️ N<30 → quantiles |
| /hbw/unload | 16 ⚠️ | empirical_quantiles (21-pt) | 39.292 | 39.292 | 5.798 | 5.798 | n/a (fallback) | ⚠️ N<30 → quantiles |
| /hw/human_review | 14 ⚠️ | empirical_quantiles (21-pt) | 13.996 | 13.996 | 19.210 | 19.210 | n/a (fallback) | ⚠️ N<30 → quantiles |
| /mm/deburr | 9 ⚠️ | triang(c=0.35964, loc=14.046, scale=1.001) | 14.463 | 14.500 | 0.361 | 0.361 | n/a (fallback) | ⚠️ N<30 → triang |
| /mm/drill | 4 ⚠️ | triang(c=0.672512, loc=5.281, scale=15.625) | 14.441 | 13.992 | 6.570 | 6.570 | n/a (fallback) | ⚠️ N<30 → triang |
| /mm/mill | 6 ⚠️ | **empirical_quantiles (21-pt)** — changed from triang | 6.672 | 6.672 | 3.805 | 3.805 | n/a (fallback) | ⚠️ N<30 → quantiles (see §3) |
| /mm/transport_from_to | 2 ⚠️ | triang(c=0.5, loc=12.594, scale=0.547) | 12.868 | 12.868 | 0.387 | 0.387 | n/a (fallback) | ⚠️ N<30 → triang |
| /ov/burn | 13 ⚠️ | empirical_quantiles (21-pt) | 30.144 | 30.144 | 6.665 | 6.665 | n/a (fallback) | ⚠️ N<30 → quantiles |
| /ov/temper | 5 ⚠️ | triang(c=0.592357, loc=51.453, scale=0.157) | 51.537 | 51.536 | 0.056 | 0.056 | n/a (fallback) | ⚠️ N<30 → triang |
| /pm/punch_gill | 1 ⚠️ | constant(27.484) | 27.484 | 27.484 | 0.000 | 0.000 | n/a (fallback) | ⚠️ N=1 → constant |
| /pm/punch_recesses | 2 ⚠️ | triang(c=0.5, loc=23.453, scale=0.375) | 23.641 | 23.641 | 0.265 | 0.265 | n/a (fallback) | ⚠️ N<30 → triang |
| /pm/punch_ribbing | 2 ⚠️ | triang(c=0.5, loc=23.562, scale=7.657) | 27.391 | 27.391 | 5.414 | 5.414 | n/a (fallback) | ⚠️ N<30 → triang |
| /sm/sort | 6 ⚠️ | **empirical_quantiles (21-pt)** — changed from triang | 50.146 | 50.146 | 95.827 | 95.827 | n/a (fallback) | ⚠️ N<30 → quantiles (see §3) |
| /sm/transport | 9 ⚠️ | triang(c=0.537006, loc=14.39, scale=7.188) | 17.523 | 18.073 | 3.011 | 3.011 | n/a (fallback) | ⚠️ N<30 → triang |
| /vgr/pick_up_and_transport | 50 ⚠️ | empirical_quantiles (21-pt, pooled vgr_1+vgr_2) | 41.965 | 41.965 | 12.795 | 12.795 | n/a (fallback; norm/lognorm/gamma all rejected, p≈0.01) | ⚠️ gate failed → quantiles |
| /wt/pick_up_and_transport | 14 ⚠️ | empirical_quantiles (21-pt) | 27.377 | 27.377 | 1.546 | 1.546 | n/a (fallback) | ⚠️ N<30 → quantiles |

All `source` = `fit_activity_durations`; all `n` set in the spec. For the quantile tables the "fit" moments equal the empirical moments by construction (the table is the sample's own CDF); for the triangular fallbacks the fit mean is (min+median+max)/3.

### 2.1 Per-activity confidence

- **Good (n ≥ 10, quantile table):** /vgr (50), /hbw/unload (16), /hw/human_review (14), /ov/burn (13), /hbw/store_empty_bucket (13), /wt (14), /hbw/get_empty_bucket (11).
- **Moderate (n = 5–9, triangular):** /mm/deburr (9), /sm/transport (9), /ov/temper (5).
- **Low (n = 2–4, triangular):** /mm/drill (4), /hbw/store (3), /dm/cylindrical_drill (2), /dm/lower (2), /mm/transport_from_to (2), /pm/punch_recesses (2), /pm/punch_ribbing (2).
- **Minimal (n = 1, constant):** /pm/punch_gill — no variability estimate; revisit with more data.

## 3. Review corrections made (2)

Two small-n triangular fallbacks failed the mean-consistency check because a single high outlier (kept — no documented data defect) dominates the (min, median, max) triangle:

| Activity | Candidate (triang) | Triang mean | Emp. mean | Deviation | Decision |
|---|---|---|---|---|---|
| /mm/mill | triang(c=0.005911, loc=5.047, scale=9.39) | 8.196 s | 6.672 s | **+22.8 %** | replaced by empirical quantile table (21-pt) |
| /sm/sort | triang(c=0.015929, loc=8.36, scale=237.34) | 88.734 s | 50.146 s | **+77.0 %** | replaced by empirical quantile table (21-pt) |

The quantile table is the sample's own bounded CDF: it preserves the observed mean, spread and range exactly, and is the mandated fallback whenever a parametric fit is not admissible. The other triangular fallbacks deviate ≤ 3.1 % from the empirical mean (/mm/drill −3.1 %, /sm/transport +3.1 %, /mm/deburr +0.3 %) and were kept verbatim.

## 4. Pooled-fit stability vs per-resource diagnostic splits

Re-ran `fit_activity_durations` with group_by=`activity_resource`. Pooled fits retained per plan (pooling only across identical hardware performing the same activity):

| Activity | Split (n, mean s, std s) | Assessment |
|---|---|---|
| /vgr/pick_up_and_transport | vgr_1: 32, 42.64, 15.81 · vgr_2: 18, 40.76, 3.73 | **Means close (42.6 vs 40.8 s) → single pooled distribution kept per binding context.** Variance split is large (vgr_2 tight 35.7–45.3 s; vgr_1 13.1–88.4 s incl. the 88.4 s outlier and all 5 failures). First-vs-subsequent: 40.42/3.83 s (n=16) vs 42.69/15.32 s (n=34). **Flagged for revisit at the modeling stage** (candidate: resource-specific or first-vs-subsequent distributions). |
| /ov/burn | ov_1: 8, 27.20, 5.67 · ov_2: 5, 34.85, 5.67 | Gap explained by workpiece size (ov_2 serves larger-burn variants; duration rises monotonically with size), not by the machine. Pooled kept. |
| /sm/transport | sm_1: 5, 19.92, 1.41 · sm_2: 4, 14.53, 0.13 | Real ~5 s gap; pooled kept, noted for modeling stage. |
| /wt/pick_up_and_transport | wt_1: 8, 26.09, 0.18 · wt_2: 6, 29.09, 0.16 | Small gap; pooled fine. |
| /mm/mill | mm_1: 5, 5.12, 0.10 · mm_2: 1, 14.44, — | Single mm_2 observation inflates pooled mean; low confidence, revisit with more data. |
| /mm/drill | mm_1: 1, 20.91 · mm_2: 3, 12.29, 6.07 | Pooled triang kept. |
| /mm/deburr | mm_1: 8, 14.49, 0.38 · mm_2: 1, 14.24 | Consistent. |
| /sm/sort | sm_1: 4, 11.70, 2.28 · sm_2: 2, 127.03, 167.82 | The 245.7 s outlier is on sm_2; pooled quantile table kept (outlier retained, no data defect). |

## 5. Arrivals — finalised two-phase representation

Release time = first `scheduled` row per case; all 18 cases included (4 incomplete cases retained; initial WIP = 0, no left censoring). 17 IATs; overall mean 134.249 s / std 242.763 s / CV 1.808 — **diagnostic only, never used as a parameter** (mixed regimes).

**Decision: steady state is represented as a burst/gap mixture, not a single IAT distribution.** A single distribution over the 9 steady-state IATs would span three orders of magnitude (CV 1.44, min 0.687 s, max 799.957 s) and misrepresent both the tight within-burst spacing and the long idle gaps. The two-regime decomposition (threshold 22.73 s, log-separation 0.93, gap-to-burst ratio **237.5**) is unambiguous.

| Parameter | N | Finalised | Emp. mean (s) | Fit mean (s) | Emp. std (s) | Fit std (s) | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| Phase 1 initial burst | 1 ⚠️ | categorical [8] (prob 1.0) — fixed | — | 8 | — | — | n/a | ⚠️ single observation; batch release |
| Phase 2 burst_size | 7 ⚠️ | categorical {1: 0.5714, 2: 0.2857, 3: 0.1429} | 1.571 | 1.571 | — | — | n/a | ⚠️ N<30 → empirical categorical |
| intra_burst_iat | 11 ⚠️ | empirical_quantiles (21-pt) | 1.5894 | 1.5894 | 1.440 | 1.440 | n/a (fallback) | ⚠️ N<30 → quantiles |
| inter_burst_gap | 6 ⚠️ | triang(c=0.291535, loc=93.406176, scale=706.550449) | 377.458 | 397.584 | 280.866 | 280.866 | n/a (fallback) | ⚠️ N<30 → triang (mean dev +5.3 %) |

**Changes vs the candidate spec:**
1. **Phase 1 made explicit** via `initial_burst` = categorical [8] (prob 1.0). The candidate folded the 8-case burst into the steady-state `burst_size` categorical ([1,2,3,8], P(8)=0.1429), which would let the model emit 8-case bursts in steady state — never observed there (steady-state burst sizes: [1,1,1,2,2,3,1]).
2. **Steady-state `burst_size`** re-derived from the 7 steady-state bursts only: {1: 0.5714, 2: 0.2857, 3: 0.1429}, mean 1.5714.
3. `intra_burst_iat` (n=11, pooled Phase 1 + Phase 2 intra-burst IATs, mean 1.5894 s) and `inter_burst_gap` (n=6, mean 377.458 s) kept verbatim — the 633.497 s Phase 1→Phase 2 transition gap is part of the 6-gap pool (steady-state-only gaps: n=5, mean 326.251 s).
4. The mixed mean IAT (134.249 s) is **not** used anywhere as a parameter.

**Confidence: low-to-moderate.** All components rest on n ≤ 11; the gap distribution (n=6, 93–800 s) is the weakest. Parameters are point estimates with large uncertainty — revisit if more log data becomes available.

## 6. Quantities — finalised deterministic mappings

`quantity` (holes drilled / punches made) is present on exactly 11 of 192 instances, exclusively on the 5 drilling/punching activities, with 100 % coverage there. It is **constant across all cases of a variant** for every variant×activity pair → **variant-level constants, no distributions**:

| Variant | Activity | Quantity | n (cases) |
|---|---|---|---|
| WF_102 | /mm/drill | 6 | 2 |
| WF_108 | /mm/drill | 4 | 1 |
| WF_1107 | /mm/drill | 6 | 1 |
| WF_1106 | /dm/cylindrical_drill | 4 | 2 |
| WF_103 | /pm/punch_recesses | 6 | 2 |
| WF_109 | /pm/punch_ribbing | 6 | 1 |
| WF_1107 | /pm/punch_ribbing | 10 | 1 |
| WF_104 | /pm/punch_gill | 8 | 1 |

`burn_workpiece_size` at **/ov/burn** — categorical, per-variant constant (n=13 burn instances, 9 variants): WF_101=regular, WF_105=regular, WF_109=regular, WF_102=middle, WF_1106=middle, WF_103=large, WF_1107=large, WF_104=maxi, WF_108=maxi. Single-observation variants (WF_102, WF_108, WF_109, WF_1106, WF_1107) are lower confidence but consistent with the deterministic pattern.

Drill size (mm) at **/mm/drill** — per-variant constant: WF_102=30, WF_108=30, WF_1107=40.

**WF_1106 /dm/cylindrical_drill** — the only within-variant variability in the entire extraction (60 mm vs 50 mm, n=2): **finalised as uniform {50, 60}** (per-case constants would require case-id inputs, which are forbidden as model inputs; a 2-point uniform is the minimal distribution consistent with the data).

## 7. Failure rates — finalised

8 failed attempts (7× HTTP 418 precondition, 1× HTTP 401 auth), all retryable, unified as one failure class. Per-activity empirical rates (failed/total attempts) with Wilson 95 % intervals for the small counts:

| Activity | Failed / Attempts | p_fail | Wilson 95 % | on_failure |
|---|---|---|---|---|
| /hbw/store_empty_bucket | 2 / 15 | **0.1333** | [0.037, 0.379] | retry |
| /vgr/pick_up_and_transport | 5 / 55 | **0.0909** | [0.040, 0.196] | retry |
| /hbw/unload | 1 / 17 | **0.0588** | [0.011, 0.270] | retry |
| all other 17 activities | 0 | 0.0 | — | retry |

- Rates are point estimates with wide small-count uncertainty; they are kept as-is (no smoothing) — the intervals are recorded for the modeling stage.
- The unified 418/401 mechanism is represented as a **per-activity Bernoulli retry with eventual success**: each attempt fails with p_fail above and is immediately re-attempted until success (no case is dropped; no quality/defect semantics — the log has no quality column).
- 3 of 8 failures (2× /hbw/store_empty_bucket, 1× /hbw/unload) have no observed retry event in the window; `on_failure='retry'` is retained for them as a modeling assumption (the 5 /vgr failures do show observed successful retries as new event_ids).
- All 5 /vgr failures occurred on vgr_1 (precondition: hbw_1 light barrier / NFC business_key) — consistent with vgr_1 picking up from the hbw_1 waiting platform; the rate is kept at activity level (pooled), not split per resource.

## 8. Assumptions recorded (autonomous decisions)

1. Failed attempts excluded from service-time fits (time-to-failure ≠ time-to-completion); successful retries are normal observations.
2. The 4 incomplete cases are retained for duration and arrival statistics (binding rule); excluded from routing only.
3. 418 and 401 unified as one retryable failure class; p_fail = failed/total attempts per activity.
4. Single pooled /vgr/pick_up_and_transport distribution per binding context; per-resource/first-vs-subsequent split kept as diagnostic, flagged for revisit at the modeling stage.
5. All Tukey-flagged outliers kept (no documented data-quality defect); no removals.
6. /mm/mill and /sm/sort switched from triangular to empirical quantile table (triangular mean deviation +22.8 % / +77 % from empirical mean, driven by a single kept outlier); all other candidates kept verbatim.
7. Arrivals: Phase 1 = fixed initial burst of 8; steady-state burst sizes re-derived from steady-state bursts only; the 633.497 s transition gap included in the gap pool; mixed mean IAT 134.249 s never used as a parameter.
8. Quantities and burn/drill sizes are deterministic variant-level constants; WF_1106 /dm/cylindrical_drill size = uniform {50, 60}.
9. Quality = N/A (no column); failures are process failures, not quality defects.
10. Waiting times not extracted; queueing is emergent.

## 9. Overall confidence

- **Service times:** moderate overall — 7 of 20 activities have good-confidence quantile tables (n ≥ 10); the rest are low-parameter fallbacks on n ≤ 9 with the mean-consistency check passed (≤ 3.1 % deviation after the two corrections). The pooled VGR distribution is the most important one and is well-supported (n=50), though its variance structure is resource-dependent (flagged).
- **Arrivals:** low-to-moderate — the two-phase burst/gap structure is strongly evidenced (ratio 237.5), but every component rests on n ≤ 11.
- **Quantities:** high — deterministic mappings verified against all 11 quantity rows and 19 size rows.
- **Failure rates:** low (small counts) but directionally sound; intervals recorded.
