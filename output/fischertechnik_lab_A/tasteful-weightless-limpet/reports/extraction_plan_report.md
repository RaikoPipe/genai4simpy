# Extraction Plan Report — Fischertechnik Lab A (Phase 3)

**Data basis:** `eventlog_cleaned.parquet` — 576 rows = 192 activity instances × 3 lifecycle rows (scheduled/start/complete); 18 cases; 9 variants; 20 activities; 15 machines (9 resource classes); horizon ≈ 3183 s. 184 successful completions, 8 failures (7× HTTP 418 precondition not met, 1× HTTP 401 not authorised); no retries observed.

---

## 1. Extraction Items

### 1.1 Service times (per activity)
- **Source:** service time = `operation_end_time` − `time:timestamp` (on the `start` row). All 192 instances have observed start and end (0 missing end times; durations non-negative, min 0.016 s, max 245.7 s, mean 31.9 s).
- **Grouping:** primary grouping **per activity** (20 activities). **Per activity × resource only as a heterogeneity check**, not by default: the same activity name is executed on different machines across variants (`vgr_1`/`vgr_2`, `mm_1`/`mm_2`, `ov_1`/`ov_2`, `sm_1`/`sm_2`, `wt_1`/`wt_2`, `hbw_1`/`hbw_2`), but the topology shows deterministic per-step resource assignment (100% share) and no evidence of resource-specific duration behaviour. Default = one distribution per activity; split per machine only if the check shows a clear, consistent difference.
- **Inclusion:** all instances with observed start/end, **including** the 3 right-censored cases (WF_104_21, WF_108_18, WF_109_16) and the 12 early-exit cases — their completed operations are genuine observations; censoring affects routing/variant-mix estimation only, not per-instance durations.
- **Failed instances (8):** processing-time distributions estimated from **successful instances only**; failed-instance durations reported separately as diagnostics (precondition failures may be truncated/abnormal).
- **Sanity check:** compare observed durations against the nominal `planned_operation_time` column (24 unique values) as a plausibility check; planned times are **not** used as the distribution.

### 1.2 Failure probabilities (per activity)
- **Source:** `lifecycle:state` + `response_status_code` on `complete` rows. Per-activity failure probability = failures / total instances of that activity.
- **Observed failures:** `/vgr/pick_up_and_transport` 5× (all 418), `/hbw/store_empty_bucket` 2× (418), `/hbw/unload` 1× (401); all other activities 0.
- **Model:** per-activity Bernoulli failure probability with `retry_on_failure = false` (0 retries observed). Post-failure behaviour (skip-and-continue vs. terminate) is already captured in spec `control_policies`; not re-extracted.
- **Small counts:** report with confidence intervals; treat as Bernoulli parameters, not fitted distributions.

### 1.3 Arrival / release process
- **Structure (from topology):** open system, bursty releases — 18 releases in **7 bursts** (sizes 8, 1, 1, 2, 2, 3, 1); no WIP cap; no completion-triggered release (0% within 5 s/30 s).
- **Extract three sub-processes** (do **not** use the mixed mean IAT):
  1. **Gap IAT between bursts:** 6 observations (mean 377.46 s, median 299.4 s).
  2. **Burst size:** 7 observations (mean 2.57).
  3. **Within-burst IAT:** 17 observations (mean 1.59 s, median 0.91 s).
- **Variant mix:** use spec `variants` probabilities (share of 15 non-censored releases); not re-extracted here.
- **Small sample:** conservative fitting (see 1.5); gap process flagged low-confidence (6 obs).

### 1.4 Quantities / quality — **skipped**
- No quantity or quality columns exist in the cleaned log (raw `parameters`/URL quantity field was dropped as redundant in Phase 1; no quality/signal columns present).
- **Assumption:** quantity = 1 workpiece per case (each case is a single workpiece through the lab); no quality modelling.

### 1.5 Distribution review (runs after 1.1–1.3)
- Review all candidate distributions against the data. Given small samples (18 cases, 192 instances, 6–17 arrival observations), prefer simple families (e.g., exponential/lognormal for durations, exponential for gaps, geometric or empirical for burst size) and report fit statistics + confidence intervals.
- Flag every parameter estimated from < 5 observations as low-confidence.

---

## 2. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| **durations-processing-times-agent** | **Yes** | Start/end exist for all 192 instances. Extract per-activity service-time distributions (with per-machine heterogeneity check, split only if justified) and per-activity failure probabilities (8 failures, no retries). |
| **inter-arrival-times-agent** | **Yes** | Open bursty release (7 bursts, no WIP cap, no completion trigger). Extract gap IAT, burst size, and within-burst IAT as a three-part burst/gap process; do not use the mixed mean IAT. |
| **quantities-quality-agent** | **No** | No quantity/quality columns in the cleaned log; quantity = 1 per case assumed, no quality data to extract. |
| **distribution-fitting-agent** | **Yes** (after the two agents above) | Review/finalise all distributions from 1.1–1.3; small-sample-conservative fitting with confidence intervals and low-confidence flags. |

**Execution order:** durations-processing-times-agent and inter-arrival-times-agent (independent, parallel) → distribution-fitting-agent.

---

## 3. Exclusions and Skips

| Item | Decision | Why |
|---|---|---|
| Right-censored cases (WF_104_21, WF_108_18, WF_109_16) | Excluded from routing/variant-mix (already in spec); **included** in service-time estimation | Their completed instances have full start/end; censoring is a case-level routing issue, not a duration issue |
| Early-exit cases (12) | Included in service times; early-exit probabilities **not** re-extracted | Genuine scrap/abandonment (end 175–2590 s before window end); early-exit parameters already in spec `variants` |
| Queueing delays (start − scheduled) | Not extracted as a parameter | Emergent from resource contention in the simulation; topology waiting-time decomposition (hbw bottleneck, mean 289 s, 64% extraneous; vgr 45.6% contention) used only as a validation target |
| Quantities/quality | Skipped | No such columns in the cleaned log (see 1.4) |
| `planned_operation_time` | Sanity check only | Nominal, not observed |
| `complete_service_time` | Not used | Spans scheduled→complete (includes queueing); service time defined as start→end |

---

## 4. Assumptions (autonomous run — no user confirmation available)

1. **Quantity = 1 workpiece per case; no quality modelling** — no quantity/quality columns in the cleaned log; the dropped raw quantity field was redundant with the case identity.
2. **Service-time distributions from successful instances only**; failed-instance durations reported as diagnostics, not mixed into the processing-time distribution.
3. **One distribution per activity by default**; per-machine split only if the heterogeneity check justifies it (topology shows deterministic resource assignment, no resource-specific behaviour).
4. **Arrival process = three-part burst/gap model** (gap IAT, burst size, within-burst IAT); the 6 gap observations are treated as low-confidence and the bursty pattern may be an artefact of the short 53-min window (noted, not resolvable from this data).
5. **Per-activity failure probabilities are Bernoulli parameters** with confidence intervals, not fitted distributions (counts 0–5 per activity).
