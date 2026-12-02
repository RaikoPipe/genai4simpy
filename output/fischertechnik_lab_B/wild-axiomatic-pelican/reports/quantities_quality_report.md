# Quantity / Quality Statistics — fischertechnik_lab_B (run wild-axiomatic-pelican)

**Extraction 3 of the plan** (`reports/extraction_plan_report.md`, §4). All figures re-verified against the raw cleaned log (`work_files/eventlog_cleaned.parquet`, 1,383 rows / 461 activity instances / 38 cases / 9 variants, window 2021-06-30 15:24:34 → 17:03:37 UTC).

---

## 1. Scope & data basis

- **No quantity columns exist.** Each case is a single part; the log has no batch-size, output-quantity, or yield-per-batch field. Quantity statistics therefore reduce to **case counts** and the **variant mix** (below).
- **Quality** is captured by (a) the **early-exit / quality-gate rate** (cases that leave the system without reaching `/hbw/store`) and (b) **operation failures** (HTTP 418 / 401).
- Outcomes across all 461 instances: **452 success / 9 failure** (7 × HTTP 418, 2 × HTTP 401).
- Censoring: **none** — the 24 cases ending without `/hbw/store` end well inside the window (early exits, not truncation).

---

## 2. Quantity statistics — case counts & variant mix

