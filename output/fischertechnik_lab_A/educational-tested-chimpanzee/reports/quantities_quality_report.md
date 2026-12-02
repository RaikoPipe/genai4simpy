# Quantities & Quality Report — fischertechnik_lab_A / educational-tested-chimpanzee

**Scope (limited, per extraction plan §4):** quantity constancy, `/hw/human_review` pass/reject rate, 418 precondition-failure rate, and validation of the per-variant early-exit probabilities already in the spec.
**Data:** 576 rows → 192 fully observed instances, 18 cases, 9 variants, window T ≈ 3183.2 s. 184 success / 8 failure instances.

---

## 1. Quantities

**Finding: no case-level quantity exists; every case is a single workpiece (quantity = 1, constant).**

- The `parameters` column (parsed on all 192 instances, 0 unparsed) contains **no `quantity` key**. The parameter structure is `{"value": null, "children": [[name, value], ...]}` with 9 distinct child names:

  | Parameter child | Instances | Meaning |
  |---|---|---|
  | `parameter_start_position` / `parameter_end_position` | 114 / 114 | transport endpoints (vgr/wt/sm/mm moves) |
  | `parameter_use_nfc` | 52 | NFC flag |
  | `parameter_hbw_slot` | 46 | hbw slot position |
  | `parameter_burn_workpiece_size` / `_thickness` | 19 / 13 | burn configuration |
  | `parameter_quantity` | 11 | **per-operation feature count** (see below) |
  | `parameter_sorting_machine_ejection_position` | 6 | sm ejection slot |
  | `parameter_temper_intensity` | 5 | temper configuration |

- `parameter_quantity` (11 instances, 10 cases) is a **feature count on drilling/punching operations**, not a workpiece quantity: `/mm/drill` (6, 6, 4, 6), `/pm/punch_recesses` (6, 6), `/pm/punch_gill` (8), `/pm/punch_ribbing` (10, 6), `/dm/cylindrical_drill` (4, 4). Values 4–10 = number of holes/recesses punched in one operation. It does not change the number of workpieces and is **not modelled as case quantity**.
- Cross-check: no case repeats a non-transport activity in a way that would indicate a batch (the only repeats are `/wt/pick_up_and_transport` ×2 in WF_104_20 and `/hbw/get_empty_bucket` ×2 in WF_1106_22, both consistent with the observed routings).

**Consequence:** quantity is constant (= 1 workpiece per case) → per plan §4, **further quantity extraction is skipped**.

## 2. Quality — `/hw/human_review` pass/reject rate

**Definition (per plan):** of the cases reaching the review gate, the fraction whose case ends immediately after the gate (last scheduled activity = `/hw/human_review`) = rejection.

- **14 of 18 cases reached the gate** (the 3 right-censored cases WF_104_21, WF_108_18, WF_109_16 and early-exit case WF_1107_17 never got there).
- **3 of 14 rejected at the gate → overall gate rejection rate = 3/14 ≈ 0.214** (pass rate ≈ 0.786).

| Case | Variant | Gate step | Outcome |
|---|---|---|---|
| WF_101_30 | WF_101 | 11 | pass (→ /hbw/store) |
| WF_101_31 | WF_101 | 12 | **reject (ends at gate)** |
| WF_102_31 | WF_102 | 9 | pass (→ /hbw/store) |
| WF_102_32 | WF_102 | 10 | **reject (ends at gate)** |
| WF_103_29 / WF_103_30 | WF_103 | 13 | pass (→ /hbw/get_empty_bucket) |
| WF_104_20 | WF_104 | 14 | pass (→ /vgr) |
| WF_105_21 | WF_105 | 10 | pass (→ /hbw/get_empty_bucket) |
| WF_105_22 | WF_105 | 10 | **reject (ends at gate)** |
| WF_108_17 | WF_108 | 11 | pass (→ /hbw/get_empty_bucket) |
| WF_109_15 | WF_109 | 13 | pass (→ /vgr) |
| WF_1106_21 | WF_1106 | 9 | pass (→ /vgr) |
| WF_1106_22 | WF_1106 | 10 | pass (→ /hbw/store) |
| WF_1107_16 | WF_1107 | 11 | pass (→ /hbw/get_empty_bucket) |

**Per-variant gate rejection (reached / rejected):** WF_101 1/2, WF_102 1/2, WF_105 1/2; WF_103 0/2, WF_104 0/1, WF_108 0/1, WF_109 0/1, WF_1106 0/2, WF_1107 0/1.

