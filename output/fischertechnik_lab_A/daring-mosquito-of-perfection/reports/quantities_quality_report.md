# Quantities & Quality Report — Fischertechnik Lab A (Phase 4)

## 1. Scope & data basis

- Source: `work_files/eventlog_cleaned.parquet` (576 rows, 192 activity instances, 18 cases, 9 variants; window 2021-07-06 15:08:27.914751Z → 16:01:31.117Z).
- Parameters were parsed from the `parameters` string in Phase 1 into dedicated columns (`quantity`, `workpiece_size`, `hbw_slot`, `use_nfc`, `burn_workpiece_thickness`, `temper_intensity`, `sorting_machine_ejection_position`).
- **Deployment row (extraction plan §4):** quantities only — quality part skipped (see §6).
- All parameter values are constant across the 3 lifecycle rows (`scheduled`/`start`/`complete`) of each instance; statistics below are computed on **instances** (deduplicated on `identifier:id`), never on rows.
- Note: `compute_grouped_statistics` is bound to the raw log where `quantity` still lives inside the unparsed `parameters` string, so per-activity statistics were computed via `run_python` on the cleaned log (same numbers, reproducible).

## 2. `quantity` (11 instances / 33 rows, values {4, 6, 8, 10})

Quantity is **deterministic per variant × activity** — every instance of a given (variant, activity) pair carries exactly one value (0 instances with >1 distinct value). No distribution fitting is warranted; the mapping below is the model input.

### 2.1 Per-activity statistics (instances)

| Activity | n | min | max | mean | std | distinct |
|---|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | 2 | 4 | 4 | 4.0 | 0.0 | 1 |
| `/mm/drill` | 4 | 4 | 6 | 5.5 | 1.0 | 2 |
| `/pm/punch_gill` | 1 | 8 | 8 | 8.0 | — | 1 |
| `/pm/punch_recesses` | 2 | 6 | 6 | 6.0 | 0.0 | 1 |
| `/pm/punch_ribbing` | 2 | 6 | 10 | 8.0 | 2.828 | 2 |
| **Overall** | **11** | **4** | **10** | **6.0** | **1.789** | 4 |

Value counts (instances): 4 → 3, 6 → 6, 8 → 1, 10 → 1.

### 2.2 Deterministic variant × activity mapping (model input)

| Activity | Variant | quantity |
|---|---|---|
| `/dm/cylindrical_drill` | WF_1106 | 4 |
| `/mm/drill` | WF_102 | 6 |
| `/mm/drill` | WF_108 | 4 |
| `/mm/drill` | WF_1107 | 6 |
| `/pm/punch_gill` | WF_104 | 8 |
| `/pm/punch_recesses` | WF_103 | 6 |
| `/pm/punch_ribbing` | WF_109 | 6 |
| `/pm/punch_ribbing` | WF_1107 | 10 |

Interpretation: quantity is a per-variant process parameter (number of holes/recesses/ribs to machine), not a batch size — it is attached to the machining step of the single workpiece.

## 3. `burn_workpiece_size` (context-dependent, 19 instances / 57 rows)

### 3.1 At `/ov/burn` — categorical, deterministic per variant (no distribution fitting)

13 instances (39 rows); each variant has exactly one size across all its cases (0 instances with >1 value):

| Variant | size |
|---|---|
| WF_101 | regular |
| WF_102 | middle |
| WF_103 | large |
| WF_104 | maxi |
| WF_105 | regular |
| WF_108 | maxi |
| WF_109 | regular |
| WF_1106 | middle |
| WF_1107 | large |

### 3.2 At drill steps — numeric (6 instances / 18 rows)

| Activity | Variant / case | size |
|---|---|---|
| `/mm/drill` | WF_102 (cases _31, _32) | 30 |
| `/mm/drill` | WF_108 (case _17) | 30 |
| `/mm/drill` | WF_1107 (case _16) | 40 |
| `/dm/cylindrical_drill` | WF_1106_21 | 60 |
| `/dm/cylindrical_drill` | WF_1106_22 | 50 |

- `/mm/drill`: deterministic per variant (30 for WF_102/WF_108, 40 for WF_1107) — no distribution fitting.
- `/dm/cylindrical_drill`: **varies per case within WF_1106** (60 vs 50). With n=2 the only defensible model is **discrete uniform over {50, 60}** (small-sample flag; revisit with more data).
- Combined drill-size sample (descriptive only, not a fit): n=6, values {30:3, 40:1, 50:1, 60:1}, mean 38.33, std 12.02.

## 4. Other sparse parameters — deterministic, no distribution fitting

| Parameter | Instances | Finding |
|---|---|---|
| `temper_intensity` | 5 (all `/ov/temper`, all on ov_1) | Constant `ov_1_temper_high` — deterministic. |
| `hbw_slot` | 46 | Deterministic per activity: `hbw_1_automatic_pos` for `/hbw/get_empty_bucket` + `/hbw/store`; `hbw_2_automatic_pos` for `/hbw/store_empty_bucket` + `/hbw/unload`. |
| `use_nfc` | 52 | Deterministic per activity: `true` on all 4 hbw activities, `false` on `/sm/sort`. |
| `burn_workpiece_thickness` | 13 (all `/ov/burn`) | Deterministic per variant: **thin** — WF_101, WF_102, WF_103, WF_104, WF_109; **thick** — WF_105, WF_108, WF_1106, WF_1107. |
| `sorting_machine_ejection_position` | 6 (all `/sm/sort`) | Observed values {1:2, 2:2, 3:2} — consistent with the spec's **stochastic uniform over {1,2,3}**; kept as uniform per spec, **not refit** (binding rule). |

## 5. Consistency checks

- Every parameter is constant within an instance (0 instances with >1 distinct value for any of the 7 parameter columns).
- Burn size and thickness are both pure functions of variant (no case-level variation) — the variant→(size, thickness) table in §3.1/§4 is complete for all 9 variants.
- Quantity appears only on the 5 machining activities (drill ×2, punch ×3); no other activity carries a quantity.

## 6. Quality — SKIPPED (explicit)

**No quality/scrap column exists in the log.** All 8 failed attempts (7× HTTP 418 precondition, 1× HTTP 401 auth) are **retryable**: each is followed by a new `event_id` repeating the same activity on the same resource until success, and the workpiece continues. There is **no scrap, no abandonment, no rework loop** — hence no yield/defect-rate estimation is possible or needed. Yield of completed cases is 100% by construction (consistent with `early_exit_probability = 0` for all variants in the spec).

## 7. Assumptions (autonomous mode)

1. **`/dm/cylindrical_drill` size** (50 vs 60 across the two WF_1106 cases) is modelled as discrete uniform over {50, 60} — the only distribution consistent with n=2; flagged as small-sample.
2. **Quantity treated as a per-variant process parameter** (holes/recesses/ribs to machine), not a batch size: it is attached to a single workpiece's machining step and is constant per variant×activity.
3. **`/mm/drill` size treated as deterministic per variant** (30/30/40) rather than pooled with `/dm/cylindrical_drill` — the two drill activities are different machines (mm vs dm) with different size domains, and the binding rule forbids pooling across activities.
4. `compute_grouped_statistics` could not be used for `quantity` (tool is bound to the raw log where the column is unparsed); statistics were computed via `run_python` on the cleaned log instead — numbers are reproducible from `eventlog_cleaned.parquet`.
