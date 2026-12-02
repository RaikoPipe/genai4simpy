# Extraction Plan — fischertechnik_lab_C (Phase 3)

**Data basis:** `eventlog_cleaned.parquet` — 1137 rows, 379 activity instances (3 lifecycle rows each: scheduled → start → complete), 37 cases, 21 activities, 15 resources (all capacity 1), 9 variants, window t0 = 2021-07-01T18:48:23Z, T = 5461.5 s. Outcomes: 374 success / 5 failure.

**Duration definition (binding):** actual service time = `operation_end_time − time:timestamp` computed on the `start` row of each instance (service start → service end). `complete_service_time` is NOT used (it includes queueing). Waiting time (secondary) = `start − scheduled` timestamps.

---

## 1. Extraction Items

### E1 — Service times per activity (21 activities)
- **Grouping: per activity** (primary). Each activity maps to a fixed resource per variant/track in the spec, so per-activity pooling is the natural unit.
- **Per activity × resource — diagnostic only, for the four paired track classes** (`ov_1/ov_2`, `mm_1/mm_2`, `wt_1/wt_2`, `sm_1/sm_2`): the topology shows a two-track structure but **no evidence of machine-specific duration differences**. The agent should compute per-machine means for these pairs and flag any split with a material difference (e.g., >20% relative); if flagged, re-extract as per activity × resource. Shared/single-instance classes (hbw, vgr, hw, pm, dm) need no split — one machine per class.
- **Exclusions (data errors, not real service times):** the 5 failure instances — 2× `/hbw/unload` (HTTP 401, durations 0.031 s / 0.047 s) and 3× `/vgr/pick_up_and_transport` (HTTP 418, near-zero). These are precondition-failure stubs, not processing.
- **No censored-case exclusions:** `detect_censoring` = 0 left- and 0 right-censored cases; all 24 incomplete interior cases are real early exits, and their *completed* activities are genuine service times → **included**.
- **Special notes for the agent:**
  - `/ov/burn`: use the **actual observed mean (~31 s)**, not the planned 222 s (digital twin of actual behavior; planned value is context only).
  - `/hw/human_review`: human-dependent, 0–185 s, high variance — expect a wide/heavy-tailed distribution; do not force a narrow fit.
  - Small-sample activities (n < ~5, e.g. `/dm/cylindrical_drill`, `/pm/punch_ribbing`, `/pm/punch_recesses`, `/dm/lower`, `/pm/punch_gill`): report n per activity and use robust fits with wide confidence intervals; do not over-parameterize.

### E2 — Arrival process (single global stream into hbw)
- One order stream into hbw (first activity `/hbw/unload`); the 9 variants are interleaved draws from it — **no per-variant arrival processes**.
- Extract the 37 release timestamps (`scheduled` rows of `/hbw/unload`), decompose into the observed **12 bursts** (mean size 3.08), and extract three sample sets:
  1. **Gap IAT** (between bursts; mean ~418.8 s) — the primary process to fit;
  2. **Burst IAT** (within bursts; mean ~1.97 s);
  3. **Burst size** (values 1–9).
- Fit the gap process, **not** the mixed mean IAT (129 s).

### E3 — Waiting times (secondary, for model calibration)
- Extract `scheduled → start` waiting times per activity × resource class.
- Rationale: topology shows mean wait 53.3 s overall, 52% "extraneous" (resource idle while waiting — hand-off/transport/release delays), hbw mean wait 177.9 s. Since E1 service times exclude these delays, the modeler needs the wait distribution to decide whether to fold them into service times or model them as explicit delays. This is a **diagnostic extraction**, not a spec parameter yet.

### E4 — Quantities / quality — **SKIPPED**
- No quantity/batch-size columns exist in the log (one workpiece per case; quantities are implicitly 1).
- Quality outcomes (5 failures / 374 successes) are already captured in the spec's observed early-exit probabilities; failure causes (HTTP 401/418) were dropped from the cleaned log and are not needed for routing or duration modelling.

### E5 — Distribution review (always)
- Fit candidate distributions to every extracted sample: 21 activity service times, gap IAT, burst IAT, burst size, and (diagnostic) waiting times.
- Report per sample: n, mean, std, skew, best-fit distribution + parameters, goodness-of-fit statistic, and confidence intervals.
- Flag: `/ov/burn` (observed vs planned mismatch), `/hw/human_review` (heavy tail), all n < 5 samples, and any bimodal/multimodal shape (e.g., possible two regimes in transport activities).

---

## 2. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason / What to extract |
|---|---|---|
| **durations-processing-times-agent** | **Yes** | start/end exist for all 379 instances. Extract E1 (per-activity service times, 21 activities; exclude the 5 failure instances; per-machine diagnostic for ov/mm/wt/sm pairs) and E3 (waiting times per activity × resource class). |
| **inter-arrival-times-agent** | **Yes** | Single global bursty arrival into hbw (confirmed). Extract E2: 37 release timestamps, burst decomposition (12 bursts), gap IAT / burst IAT / burst-size samples. |
| **quantities-quality-agent** | **No** | No quantity columns in the log; quality outcomes already encoded in spec early-exit probabilities; failure causes excluded from cleaned log and not needed for routing. |
| **distribution-fitting-agent** | **Yes** | Always. Fit distributions for E1, E2, E3 samples (E5); flag `/ov/burn`, `/hw/human_review`, and all small-n samples; report fit quality and confidence. |

**Execution order:** durations + inter-arrival agents in parallel (independent) → distribution-fitting agent on their combined output.

---

## 3. Risks / Open Items
- Small samples: 379 instances over 21 activities and 37 arrivals — several fits will be low-confidence; the distribution agent must report n and CI for every fit.
- Extraneous waits (E3) may need to become explicit model delays — decision deferred to the modelling phase pending the wait-time diagnostics.
- If the ov/mm/wt/sm per-machine diagnostic shows material machine-specific differences, E1 must be re-run per activity × resource for those classes.
