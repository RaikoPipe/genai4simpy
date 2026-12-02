# Extraction Plan Report — fischertechnik_lab_A (luminous-cordial-zebra)

**Phase 3 — Parameter Extraction Planning**
Inputs: column mapping report, topology report, simulation spec (log_schema, window, resources, variants, control_policies, initial_state, assumptions).
Data: `work_files/eventlog_cleaned.parquet` — 576 rows, 192 activity instances, 18 cases, 9 variants, 20 activities, 15 resources; window T = 3183.2 s.

---

## 1. Extraction Tasks

### E1 — Service (processing) times per activity
- **Duration definition (binding):** `actual_duration = operation_end_time − time:timestamp` computed on the **`start` row only** of each instance. `complete_service_time` (includes queueing) is never used; `planned_operation_time` kept as reference only.
- **Grouping strategy:** one sample set **per activity**, pooling the two machines of the same class that perform the same activity (identical hardware pairs):
  - `/ov/burn` (ov_1 + ov_2), `/mm/mill` (mm_1 + mm_2), `/mm/deburr` (mm_1 + mm_2), `/mm/drill` (mm_1 + mm_2), `/sm/sort` (sm_1 + sm_2), `/sm/transport` (sm_1 + sm_2), `/wt/pick_up_and_transport` (wt_1 + wt_2).
  - Single-machine activities stay as-is: `/ov/temper` (ov_1), `/hbw/unload` (hbw_2), `/hbw/store_empty_bucket` (hbw_2), `/hbw/store` (hbw_1), `/hbw/get_empty_bucket` (hbw_1), `/hw/human_review` (hw_1), `/pm/punch_recesses|punch_gill|punch_ribbing` (pm_1), `/dm/lower`, `/dm/cylindrical_drill` (dm_2), `/mm/transport_from_to` (mm_2).
  - **`/vgr/pick_up_and_transport`: single transport-time distribution pooling vgr_1 and vgr_2** (identical hardware, per context). **Flag for revisit at the modeling stage** — transport time may depend on route length (start/end positions); a single pooled distribution is a deliberate simplification.
- **No per-activity × resource splits:** the topology shows no resource-specific behaviour (all machine classes: 100% extraneous waiting, no contention; identical hardware pairs), so activity-level pooling is sufficient.
- **Sample inclusion:** successful attempts only (184 success instances). The 8 failed attempts (7× HTTP 418, 1× HTTP 401) are **excluded from service-time samples** (their durations are censored partial attempts) and used only for E4.
- **Censored cases:** the 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are **retained** for service-time estimation wherever their rows are complete (start row with valid `operation_end_time`); they are excluded from routing inference only.
- **Low-n flag:** activities with n ≤ 2 after pooling (e.g., `/pm/*` punch variants, `/dm/*`, `/ov/temper`, `/mm/transport_from_to`) are flagged for the fitting phase — no cross-activity pooling is permitted.

### E2 — Arrival process (two-phase, per context)
- **Case arrival time** = timestamp of the first `scheduled` row of each case (18 cases).
- **Phase 1 — initial burst:** the first 8 cases arrive near-simultaneously; extract the within-burst inter-arrival times (IATs) separately (topology: burst IAT mean ≈ 1.59 s, n = 11, median ≈ 0.91 s).
- **Phase 2 — steady state:** model as a **burst/gap process**, not a single IAT distribution:
  - **Gap IATs** between bursts (topology: mean ≈ 377.5 s, n = 6, median ≈ 299.4 s) — the primary steady-state arrival parameter.
  - **Burst sizes** (observed: 8, 1, 1, 2, 2, 3, 1; mean 2.57) — distribution over burst size.
  - The mixed mean IAT (≈ 134 s) must **not** be used.
- All 18 cases are used (the 4 incomplete cases are retained for arrival statistics).
- Small-sample flag: 7 bursts / 6 gaps — fitting confidence is low; report both point estimates and raw samples.

### E3 — Quantities / activity parameters
The `parameters` string column is parsed into typed columns; extraction targets:
- **`parameter_quantity`**: extract per activity; verify whether constant (expected 1 workpiece per batch). If constant → deterministic; if varying → distribution.
- **`parameter_burn_workpiece_size` (context-dependent, split by activity):**
  - At **`/ov/burn`**: categorical and **deterministic per variant** — extract the variant → size mapping (9 variants).
  - At **drill steps** (`/mm/drill`, `/dm/cylindrical_drill`): **numeric** — extract the sample set for distribution fitting.
