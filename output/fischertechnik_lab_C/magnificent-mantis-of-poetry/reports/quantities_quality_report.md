# Quantities & Quality Report — fischertechnik_lab_C (magnificent-mantis-of-poetry)

**Phase:** 4 · Agent 3 (quantities-quality) · **Data:** `work_files/eventlog_cleaned.parquet` (1,137 rows, 379 instances, 37 work orders, 9 variants)
**Window:** 2021-07-01 18:48:23 → 20:19:24 UTC (≈ 91 min)

---

## 1. Batch Quantities

**Finding: every work order is a single workpiece (quantity = 1 per case) — confirmed.**

- No batch/workpiece-count field exists in `parameters` or `requested_service_url` for any of the 37 cases. `business_key` in the service URLs equals the variant id (e.g. `business_key=WF_103`) for all 37 cases — it identifies the work order, not a batch size.
- The `quantity` field that does appear (values 4–10) occurs **only on drill/punch operations** and counts **holes/punches per operation**, not workpieces:

| Activity | Cases | quantity (holes/punches) | size param |
|---|---|---|---|
| `/mm/drill` | WF_102 ×4, WF_108 ×3, WF_1106 ×1 | 6 (WF_102), 4 (WF_108, WF_1106_18) | 30 |
| `/dm/drill` | WF_1106 ×4 | 4, 6, 8, 10 | 35, 50, 40, 55 |
| `/dm/cylindrical_drill` | WF_1106 ×2 | 8, 10 | 60 |
| `/pm/punch_gill` | WF_104 ×2, WF_1107 ×2 | 8 (WF_104), 6/8 (WF_1107) | — |
| `/pm/punch_recesses` | WF_103 ×2 | 6 | — |
| `/pm/punch_ribbing` | WF_109 ×2 | 6 | — |

- Per-variant operation quantity is fixed except WF_1106, where `/dm/drill` quantity (4–10) co-varies with workpiece `size` (35–60).
- **Modelling:** all cases enter the system with quantity = 1. Operation-level `quantity`/`size` are fixed per-variant operation parameters (WF_1106: quantity varies with size) — they do not affect batch size, throughput units, or scrap denominators.

## 2. Scrap Rates (failure-only, per variant)

A case is scrapped iff it ends on a **failed** activity instance (`lifecycle:state = failure` on `complete`). Verified: exactly 5 cases fail, all terminal (no subsequent activity in the same case): WF_101_26, WF_101_28 (`/hbw/unload` HTTP 401), WF_103_27, WF_104_17, WF_1107_13 (`/vgr/pick_up_and_transport` HTTP 418). The 19 success-ending non-terminal stubs are **excluded** from early-exit estimation (missing data / partial log, not real scrap).

| Variant | Scrapped / Cases | Rate | 95 % Wilson CI |
|---|---|---|---|
| WF_101 | 2 / 4 | 0.500 | [0.150, 0.850] |
| WF_102 | 0 / 5 | 0.000 | [0.000, 0.434] |
| WF_103 | 1 / 5 | 0.200 | [0.036, 0.624] |
| WF_104 | 1 / 3 | 0.333 | [0.061, 0.792] |
| WF_105 | 0 / 4 | 0.000 | [0.000, 0.490] |
| WF_108 | 0 / 3 | 0.000 | [0.000, 0.562] |
| WF_109 | 0 / 3 | 0.000 | [0.000, 0.562] |
| WF_1106 | 0 / 6 | 0.000 | [0.000, 0.390] |
| WF_1107 | 1 / 4 | 0.250 | [0.046, 0.699] |
| **Pooled (sanity)** | **5 / 37** | **0.135** | **[0.059, 0.280]** |

- Denominators are 3–6 cases → CIs are wide; per-variant rates are point estimates with high uncertainty. The pooled rate (5/37 ≈ 0.135) is the sanity check; per-variant rates drive the early-exit probabilities in the spec.
- Failure causes are precondition violations (401 "workpiece not in warehouse", 418 unsatisfied NFC precondition), not service failures — each aborts its case (scrap).

## 3. WF_104 Rework Branch

- WF_104 has 3 cases: WF_104_17 (16 steps, ends success at non-terminal `/vgr` — stub), WF_104_18 (23 steps, ends success at non-terminal `/vgr` — stub, **contains the rework pass**), WF_104_19 (6 steps, ends success at non-terminal `/sm/sort` — stub, never reached review). No WF_104 case completes to `/hbw/store`.
- **Rework pass observed in 1 of 3 WF_104 cases** (WF_104_18): after `/hw/human_review` (step 14), steps 15–23 = `/vgr/pick_up_and_transport`, `/hbw/store_empty_bucket`, `/ov/burn`, `/wt/pick_up_and_transport`, `/mm/mill`, `/sm/sort`, `/vgr` ×3 — a second burn/mill/sort cycle, consistent with a failed-review rework loop.
- **Rework-branch probability: p = 1/3** (1 of 3 WF_104 cases; per plan). Conditional on actually reaching `/hw/human_review` (2 of 3 cases did), p = 1/2, 95 % CI [0.095, 0.905]. **HIGH UNCERTAINTY (n = 1–2)** — model as a **probabilistic branch after `/hw/human_review`**, not a fixed step.
- Corroboration: WF_104_18 is the only WF_104 case with `green_button_pressed = 0` (review failed → rework); WF_104_17 had green = 1 and continued on the normal path.

## 4. Human Review Outcomes

- 17 `/hw/human_review` instances (one per case that reached review, across 17 cases).
- `human_workstation_green_button_pressed = 1` in **15/17 = 0.882** (95 % CI [0.657, 0.967]); `= 0` in 2/17:
  - WF_103_25 — case ends at review (non-terminal stub; missing data, no observable consequence)
  - WF_104_18 — triggers the rework pass (Section 3)
- **Interpretation:** green = review passed (continue); green = 0 = review failed (rework where the variant has a rework loop). The 0.882 pass rate is the review-outcome statistic; the rework branch (Section 3) is its consequence for WF_104.

## 5. Other Quality Columns

None exist. There are no defect counts, no rework quantities, no inspection results beyond the green-button flag and the 5 failed instances. Nothing further is modelled — no invented quality metrics.

---

## DECISIONS (assumptions made autonomously)

1. **Quantity = 1 workpiece per case** for all 37 cases: no batch field exists; the operation-level `quantity` (4–10) on drill/punch ops counts holes/punches, not workpieces, and is treated as a fixed per-variant operation parameter (WF_1106 varies with `size`).
2. **Scrap = failure-only case termination** (5 cases). The 19 success-ending non-terminal stubs are excluded from early-exit estimation as missing data (per `lifecycle:state`), consistent with the extraction plan.
3. **Per-variant scrap rates reported with 95 % Wilson CIs** (denominators 3–6); pooled 5/37 ≈ 0.135 reported as sanity check.
4. **WF_104 rework probability = 1/3** (1 of 3 cases; 1 of 2 that reached review) — flagged high-uncertainty, modelled as a probabilistic branch after `/hw/human_review`.
5. **Green-button pass rate 15/17 = 0.882** reported as the review-outcome statistic; green = 0 interpreted as failed review (rework for WF_104; unobservable consequence for the WF_103_25 stub).
6. All numbers computed from `eventlog_cleaned.parquet` (start rows for parameters, complete rows for outcomes); no trace replay — only rates/probabilities enter the spec.
