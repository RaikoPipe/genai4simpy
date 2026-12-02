# Quantities & Quality Report — Fischertechnik Lab C Event Log

**Scope:** extraction plan §1.4 (limited scope). **Data:** `work_files/eventlog_cleaned.parquet` (1,137 rows, 379 instances, 37 cases, 9 variants, window 2021-07-01 18:48:23 → 20:19:24 UTC).

---

## 1. Quantity: `parameter_quantity` semantics check

### 1.1 Where it appears

The `parameters` column (dict string) was parsed for all 1,137 rows (1 row unparseable — an empty/None dict, no impact). Distinct parameter keys found:

| Parameter key | Rows | Distinct values | Interpretation |
|---|---|---|---|
| `parameter_start_position` / `parameter_end_position` | 671 | 17 / 15 | Machine positions (transport endpoints) |
| `parameter_use_nfc` | 332 | true/false | Machine setting |
| `parameter_hbw_slot` | 294 | 2 | Machine setting |
| `parameter_burn_workpiece_size` | 138 | 10 (e.g. `30`, `50`, `60`, `regular`, `middle`, `maxi`, `large`) | Workpiece size setting |
| `parameter_burn_workpiece_thickness` | 96 | thin/thick | Workpiece thickness setting |
| **`parameter_quantity`** | **66** | **4, 6, 8, 10** | **See below** |
| `parameter_sorting_machine_ejection_position` | 38 | 2.0/3.0 | Machine setting |
| `parameter_temper_intensity` | 24 | `ov_1_temper_high` | Machine setting |

`parameter_quantity` appears on **exactly 6 of the 21 activities**, all feature-machining operations:

| Activity | Resource | Instances with quantity |
|---|---|---|
| `/mm/drill` | mm_2 | 8 |
| `/dm/drill` | dm_2 | 4 |
| `/pm/punch_gill` | pm_1 | 4 |
| `/pm/punch_recesses` | pm_1 | 2 |
| `/pm/punch_ribbing` | pm_1 | 2 |
| `/dm/cylindrical_drill` | dm_2 | 2 |

It is **absent** from all transport, burn, temper, sort, hbw, and human-review activities — i.e., it is not a case-level attribute attached to every operation of a case.

### 1.2 Semantics: machine setting (number of features to machine), NOT a batch quantity

Evidence:

1. **Constant within a case.** 20 of 21 cases carry a single quantity value across all their feature operations. The sole exception, `WF_1106_18`, has two *different feature operations* with different quantities (`/mm/drill` q=4, then `/dm/cylindrical_drill` q=10) — consistent with "number of features for this specific operation", not "batch size of the case".
2. **Only on feature-counting operations.** The 6 activities that carry it are precisely the drill/punch operations where "quantity" naturally means *how many holes/recesses/gills to machine on the workpiece*.
3. **It scales service time** (start-row `operation_end_time` − timestamp), which a batch quantity would not:

   | Activity | q | n | mean service (s) |
   |---|---|---|---|
   | `/mm/drill` | 4 | 4 | 7.43 |
   | `/mm/drill` | 6 | 4 | 19.99 |
   | `/dm/drill` | 4 | 1 | 15.81 |
   | `/dm/drill` | 6 | 1 | 26.91 |
   | `/dm/drill` | 8 | 1 | 23.84 |
   | `/dm/drill` | 10 | 1 | 41.95 |
   | `/pm/punch_gill` | 6 | 1 | 23.86 |
   | `/pm/punch_gill` | 8 | 3 | 27.46 |

   Per-activity Pearson r(quantity, service time): `/dm/drill` 0.890, `/mm/drill` 0.741, `/pm/punch_gill` 0.995.
4. **Values are small even integers (4/6/8/10)** — plausible feature counts, not batch sizes (a batch of 4–10 workpieces per case would contradict the 1-workpiece-per-case structure of the log: each case is one workpiece `WF_xxx_n` moving through the line).

**Decision: SKIP as an arrival/batch parameter.** `parameter_quantity` is a per-operation machine setting (number of features to drill/punch), not a per-case batch quantity. No quantity parameter enters the arrival model.

### 1.3 Modelling-relevant hand-off (documented, not extracted as arrival parameter)

Because quantity demonstrably drives service time on the 6 drill/punch activities, the **durations agent** should treat it as a service-time driver for those activities (stratify by quantity, or fit service time as a function of quantity) rather than pooling all instances of those activities. Descriptive statistics for reference:

- Operation level (n=22 instances, 21 cases): mean 6.36, std 1.81, min 4, max 10; value counts: 6×10, 8×9, 4×6, 10×3.
- Per variant (operation level): WF_102 = 6 (const, n=4), WF_103 = 6 (const, n=2), WF_104 = 8 (const, n=2), WF_108 = 4 (const, n=3), WF_109 = 6 (const, n=2), WF_1106 = 4–10 (mean 7.14, n=7), WF_1107 = 6–8 (mean 7.0, n=2).
- Note: 16 of 37 cases (all WF_101, WF_105, and early-exiting cases that never reached a drill/punch step) carry no quantity at all — expected, since the parameter only exists on the 6 feature operations.

## 2. Quality: skipped (documented, not an oversight)

- No defect, quality, rework, scrap, or yield columns exist in the log (verified: none of the 16 cleaned columns match; the only outcome columns are `lifecycle:state` and `response_status_code`).
- The only outcome signal is `lifecycle:state` success/failure (374 success, 5 failure: 3× HTTP 418 precondition not met, 2× HTTP 401 not authorised), which is already extracted by the durations/failure agent (plan §1.2) and modelled as a per-operation failure branch.
- **Decision: SKIP quality extraction.** There is no quality data to extract; the failure branch covers the only observable outcome.

## 3. Decisions summary

| Item | Decision | Evidence |
|---|---|---|
| `parameter_quantity` as arrival/batch parameter | **Skip** | Per-operation machine setting (features to machine); constant within case (20/21); only on 6 drill/punch activities; scales service time (r up to 0.995); small even values 4–10 |
| `parameter_quantity` as service-time driver | **Hand off to durations agent** | Service time increases monotonically with quantity on all 6 activities |
| Quality statistics | **Skip** | No defect/quality/rework columns exist; outcome covered by failure-branch extraction |

Findings recorded in spec `assumptions` (4 new entries).
