# Extraction Plan — Fischertechnik Lab C Event Log

**Basis:** `reports/simulation_spec.json` (log_schema, window, resources, variants, control_policies, initial_state, assumptions), `reports/topology_report.md`, `reports/column_mapping_report.md`.
**Data:** `work_files/eventlog_cleaned.parquet` — 379 activity instances (3 lifecycle rows each), 37 cases, 21 activities, 15 resources, 9 variants; window 2021-07-01 18:48:23 → 20:19:24 UTC (5,461.5 s). Outcomes: 374 success, 5 failure (3 × HTTP 418, 2 × HTTP 401).

---

## 1. Parameter Extractions Required

### 1.1 Service times per activity (primary extraction)

- **Definition (authoritative):** service time = `operation_end_time` − `time:timestamp` on the **`start` row** of each instance (observed range 0–185 s, median ≈ 32 s). `complete_service_time` is **not** used (includes queueing); `planned_operation_time` is nominal planning data, used only as a reference check.
- **Grouping:**
  - **Primary: per activity** (21 activities).
  - **Secondary: per activity × resource** for the 7 activities observed on two machines (topology shows the same activity executed on floor-1 and floor-2 machines, which may differ in behaviour): `/vgr/pick_up_and_transport` (vgr_1/vgr_2), `/ov/burn` (ov_1/ov_2), `/wt/pick_up_and_transport` (wt_1/wt_2), `/mm/deburr` (mm_1/mm_2), `/mm/transport_from_to` (mm_1/mm_2), `/sm/sort` (sm_1/sm_2), `/sm/transport` (sm_1/sm_2). For each, compare the two resource samples (means, CVs, KS test); **pool at activity level if no significant difference**, keep separate only where evidence of resource-specific behaviour exists.
  - All other activities run on a single machine (hbw, ov/temper, mm/mill, mm/drill, dm/*, pm/*, hw) → activity level only.
- **Success vs failure:** fit service-time distributions on **success instances only (n=374)**. The 5 failed instances are **excluded from distribution fitting** but their durations are reported descriptively (per failure, with status code 418/401) — 418 = precondition not met, 401 = not authorised; failures are expected to be short (precondition check) and are modelled as a short/zero-duration failure branch, not a fitted distribution (n=5 is too small).
- **Reference check:** for each activity, compare observed service-time mean/median against `planned_operation_time` (nominal) and report the ratio — sanity check on the `operation_end_time` interpretation and on whether the nominal can be used as a fallback for activities with very small samples.
- **Retries:** retries of failed operations are new activity instances of the same case and are **included** as ordinary service observations (they are real service events on the machine).

### 1.2 Failure probabilities per activity

- Cross-tabulate instances by (activity, outcome) → per-activity failure count and rate, plus the status-code split (418 vs 401).
- With only 5 failures in 379 instances, per-activity rates are small-sample estimates: report each with a confidence interval (e.g., Wilson) and a pooled overall rate (5/379 ≈ 1.3%) as the fallback.
- **Modelling recommendation to produce:** per-activity failure probability where the activity has ≥1 observed failure (with the small-sample caveat), otherwise 0 with the pooled rate noted as a lower-bound alternative. Failure is a per-operation branch (operation fails → case may retry as a new instance or early-exit, per the topology's early-exit model).

### 1.3 Arrival / release process (open, strongly bursty)

Release is **open** (no WIP cap, no completion trigger — verified in topology) but **bursty**: 12 bursts, mean size 3.08 (range 1–9), within-burst IAT mean 1.97 s (median 1.08 s), inter-burst gap mean 418.8 s (median 416.8 s, min 33.3 s, max 989.3 s). The mixed mean IAT (129.3 s) must **not** be used.

Extract, from case release times (first `scheduled` row per case, relative to t0):

1. **Burst segmentation** — re-derive bursts with an explicit threshold: a gap > 30 s starts a new burst (threshold sits far above the within-burst IAT and below the smallest observed gap of 33.3 s; two-regime separation ratio ≈ 212, so the segmentation is robust to the exact threshold).
2. **Burst size distribution** — 12 observations (9,1,5,5,2,2,2,1,1,5,1,3): empirical frequencies + candidate discrete fit (e.g., geometric/negative-binomial or empirical mass function; with n=12 the empirical mass function is the safe default).
3. **Inter-burst gap IAT distribution** — 12 observations: fit continuous candidates (exponential, lognormal, gamma, uniform) with goodness-of-fit; report the best fit with the small-sample caveat.
4. **Within-burst IAT distribution** — all inter-arrival times inside bursts (≈ 25 observations): fit continuous candidates; these are short (mean 1.97 s) and likely near-constant — a constant/mean or narrow distribution may be the best model.
5. **First release offset** — time from t0 to the first case release (log starts at 18:48:23; first release may be at t0 or shortly after).

### 1.4 Quantity / quality statistics (limited scope)

- **Quantity:** the `parameters` column (dict string) contains a quantity field alongside machine parameters (positions, slot, burn size/thickness). **Check its semantics first:** if it is a per-case batch quantity that varies across cases/variants, extract per-variant quantity statistics (mean, range) for the arrival model; if it is a constant or a machine setting (e.g., number of features to burn), document that and **skip** — it is not a simulation parameter.
- **Quality:** no defect/quality/rework columns exist in the log (the only outcome signal is `lifecycle:state` success/failure, already covered in 1.2). **Skip quality extraction** — documented, not an oversight.

### 1.5 Distribution review (always)

- Fit candidate distributions to every extracted parameter: per-activity service times (successes), burst size, gap IAT, within-burst IAT.
- Candidate families: exponential, lognormal, gamma, uniform, constant (mean); discrete: empirical mass function, geometric.
- **Small-sample handling:** several activities have n < 10 (e.g., dm/cylindrical_drill, pm/punch_ribbing, ov/temper). For n < 10, do not over-trust parametric fits: report the empirical distribution, the best-fit parametric candidate, and the `planned_operation_time`-based fallback; recommend the constant (mean) or empirical model where fits are not distinguishable.
- Goodness-of-fit: KS/chi-square where n permits; otherwise report descriptive statistics (mean, median, p10/p90, CV) and let the constant/empirical model stand.
- Deliverable: one recommended distribution per parameter (activity service time, burst size, gap IAT, within-burst IAT) with parameters, fit statistic, and confidence note.

---

## 2. Grouping Strategy, Exclusions, Skips

| Item | Decision | Why |
|---|---|---|
| Service-time grouping | Per activity; per activity × resource only for the 7 two-machine activities | Topology shows the same activity on floor-1 and floor-2 machines; pooling tested, not assumed |
| Failed instances (n=5) | Excluded from service-time fitting; kept for failure rates + descriptive durations | Too few to fit; failure branch modelled separately |
| Censored cases | **None to exclude** — 0 left-censored, 0 right-censored; `excluded_from_estimation` is empty | All 37 cases fully observed in-window |
| Early-exit cases (24/37) | **Included** in service-time and failure extraction (their completed steps are valid service observations); excluded from routing/variant-mix (already handled in topology phase) | Early exits are abandonment, not truncation |
| Retries | Included as normal instances | They are new, real activity instances |
| `planned_operation_time` | Not fitted; used only as reference/fallback | Nominal planning data, not observed behaviour |
| `complete_service_time` | Not used | Includes queueing; waiting is emergent in the simulation |
| Waiting times | Not extracted as parameters | Emergent from resource contention + the hbw priority queue already in the spec |
| Quality statistics | Skipped | No quality/defect columns exist |
| Quantity statistics | Conditional on `parameters` semantics check | Only if it is a varying per-case batch quantity |

---

## 3. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason / Focus |
|---|---|---|
| **durations-processing-times-agent** | **Yes** | Core extraction: per-activity service times (successes, `operation_end_time` − start-row timestamp); per activity × resource for the 7 two-machine activities with pool-vs-separate test; descriptive failure durations (n=5, by status code); per-activity failure counts/rates with CIs + pooled fallback; observed-vs-`planned_operation_time` reference check per activity |
| **inter-arrival-times-agent** | **Yes** | Release process: case release times (first `scheduled` per case); burst segmentation (gap > 30 s threshold); burst size distribution (n=12, empirical mass function default); inter-burst gap IAT distribution (n=12); within-burst IAT distribution; first-release offset. Must model the two-regime burst/gap process, not the mixed mean IAT |
| **quantities-quality-agent** | **Yes (limited)** | Parse `parameters` dict; determine whether the quantity field is a varying per-case batch quantity (→ extract per-variant stats) or a machine setting (→ document and skip). Quality: no defect columns exist → skip, documented |
| **distribution-fitting-agent** | **Yes** | Fit + select distributions for: per-activity service times (successes), burst size, gap IAT, within-burst IAT; small-sample protocol (n<10 → empirical/constant + planned-time fallback); deliver one recommended distribution per parameter with fit statistics and confidence notes |

**Execution order:** durations and inter-arrival agents run in parallel (independent data); quantities-quality check runs in parallel (independent); distribution-fitting runs last, consuming the raw samples from the first three.

---

## 4. Assumptions (documented, autonomous mode)

1. Service time is taken from the `start` row only (`operation_end_time` − `time:timestamp`), per the verified schema; `operation_end_time` on `complete` rows is not used.
2. Burst segmentation threshold = 30 s (within-burst IAT max ≪ 30 s ≪ observed gap min 33.3 s); segmentation is insensitive to the exact value given the 212× regime separation.
3. Failed operations are modelled as a short/zero-duration failure branch; their 5 observed durations are reported but not fitted.
4. Per-activity failure probabilities below the pooled rate (5/379) are reported as 0 with the pooled rate noted as a lower-bound alternative (small-sample honesty).
5. Where an activity has n < 10 service observations, the recommended model is the empirical distribution or constant (mean), with `planned_operation_time` as a documented fallback — no parametric fit is forced.
6. Quantity extraction is conditional on the `parameters` semantics check; if quantity is constant or a machine setting, no quantity parameter enters the simulation.
7. No cases are excluded from estimation (no censoring); early-exit cases contribute their completed steps to all service/failure extractions.