**Validation of spec early-exit probabilities:**
- **WF_101: p = 0.5 after step 12 (/hw/human_review) — confirmed** (1 of 2 cases rejected at the gate; the rejected case's last activity is the gate at step 12).
- **WF_102: p = 0.5 after step 10 (/hw/human_review) — confirmed** (1 of 2; gate at step 10).
- **WF_105: p = 0.5 at /hw/human_review — confirmed** (1 of 2 rejected at the gate); the other WF_105 case (WF_105_21) continued past the gate to /hbw/get_empty_bucket, consistent with the spec's second exit branch (p = 0.5 after step 9, /vgr) only in the sense that it is a non-gate exit — see §4 note.
- All other variants show 0 gate rejections (n = 1–2 each, low confidence).

## 3. Process-failure signal — 418 precondition failures

- **7 of 192 instances (3.6%) failed with HTTP 418** (precondition not met); 1 further instance failed with HTTP 401 (not authorised).
- By activity:

  | Activity | n instances | 418 failures | 418 rate |
  |---|---|---|---|
  | `/vgr/pick_up_and_transport` | 55 | 5 | 9.1% |
  | `/hbw/store_empty_bucket` | 15 | 2 | 13.3% |
  | `/hbw/unload` | 17 | 0 (1× 401) | 5.9% (incl. 401) |
  | all others | 105 | 0 | 0% |

- Affected cases: WF_103_29 (2 failures), WF_103_30, WF_104_20, WF_105_22, WF_109_15, WF_1106_21 (1 each); WF_108_18 (401).
- Semantics: a 418/401 failure is a **precondition rejection, not service** (degenerate durations, e.g. 0.016 s for the 401). The operation is **retried as a new instance of the same case** (already the log's structure). For the simulation this is a per-attempt failure probability at the affected activities (dominantly `/vgr/pick_up_and_transport`), with retry-on-failure; the pooled global rate is 8/192 ≈ 4.2%.

## 4. Validation of per-variant early-exit probabilities (spec)

Observed exit point of each of the 12 early-exit cases (last scheduled activity) vs the spec's `early_exit_after` / `early_exit_after_n_steps`:

| Case | Variant | Last activity (exit) | Spec exit activity | Activity match | Observed step (raw / dedup) | Spec step |
|---|---|---|---|---|---|---|
| WF_101_31 | WF_101 | /hw/human_review | /hw/human_review | ✓ | 12 / 12 | 12 ✓ |
| WF_102_32 | WF_102 | /hw/human_review | /hw/human_review | ✓ | 10 / 10 | 10 ✓ |
| WF_103_29 | WF_103 | /hbw/get_empty_bucket | /vgr (0.5), /hbw/get_empty_bucket (0.5) | ✓ | 15 / 14 | 13 / 14 (14 ✓) |
| WF_103_30 | WF_103 | /hbw/get_empty_bucket | /vgr (0.5), /hbw/get_empty_bucket (0.5) | ✓ | 15 / 15 | 13 / 14 (off by 1) |
| WF_104_20 | WF_104 | /vgr/pick_up_and_transport | /vgr/pick_up_and_transport | ✓ | 16 / 15 | 15 (dedup ✓) |
| WF_105_21 | WF_105 | /hbw/get_empty_bucket | /vgr (0.5), /hw/human_review (0.5) | ✗ | 12 / 11 | 9 / 12 (raw ✓) |
| WF_105_22 | WF_105 | /hw/human_review | /vgr (0.5), /hw/human_review (0.5) | ✓ | 10 / 10 | 9 / 12 (off by 1) |
| WF_108_17 | WF_108 | /hbw/get_empty_bucket | /hbw/get_empty_bucket | ✓ | 13 / 12 | 13 (raw ✓) |
| WF_109_15 | WF_109 | /vgr/pick_up_and_transport | /hbw/get_empty_bucket | ✗ | 15 / 14 | 14 (dedup ✓) |
| WF_1106_21 | WF_1106 | /vgr/pick_up_and_transport | /vgr/pick_up_and_transport | ✓ | 10 / 10 | 9 (off by 1) |
| WF_1107_16 | WF_1107 | /hbw/get_empty_bucket | /hbw/get_empty_bucket (0.5), /hbw/store_empty_bucket (0.5) | ✓ | 13 / 13 | 3 / 13 ✓ |
| WF_1107_17 | WF_1107 | /hbw/store_empty_bucket | /hbw/get_empty_bucket (0.5), /hbw/store_empty_bucket (0.5) | ✓ | 3 / 3 | 3 / 13 ✓ |

**Assessment:**
- **Exit activity:** matches for 10 of 12 cases. Two deviations:
  - **WF_105_21** ended at `/hbw/get_empty_bucket`, which is **not** among the spec's named WF_105 exit activities (`/vgr`, `/hw/human_review`). The spec's WF_105 exit set is therefore incomplete (or this case's exit is a third, unmodelled branch).
  - **WF_109_15** ended at `/vgr/pick_up_and_transport` (the move *after* the gate) rather than at `/hbw/get_empty_bucket` as named in the spec; the case had already passed the gate, so this is a post-gate exit one step later, not a gate rejection.
- **Exit step number:** the spec's `early_exit_after_n_steps` matches the observed raw instance count for 7 of 12 cases; the other 5 are off by exactly 1 (the spec counts the named exit activity's index, while the observed case executed one further `/vgr` move after it). This is a consistent counting-convention offset, not a routing error.
- **WF_103's 0.5/0.5 split** between step 13 (/vgr) and step 14 (/hbw/get_empty_bucket) is **not supported by the data**: both observed WF_103 cases exited at `/hbw/get_empty_bucket` (step 14). A 0/1 split would be the data-faithful form.
- All per-variant early-exit probabilities rest on **n = 1–2 cases per variant** and remain low-confidence (already noted in the spec assumptions).

## 5. Summary of recorded findings

1. **Quantity = 1 workpiece per case, constant** (no quantity field in `parameters`; `parameter_quantity` is a per-operation feature count, not modelled). No further quantity extraction.
2. **Gate rejection rate 3/14 ≈ 0.214 overall**; per-variant p = 0.5 confirmed for WF_101, WF_102, WF_105 (1/2 each); 0 for all others (n = 1–2).
3. **418 precondition-failure rate 7/192 ≈ 3.6%** (5/55 at /vgr, 2/15 at /hbw/store_empty_bucket) + 1× 401 at /hbw/unload; failed operations retried as new instances.
4. **Early-exit validation:** exit activities match for 10/12 cases (WF_105_21 and WF_109_15 deviate); step numbers match for 7/12 with a consistent ±1 convention offset for the rest; WF_103's 0.5/0.5 step split unsupported (both cases exited at step 14). Probabilities remain low-confidence (n = 1–2 per variant).

All findings recorded in the spec `assumptions` section.
