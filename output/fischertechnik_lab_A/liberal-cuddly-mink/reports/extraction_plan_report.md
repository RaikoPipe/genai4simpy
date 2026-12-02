# Extraction Plan Report — fischertechnik_lab_A

Run dir: `/beegfs2/scratch/rreider/genai4simpy/output/fischertechnik_lab_A/liberal-cuddly-mink`
Status: **CONFIRMED** (user-confirmed; all open questions resolved — see §6).

## 1. Inputs

- Cleaned log: `work_files/eventlog_cleaned.parquet` — 576 rows, 192 activity instances, 18 cases, 20 activities, 15 resources.
- Window: 2021-07-06 15:08:27.91 → 16:01:31.12 UTC (T = 3183.2 s).
- Duration rule: `actual_duration = operation_end_time − time:timestamp` of the `start` row. `complete_service_time` (includes queueing) and `planned_operation_time` are reference-only and never used for fitting.
- Outcomes: 184 successful completions, 8 failed attempts (7× HTTP 418 precondition, 1× HTTP 401 auth), all on `complete` rows.

## 2. Extraction Items

### 2.1 Service times — per activity

- **Grouping:** per activity (20 groups). No activity × resource split: the only activity executed on two resources of the same class is `/vgr/pick_up_and_transport` (vgr_1 / vgr_2), and the topology shows that split is role-based routing (vgr_2 = first transport of each case, vgr_1 = subsequent transports), not resource-specific duration behaviour. All other activities map 1:1 to a single resource.
- **Sample:** the 184 successful completions (192 instances − 8 failed attempts).
- **Excluded from fitting:** the 8 failed attempts — their durations are retry attempts, not completed service.
- **Censored cases:** the 12 interior-incomplete and 3 right-censored cases are **included** — every one of their observed instances has a complete start→end pair (0 missing end times). Censoring affects case-level routing/flow (the 4 named cases remain excluded from routing inference only), not activity-level durations.

### 2.2 Failure rates — per activity

- Computed from the 8 failed attempts as failures / attempts per activity.
- HTTP 418 and HTTP 401 are treated as **one unified retry mechanism** (retryable, no case lost): a single per-activity failure probability drives a retry loop in the model; no separate failure classes.

### 2.3 Arrival process — two-phase (initial burst phase → steady-state arrivals)

All 18 case releases are observed. The release process is open and bursty (no completion-triggered release, no WIP cap). It is modelled in two phases:

- **Phase 1 — initial burst phase (sub-burst structure, not a single burst):** the initial phase is a sequence of **7 sub-bursts** (mean size 2.57), not one collapsed burst of 8. Extract:
  1. **Burst size** distribution (cases per sub-burst; observed mean 2.57),
  2. **Inter-burst gaps** (time between sub-bursts; observed mean 377.5 s, median 299.4 s),
  3. **Intra-burst inter-arrival times** (within a sub-burst; observed mean 1.59 s).
- **Phase 2 — steady-state arrivals:** inter-arrival times of releases after the initial burst phase ends; extract and fit as a separate sample (do not mix with Phase 1 IATs — the mixed mean IAT of 134.2 s is not a usable parameter).

### 2.4 Quantities

- `quantity` column (parsed from `parameters.parameter_quantity`): 33 non-null observations, values 4–10. Extract the quantity distribution (per activity where the parameter is populated).
- `workpiece_size` (57 non-null, mixed categorical/numeric encodings) is kept in the data as a potential covariate for burn-related durations, but no separate extraction is planned.

### 2.5 Skipped (and why)

- **Quality:** no quality/defect/scrap columns exist in the log → nothing to extract.
- **Waiting times:** not extracted as parameters — they emerge in the simulation from queueing plus the already-specified control policies (hbw priority order, vgr FIFO).
- **`complete_service_time`, `planned_operation_time`:** reference only (see §1).
- **Early-exit probabilities:** none modelled — interior-incomplete cases are time-window truncation per the confirmed context-file interpretation.

## 3. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| durations-processing-times-agent | **Yes** | Start/end exist for all 192 instances; 20 activities need service-time distributions (184 successful completions after excluding the 8 failed attempts). |
| inter-arrival-times-agent | **Yes** | 18 observed releases with a two-phase bursty structure; must extract burst size, inter-burst gaps, intra-burst IATs (Phase 1) and steady-state IATs (Phase 2) separately. |
| quantities-quality-agent | **Yes — quantities only** | `quantity` column exists (33 obs, 4–10) and needs a distribution; no quality/defect columns exist, so the quality half is skipped. |
| distribution-fitting-agent | **Yes** | Fits distributions for all extracted samples: per-activity service times, burst size, inter-burst gaps, intra-burst IATs, steady-state IATs, quantity, and per-activity failure rates. |

## 4. Distribution Fitting Scope

| Sample | Grouping | n (approx.) |
|---|---|---|
| Service times | per activity (20 groups) | 184 total |
| Per-activity failure rates | per activity (failed activities only) | 8 failures |
| Burst size | Phase 1 sub-bursts | 7 |
| Inter-burst gaps | Phase 1 | 6 |
| Intra-burst IATs | Phase 1 | 11 |
| Steady-state IATs | Phase 2 | remainder of 17 release IATs |
| Quantity | per activity where populated | 33 |

Small-sample groups (e.g., 6 gap observations) should be fitted with caution — prefer simple families and report fit diagnostics.

## 5. Confirmed Decisions (user answers, Phase 3 follow-up)

1. **Plan confirmed** — this report is the finalized extraction plan.
2. **Failed attempts (8):** excluded from service-time fitting; used only for per-activity failure rates. 418 and 401 are one unified retry mechanism.
3. **Phase 1 (initial burst phase):** captures the sub-burst structure — burst size + inter-burst gaps (7 sub-bursts, mean size 2.57) — rather than collapsing to a single burst of 8. The two-phase framing (initial burst phase → steady-state arrivals) is kept.
