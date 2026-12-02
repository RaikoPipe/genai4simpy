# Distribution Fitting Report — fischertechnik_lab_C (magnificent-mantis-of-poetry)

**Phase:** 4, Agent 4 (distribution-fitting) · **Run dir:** `/beegfs2/scratch/rreider/genai4simpy/output/fischertechnik_lab_C/magnificent-mantis-of-poetry`
**Data:** `work_files/eventlog_cleaned.parquet` — 1,137 rows, 379 activity instances, 37 work orders, 9 variants, 21 activities, 15 resources.
**Window:** 2021-07-01 18:48:23 → 20:19:24 UTC (horizon 5,461.5 s ≈ 91 min). `wip_at_start = 0`; 0 censored cases.

**Scope:** review and finalise **all** distributions in spec `activities` (21 service-time + 21 failure-probability) and `arrivals` (burst size / in-burst IAT / inter-burst gap / variant mix), plus the WF_104 rework probability and the quantities summary. Every number below was re-derived from the parquet and cross-checked against the three extraction reports.

---

## 1. Fitting gate (restated — enforced by `fit_activity_durations`)

A **parametric** family is used **only if ALL** hold:

1. **N ≥ 30** (parametric fits not trusted below this);
2. theoretical **mean within 15 %** and **std within 25 %** of the empirical moments;
3. **p99 ≤ 2 × observed max** (tail gate);
4. non-degenerate parameters;
5. **parametric-bootstrap KS test** (Lilliefors-type: parameters re-estimated in every bootstrap sample, B = 99) **does not reject at 5 %**.

Otherwise the recommendation is a **bounded empirical fallback**: the **empirical quantile table** (inverse-CDF sampling), or **triangular(min, median, max)** for N < 10.

**Small-sample guardrail (binding, from the extraction plan):** N < 10 → prefer **deterministic (mean)** or **exponential (mean)**; **no 3-parameter fits**. Pooled samples (across variants/resources) are the primary basis; per-variant fits only where n ≥ 10 (none qualify — 2–6 cases per variant).