- **`parameter_burn_workpiece_thickness`**: extract and check for constancy; if constant → deterministic, else distribution.
- **`parameter_sorting_machine_ejection_position`**: verify the context assumption (uniform over {1,2,3}) against observed values; report observed frequencies.
- Other parameters (`start_position`, `end_position`, `hbw_slot`, `use_nfc`, `temper_intensity`) are parsed for completeness but not fitted (no simulation role identified).

### E4 — Failure / retry rates (per activity)
- **Unified retry mechanism:** HTTP 418 and HTTP 401 are treated as a **single** failure/retry mechanism (retry under a new `event_id`, eventual success).
- Extract **per-activity failure rate** = failed attempts / total attempts for that activity (8 failures across 7 cases; rates are small — report raw counts and rates, with a note that per-activity rates are low-confidence given n).
- Failed attempts are excluded from E1 samples (see above).

### E5 — Distribution review / fitting
Fit candidate distributions to every extracted sample set:
- Service times: 20 activity groups (E1) — expect right-skewed; test e.g. lognormal / gamma / exponential; report fit statistics and AIC-style ranking.
- VGR transport: single pooled distribution (E1, flagged).
- Arrivals: gap IAT distribution, burst IAT distribution, burst-size distribution (E2).
- Numeric `burn_workpiece_size` at drill steps (E3).
- Per-activity failure rates (E4) — Bernoulli parameters, no distribution fit needed beyond rate estimation.
- Output: per-group recommended distribution + parameters, sample size, fit quality, and low-confidence flags.

---

## 2. Exclusions & Censoring

| Item | Treatment | Reason |
|---|---|---|
| 8 failed attempts (7× 418, 1× 401) | Excluded from service-time samples; used for E4 failure rates | Censored partial attempts; retryable per context |
| 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) | Retained for E1/E2 where rows complete; excluded from routing inference only | Context decision: truncation, not abandonment |
| `complete_service_time` | Not used for durations | Includes queueing (misleading) |
| `planned_operation_time` | Reference only | Superseded by actual durations |
| 12 "incomplete interior" cases | Retained for all statistics | Canonical return sequence = window truncation (context overrides `detect_censoring` flag) |

## 3. Skips (and why)

- **Waiting-time / queueing distributions:** not extracted as first-class parameters — waiting is emergent from resource contention and the hbw priority discipline (already in `control_policies`); 64% of waiting is extraneous (hand-off/transport), not queueing.
- **Per-activity × resource service-time splits:** skipped — topology shows no resource-specific behaviour; identical hardware pairs are pooled per context.
- **Early-exit / scrap probabilities:** skipped — no early exits modelled (context: all truncations).
- **`human_workstation_green_button_pressed`:** skipped — dropped in cleaning, out of scope.
- **Cross-activity pooling for sparse activities:** skipped — explicitly forbidden by context; low-n groups are flagged instead.

---

## 4. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| durations-processing-times-agent | **Yes** | Start/end columns exist for all 192 instances. Extract per-activity service times (start-row duration only), pooling same-class machine pairs; single pooled VGR transport distribution (flagged); exclude 8 failed attempts; retain 4 incomplete cases where rows complete. |
| inter-arrival-times-agent | **Yes** | Arrival process always required. Two-phase model: initial 8-case burst IATs + steady-state burst/gap process (gap IATs, burst sizes); do not use mixed mean IAT. |
| quantities-quality-agent | **Yes** | Parameter columns exist (`parameter_quantity`, `parameter_burn_workpiece_size`, `parameter_burn_workpiece_thickness`, `parameter_sorting_machine_ejection_position`). Parse `parameters`; split `burn_workpiece_size` by activity (categorical-per-variant at `/ov/burn`, numeric at drill steps); verify quantity constancy and ejection-position uniformity. |
| distribution-fitting-agent | **Yes** | Distribution review always required. Fit distributions to all E1–E3 sample sets; estimate per-activity failure rates (418+401 unified); flag low-n groups (n ≤ 2) and small arrival samples (7 bursts / 6 gaps). |

**Execution order:** durations + inter-arrival + quantities in parallel → distribution-fitting last (consumes all sample sets).

## 5. Risks / Flags for Modeling Stage

1. **VGR single transport distribution** — pooled across vgr_1/vgr_2 and all routes; revisit if route-length effects matter.
2. **Low-n service-time groups** (punch variants, dm, temper, transport_from_to: n ≤ 2) — fits are low-confidence; consider longer observation before finalizing.
3. **Arrival parameters** from 7 bursts / 6 gaps — small sample; report raw samples alongside fits.
4. **Per-activity failure rates** — 8 failures total; rates are indicative, not statistically robust.
5. **Per-variant routing** (upstream, Phase 2) rests on 1–2 cases per variant — does not block extraction but limits validation of variant-conditional parameters (e.g., burn size mapping).