**Total released cases: 38** (early exits included — an exit does not change the case's variant).

| Variant | Cases | Share | Spec `probability` | Match |
|---|---|---|---|---|
| WF_101 | 6 | 15.8% | 0.1579 | ✅ |
| WF_102 | 5 | 13.2% | 0.1316 | ✅ |
| WF_103 | 5 | 13.2% | 0.1316 | ✅ |
| WF_104 | 5 | 13.2% | 0.1316 | ✅ |
| WF_105 | 4 | 10.5% | 0.1053 | ✅ |
| WF_109 | 4 | 10.5% | 0.1053 | ✅ |
| WF_1106 | 4 | 10.5% | 0.1053 | ✅ |
| WF_108 | 3 | 7.9% | 0.0789 | ✅ |
| WF_1107 | 2 | 5.3% | 0.0526 | ✅ |
| **Total** | **38** | **100%** | — | — |

**Verdict:** the variant mix re-verified from the raw log **matches the plan and the spec's `variants.probability` fields exactly**. No correction needed.

---

## 3. Quality-gate / early-exit rates

A case is an **early exit** if it never reaches `/hbw/store` (the terminal store step).

### 3.1 Overall rate

**24 / 38 = 63.2%** of released cases are early exits (quality-gate rejections or post-failure abandonments).

### 3.2 Per-variant P(early exit) and exit point

| Variant | Cases | Early exits | P(exit) | Exit point(s) — last successful step (or failed step) |
|---|---|---|---|---|
| WF_101 | 6 | 4 | 0.667 | `/hw/human_review` ×3, `/vgr/pick_up_and_transport` ×1 (tail, WF_101_13) |
| WF_102 | 5 | 3 | 0.600 | `/hw/human_review` ×1, **FAILED** `/vgr/pick_up_and_transport` ×1, **FAILED** `/hbw/unload` ×1 |
| WF_103 | 5 | 5 | 1.000 | `/hw/human_review` ×4, `/ov/burn` ×1 |
| WF_104 | 5 | 3 | 0.600 | `/hw/human_review` ×1, `/ov/burn` ×1, **FAILED** `/hbw/unload` ×1 |
| WF_105 | 4 | 2 | 0.500 | `/sm/sort` ×2 |
| WF_108 | 3 | 1 | 0.333 | `/hw/human_review` ×1 |
| WF_109 | 4 | 4 | 1.000 | `/hw/human_review` ×4 |
| WF_1106 | 4 | 2 | 0.500 | `/hw/human_review` ×1, `/dm/cylindrical_drill` ×1 |
| WF_1107 | 2 | 0 | 0.000 | — |
| **Total** | **38** | **24** | **0.632** | — |

**Verdict:** every per-variant `early_exit_probability` and `early_exit_after` field in the spec's `variants` section **matches the raw log exactly** (e.g. WF_101 `{human_review:0.75, vgr:0.25}`, WF_103 `{human_review:0.8, ov/burn:0.2}`, WF_1107 `{}`). **No correction to the spec was required.**

### 3.3 Overall exit-point distribution (corrected)

The plan's stated distribution ("14 after `/hw/human_review`; `/sm/sort` 2, `/ov/burn` 1, `/dm/cylindrical_drill` 1, after-failure abandonment 3" — which sums to 21, not 24) is **not supported by the raw log**. The actual distribution (by last successful step, or failed step for abandonments) is:

| Exit point | Count | Notes |
|---|---|---|
| after successful `/hw/human_review` | **15** | quality-gate rejection (the dominant mode) |
| after successful `/ov/burn` | **2** | WF_103_14, WF_104_7 (early, pre-review) |
| after successful `/sm/sort` | **2** | WF_105_10, WF_105_11 |
| after successful `/dm/cylindrical_drill` | **1** | WF_1106_9 |
| after successful `/vgr/pick_up_and_transport` (tail) | **1** | WF_101_13 (passed review, exited in get/store tail) |
| abandonment after **FAILED** `/hbw/unload` (HTTP 401) | **2** | WF_102_17, WF_104_9 |
| abandonment after **FAILED** `/vgr/pick_up_and_transport` (HTTP 418) | **1** | WF_102_16 |
| **Total** | **24** | — |

So the dominant exit is **after a successful `/hw/human_review` (15 cases, 62.5% of exits)** — consistent with the quality-gate interpretation. The 3 post-failure abandonments are a distinct, smaller mode.

---

## 4. Failure counts (cross-check with Extraction 1)

**9 failures total: 7 × HTTP 418 (precondition not met), 2 × HTTP 401 (not authorised).**

| Activity | 418 | 401 | Total |
|---|---|---|---|
| `/wt/pick_up_and_transport` | 4 | 0 | 4 |
| `/hbw/store_empty_bucket` | 2 | 0 | 2 |
| `/hbw/unload` | 0 | 2 | 2 |
| `/vgr/pick_up_and_transport` | 1 | 0 | 1 |
| **Total** | **7** | **2** | **9** |

- All 418s are "precondition not met" (resource/position not ready); both 401s are "not authorised" on the very first `/hbw/unload` of a case (WF_102_17, WF_104_9) — these two cases never progressed past step 1.
- **Cross-check:** these 9 failures are exactly the instances excluded from duration fitting in Extraction 1 and the basis of its per-activity failure probabilities. Counts are consistent.
- **Retry chains:** failed operations are retried as new instances of the same case. The longest retry chain is `/vgr/pick_up_and_transport` on WF_104_11 and WF_104_8 (6 instances each); `/wt/pick_up_and_transport` on WF_104_8 (4 instances, 2 of which failed with 418).

---

## 5. Routing detail — `/hbw/store_empty_bucket` presence (WF_102 / WF_104)

The plan asked to re-verify the "50% in complete cases" presence probability.

| Variant | Complete cases | With `store_empty_bucket` | Presence (complete) |
|---|---|---|---|
| WF_102 | 2 (WF_102_15, WF_102_18) | 2 | **100%** |
| WF_104 | 2 (WF_104_8, WF_104_11) | 2 | **100%** |

- **The plan's "50% in complete cases" is NOT supported.** In the raw log, **100% of complete cases** for both WF_102 and WF_104 contain `/hbw/store_empty_bucket` (as a concurrent bucket-handling operation, overlapping the part transport).
- The only two cases lacking it — WF_102_17 and WF_104_9 — **both failed at the first `/hbw/unload` (HTTP 401)** and never reached the `store_empty_bucket` step. So the *conditional* presence probability (given the case reaches that step) is **1.0**, not 0.5.
- **Spec impact:** WF_104's step list already carries `/hbw/store_empty_bucket` at probability 1.0 (consistent). **WF_102's step list omits `/hbw/store_empty_bucket` entirely** — see discrepancy D2 below.

---

## 6. Spec verification & corrections

| Spec field | Re-verified? | Result |
|---|---|---|
| `variants[*].probability` (variant mix) | ✅ | Matches raw log exactly — **no change** |
| `variants[*].early_exit_probability` | ✅ | Matches raw log exactly — **no change** |
| `variants[*].early_exit_after` / `early_exit_after_n_steps` | ✅ | Matches raw log exactly — **no change** |
| `assumptions` | ✅ | Appended 6 new findings (quantity scope, variant mix, exit distribution, failure counts, `store_empty_bucket` presence, WF_102 routing gap) |

**No numeric field in the spec's `variants` section was contradicted by the data, so none was corrected.** The corrections below are to the *plan's* stated figures and to a *routing* gap, recorded as findings.

---

## 7. Findings & discrepancies

- **D1 — Plan's overall exit-point distribution is off.** The plan said "14 after `/hw/human_review`, `/ov/burn` 1" (summing to 21). The raw log gives **15 after `/hw/human_review`, `/ov/burn` 2**, plus 1 tail exit after `/vgr/pick_up_and_transport` (WF_101_13) the plan did not list. The per-variant spec fields were already correct; only the plan's aggregate summary needed correcting.
- **D2 — WF_102 step list omits `/hbw/store_empty_bucket`.** The raw log shows `/hbw/store_empty_bucket` present in **100% of complete WF_102 cases** (and 4/5 of all WF_102 cases), as a concurrent bucket-handling step. Every other variant's step list includes it; WF_102's does not. This is a **routing/topology gap** (outside the quantity/quality scope of this extraction) and is flagged for the topology/distribution agents rather than silently edited here.
- **D3 — Plan's "50% `store_empty_bucket` in complete cases" is wrong.** Actual is **100%** for both WF_102 and WF_104 complete cases; the two absent cases failed at step 1 and never reached the step.
- **Q1 — No quantity dimension.** Confirmed there is no batch/quantity field; the model is single-part-per-case. If a future run introduces batch sizes, a quantity column must be added to the log schema.

---

## 8. QUESTIONS FOR USER

1. **WF_102 routing (D2):** Should `/hbw/store_empty_bucket` be added to the WF_102 step list (probability 1.0, concurrent with the part transport, mirroring WF_104)? The data support it, but it is a topology change outside this extraction's scope — confirm before the spec's WF_102 sequence is edited.
2. **Exit-point semantics (D1):** For the overall exit-point distribution, should the tail exit WF_101_13 (passed `/hw/human_review`, then exited after a `/vgr/pick_up_and_transport` in the get/store tail) be counted as "after human review" (giving 16 post-review exits) or kept separate as "after `/vgr/pick_up_and_transport`" (giving 15 + 1)? The per-variant spec fields already keep them separate; the aggregate summary should match that convention.
3. **`store_empty_bucket` presence (D3):** Confirm the conditional presence probability for WF_102/WF_104 is **1.0** (given the case reaches the step), replacing the plan's "50%". The two cases without it failed at the first `/hbw/unload` and are not evidence of a 50% routing branch.