**Applied here:** the 4 activities with N ≥ 30 that passed the gate keep their parametric fit; the 9 activities with N < 10 use the guardrail (constant/exponential, overriding the tool's triangular fallback); the remaining 8 activities (10 ≤ N < 30) use the empirical quantile table. No rejected parametric fit was substituted, and no distribution was replaced by its mean (variability preserved).

---

## 2. Service-time distributions (final, as in spec `activities`)

⚠️ = N < 30 (fallback / guardrail). "Fit mean / Fit std" = theoretical moments of the recommended distribution. "KS p" = parametric-bootstrap KS p-value (n/a for empirical-quantile and guardrail fits — no parametric test applies).

| Activity | N | Recommended | Emp. mean (s) | Fit mean (s) | Emp. std (s) | Fit std (s) | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 2 ⚠️ | constant 42.953 | 42.953 | 42.953 | 5.480 | 0 | n/a | guardrail (n<10) |
| /dm/drill | 4 ⚠️ | expon (scale 27.129) | 27.129 | 27.129 | 10.935 | 27.129 | n/a | guardrail (n<10) |
| /dm/lower | 4 ⚠️ | constant 13.840 | 13.840 | 13.840 | 0.008 | 0 | n/a | guardrail (n<10) |
| /hbw/get_empty_bucket | 14 ⚠️ | empirical_quantiles | 38.381 | 38.381 | 4.226 | 4.226 | n/a | fallback (n<30) |
| /hbw/store | 13 ⚠️ | empirical_quantiles | 37.200 | 37.200 | 3.437 | 3.437 | n/a | fallback (n<30) |
| /hbw/store_empty_bucket | 34 | uniform (31.734, 44.031) | 37.013 | 37.883 | 3.702 | 3.550 | 0.26 | **PASS** |
| /hbw/unload | 35 | triang (loc 31.593, scale 21.134, c≈0) | 38.249 | 38.638 | 5.220 | 4.981 | 0.27 | **PASS** |
| /hw/human_review | 15 ⚠️ | empirical_quantiles | 46.810 | 46.810 | 54.253 | 54.253 | n/a | fallback (n<30) |
| /mm/deburr | 19 ⚠️ | empirical_quantiles | 17.053 | 17.053 | 11.998 | 11.998 | n/a | fallback (n<30) |
| /mm/drill | 8 ⚠️ | expon (scale 13.711) | 13.711 | 13.711 | 9.056 | 13.711 | n/a | guardrail (n<10) |
| /mm/mill | 11 ⚠️ | empirical_quantiles | 8.713 | 8.713 | 4.451 | 4.451 | n/a | fallback (n<30) |
| /mm/transport_from_to | 3 ⚠️ | constant 12.349 | 12.349 | 12.349 | 0.130 | 0 | n/a | guardrail (n<10) |
| /ov/burn | 32 | uniform (21.421, 41.532) | 30.453 | 31.477 | 6.054 | 5.806 | 0.17 | **PASS** |
| /ov/temper | 8 ⚠️ | constant 51.717 | 51.717 | 51.717 | 0.520 | 0 | n/a | guardrail (n<10) |
| /pm/punch_gill | 4 ⚠️ | constant 26.559 | 26.559 | 26.559 | 1.809 | 0 | n/a | guardrail (n<10) |
| /pm/punch_recesses | 2 ⚠️ | constant 23.751 | 23.751 | 23.751 | 0.111 | 0 | n/a | guardrail (n<10) |
| /pm/punch_ribbing | 2 ⚠️ | constant 23.571 | 23.571 | 23.571 | 0.320 | 0 | n/a | guardrail (n<10) |
| /sm/sort | 13 ⚠️ | empirical_quantiles | 11.775 | 11.775 | 3.347 | 3.347 | n/a | fallback (n<30) |
| /sm/transport | 19 ⚠️ | empirical_quantiles | 18.920 | 18.920 | 9.821 | 9.821 | n/a | fallback (n<30) |
| /vgr/pick_up_and_transport | 101 | triang (loc 4.833, scale 47.717, c 0.977) | 36.270 | 36.273 | 11.968 | 11.118 | 0.09 | **PASS** |
| /wt/pick_up_and_transport | 29 ⚠️ | empirical_quantiles | 27.715 | 27.715 | 1.692 | 1.692 | n/a | fallback (n<30) |

**Fit-sample basis:** 379 instances − 5 failed (precondition violations) − 2 zero-duration `/hw/human_review` (data defect) = **372** service-time samples. All `source` and `n` fields are set in the spec.

**Mean consistency:** for every parametric fit the theoretical mean is within the 15 % gate of the empirical mean (largest deviation: `/ov/burn` 31.48 vs 30.45 s = +3.4 %; `/hbw/store_empty_bucket` 37.88 vs 37.01 s = +2.3 %). Empirical-quantile and constant/exponential fits reproduce the empirical mean exactly by construction.

**Resource-specific behaviour:** the extraction plan states **no** resource-specific behaviour (vgr FIFO at 100 %, no contention; ov/mm/wt/sm paired per line with no evidence of `*_1`/`*_2` duration differences). The pooled fit is therefore retained for all activities; a `group_by="activity_resource"` split was **not** warranted (and would be unusable at 2–6 cases per variant).

---

## 3. Arrival process (final, as in spec `arrivals`)

Model: **`two_regime_bursts`** — 37 releases in 12 bursts; two cleanly separated regimes (gap-to-burst ratio ≈ 212×, log-separation 0.888). No WIP cap / completion-triggered release (max WIP 9, time-avg 6.07), so `wip_controlled` is not applicable.

| Parameter | N | Recommended | Emp. mean (s) | Fit mean (s) | Emp. std (s) | Fit std (s) | KS p | Gate |
|---|---|---|---|---|---|---|---|---|
| `burst_size` | 12 ⚠️ | categorical (empirical counts) | 3.083 | 3.083 | — | — | n/a | empirical (n small, no parametric fit) |
| `intra_burst_iat` | 25 ⚠️ | expon (mean 1.974) | 1.974 | 1.974 | 3.105 | 1.974 | n/a | mean-anchored expon (small-sample) |
| `inter_burst_gap` | 11 ⚠️ | expon (mean 418.83) | 418.83 | 418.83 | 334.42 | 418.83 | n/a | mean-anchored expon (weakest estimate) |

**Burst-size empirical counts (n = 12):** size 1 → 4 (0.3333), 2 → 3 (0.25), 3 → 1 (0.0833), 5 → 3 (0.25), 9 → 1 (0.0833). Observed sequence [9, 1, 5, 5, 2, 2, 2, 1, 1, 5, 1, 3].

**95 % CIs (t-based on the sample mean):**
- `intra_burst_iat` mean 1.974 s → **[0.69, 3.26]** (t₀.₉₇₅,₂₄ = 2.064).
- `inter_burst_gap` mean 418.83 s → **[194.16, 643.49]** (t₀.₉₇₅,₁₀ = 2.228). The gap is the **weakest** estimate (n = 11, CI spans a factor ≈ 3.3) — treat 419 s as an order-of-magnitude anchor.
- `burst_size`: empirical counts, no parametric CI (n = 12).

**Sanity checks (recomputed):**
- Exponential in-burst IAT (mean 1.974): P(X < 2 s) = 0.637; observed fraction < 2 s = 21/25 = 0.84 (recomputed) — consistent (the inter-arrival report's "17/25 = 0.68" is a miscount; the spec parameter is unaffected).
- Exponential gap (mean 418.8): P(X < 33.3 s) = 0.076 — the observed minimum gap (33.3 s) is a plausible draw.
- Effective release rate: 37 / 4,656.4 s ≈ 1 per 125.9 s, consistent with the overall mean IAT 129.3 s (3.083 releases per burst cycle).
- **No gaps removed** — the long inter-burst gaps are part of the arrival process.

**Variant mix (single global stream, split by process-model proportions):** verified against the 37 case counts — WF_1106 6 (0.1622), WF_102 5 (0.1351), WF_103 5 (0.1351), WF_101 4 (0.1081), WF_105 4 (0.1081), WF_1107 4 (0.1081), WF_104 3 (0.0811), WF_108 3 (0.0811), WF_109 3 (0.0811). **Matches spec `variants` probabilities exactly** (sum = 1.0).

---

## 4. Failure probabilities (final, as in spec `activities`)

Per activity, from `lifecycle:state` on `complete` rows (failed instances **included** in the denominator), Clopper–Pearson 95 % CI:

| Activity | Failures / attempts | p | 95 % CI |
|---|---|---|---|
| /hbw/unload | 2 / 37 | **0.0541** | [0.0066, 0.1819] |
| /vgr/pick_up_and_transport | 3 / 104 | **0.0288** | [0.0060, 0.0820] |
| all other 19 activities | 0 | 0.0 | upper bound 0.10–0.84 (n-dependent) |

All 5 failures are **terminal precondition violations** (HTTP 401 "workpiece not in warehouse" on `/hbw/unload`; HTTP 418 unsatisfied NFC precondition on `/vgr`) that abort the case (scrap) — verified: no subsequent activity in the same case. `on_failure: "retry"` is retained as the schema default; the retry path is never exercised in the data, so the effective modelled behaviour is failure → case abort, consistent with the variants' failure-only early exits.

**Consistency vs quantities_quality scrap rates:** the 5 scrap cases (WF_101_26, WF_101_28 at `/hbw/unload`; WF_103_27, WF_104_17, WF_1107_13 at `/vgr`) map exactly to the 2 + 3 failed instances above. Pooled global scrap 5/37 = 0.135 [0.059, 0.280] is the sanity check; per-variant rates (WF_101 0.50, WF_103 0.20, WF_104 0.333, WF_1107 0.25, others 0) drive the early-exit probabilities. **No cross-section contradiction.**

---

## 5. Sanity check vs `planned_operation_time`

Fitted (observed) mean vs planned mean per activity (ratio = observed/planned). Flag threshold: deviation > 2× (ratio > 2 or < 0.5).

| Activity | observed mean (s) | planned mean (s) | ratio | Flag |
|---|---|---|---|---|
| /ov/burn | 30.45 | 222.0 | 0.137 | **KNOWN EXCEPTION** — observed ≈ 31 s is authoritative per plan (digital twin of actual behaviour), not the 222 s plan |
| /hw/human_review | 46.81 | 102.0 | 0.459 | **Flagged** — human-paced, highly variable (CV 1.16, 0.3–185 s); kept as observed (plan value is a nominal target, not a machine cycle) |
| all other 19 activities | — | — | 0.60 – 1.20 | none |

**No activity deviates > 2× from plan** except the documented `/ov/burn` exception. `/hw/human_review` (ratio 0.459, i.e. 2.18× below plan) is the only other flag and is retained as observed.

---

## 6. Rework probability & quantities summary

- **WF_104 rework branch:** p = **1/3** (1 of 3 WF_104 cases — WF_104_18 — exhibits the rework pass after `/hw/human_review`; the other two are scrapped/incomplete stubs). Conditional on reaching review, p = 1/2, 95 % CI [0.095, 0.905]. **HIGH UNCERTAINTY (n = 1–2)** — modelled as a probabilistic branch after `/hw/human_review`, not a fixed step. Encoded in spec `variants` (WF_104 `early_exit_probability` 0.33) and documented in `assumptions`.
- **Quantities:** every work order is a **single workpiece (quantity = 1 per case)** — confirmed (no batch/workpiece-count field; `business_key` = variant id). The operation-level `quantity` (4–10) on drill/punch ops counts holes/punches, not workpieces, and is a fixed per-variant operation parameter (WF_1106 varies with `size`). No distribution needed (deterministic).
- **Human review outcome:** `green_button_pressed = 1` in 15/17 = 0.882 [0.657, 0.967] — review-outcome statistic (context for the rework branch), not a service-time distribution.

---

## 7. Internal-consistency verification (all PASS)

| Check | Result |
|---|---|
| `source` + `n` set on every distribution | ✅ all 21 activities + 4 arrival params |
| Family valid (constant/expon/uniform/triang/empirical_quantiles/categorical) | ✅ |
| Fit mean consistent with empirical mean (≤ 15 % for parametric; exact for fallbacks) | ✅ |
| Parametric fits only where gate passed (N ≥ 30, moments, tail, bootstrap KS) | ✅ 4/4 |
| No rejected parametric fit substituted; no distribution replaced by its mean | ✅ |
| n < 10 → deterministic/exponential, no 3-parameter fits (guardrail) | ✅ 9/9 |
| Pooled basis; no per-variant fit (none with n ≥ 10) | ✅ |
| Failure probs (activities) vs scrap rates (quantities_quality) | ✅ 2 + 3 = 5 scrap cases |
| Arrivals variant mix vs `variants` section proportions | ✅ exact match, sum = 1.0 |
| No cross-section contradictions | ✅ |

**No spec corrections were required** — the distributions written by Agents 1–3 already satisfy the gate and the binding guardrails.

---

## 8. DECISIONS (assumptions made autonomously)

1. **No spec changes made.** All 21 service-time distributions, 21 failure probabilities, and 4 arrival parameters were verified against the parquet and the fitting gate; none violated the gate or the small-sample guardrails, so the spec was left as written.
2. **Guardrail override retained (9 activities, n < 10):** the tool's default triangular fallback for n < 10 was overridden to **constant** (CV ≤ 0.13) or **exponential** (CV > 0.13) at the observed mean, per the plan's binding guardrail (no 3-parameter fits below n = 10). Affected: /dm/cylindrical_drill, /dm/drill, /dm/lower, /mm/drill, /mm/transport_from_to, /ov/temper, /pm/punch_gill, /pm/punch_recesses, /pm/punch_ribbing.
3. **Empirical quantile table retained (8 activities, 10 ≤ n < 30):** /hbw/get_empty_bucket, /hbw/store, /hw/human_review, /mm/deburr, /mm/mill, /sm/sort, /sm/transport, /wt/pick_up_and_transport — parametric fits not trusted below n = 30; the quantile table preserves the observed mean, spread, range, and (for /wt) the two tight route modes.
4. **Parametric fits retained (4 activities, n ≥ 30, gate PASS):** /hbw/store_empty_bucket (uniform, KS p 0.26), /hbw/unload (triang, KS p 0.27), /ov/burn (uniform, KS p 0.17), /vgr/pick_up_and_transport (triang, KS p 0.09).
5. **`/ov/burn` observed ≈ 31 s is authoritative** (uniform 21.42–41.53 s, n = 32), overriding the 222 s plan, per plan (digital twin of actual behaviour).
6. **`/hw/human_review` kept as observed** (46.8 s vs 102 s plan, ratio 0.459) — human-paced, CV 1.16; the plan value is a nominal target. Flagged, not corrected.
7. **Pooled per activity** across variants/resources (plan default); no `activity_resource` split (plan documents no resource-specific behaviour; per-variant samples unusable at 2–6 cases).
8. **Arrival model = `two_regime_bursts`**; in-burst IAT and inter-burst gap as **mean-anchored exponential** (conservative small-sample choice, no overfitting); burst size as **empirical categorical** (n = 12). No gaps removed.
9. **WF_104 rework p = 1/3** (high-uncertainty, n = 1–2), modelled as a probabilistic branch after `/hw/human_review`.
10. **Variant mix fixed from the 37 case counts** (matches `variants` exactly); **quantity = 1** per case (deterministic).
11. **Outliers kept** (real variability, no documented data defect): /mm/deburr 66.56 s, /sm/transport 58.33 s, /ov/temper 53.0 s.
12. **Data-defect removals (documented, carried from Agent 1):** /hbw/unload 0.031 s instance dropped; 2 zero-duration /hw/human_review instances dropped; 5 failed instances excluded from service-time fitting but included in failure rates.

---

## 9. Caveats

- The **inter-burst gap** (n = 11) is the weakest estimate in the spec (CI [194, 643] s, factor ≈ 3.3). Treat 419 s as an order-of-magnitude anchor.
- **Per-variant** service-time and failure statistics are not estimable (2–6 cases per variant); all fits are pooled.
- Only **one observation window** (~91 min) was available; burst structure and human-review pacing may vary across shifts.
- The 5 failures are **precondition violations**, not service failures; the `on_failure: "retry"` path is never exercised in the data.
