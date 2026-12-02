# Extraction Plan Report — Fischertechnik Lab B (Phase 3)

**Data basis:** `eventlog_cleaned.parquet` (1383 rows × 12 cols) · 461 activity instances (3 lifecycle rows each) · 38 cases · 20 activities · 15 resources (all capacity 1) · 9 variants. Window 2021-06-30 15:24:34 → 17:03:37 UTC (T ≈ 5943.7 s).

**Authoritative duration semantics:** actual processing time = `operation_end_time − time:timestamp` on the **`start` row only**. `complete_service_time` (scheduled→complete, includes queueing) is **not** a service time. Planned = `planned_operation_time` (parse to seconds).

---

## 1. Extraction decisions

| Question | Decision |
|---|---|
| Service times per activity | **Yes** — start/end exist for all 461 instances. Extract actual **and** planned (separate set). |
| Arrival process | **Yes** — open, bursty release; two-regime (burst + gap). Use **all 38 cases**. |
| Quantities / quality | **No** — no quantity or quality columns in the cleaned log. `parameters` is process configuration, not a qty/quality outcome. Skip. |
| Distribution review | **Yes** — fit processing times, arrivals, failure probabilities, retry delays. |

---

## 2. Agent Deployment Recommendation (Phase 4)

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| **durations-processing-times-agent** | **Yes** | start/end present for all 461 instances. Extract actual processing times (activity–resource level), planned times (separate set), and retry delays. |
| **inter-arrival-times-agent** | **Yes** | Always. Open bursty release (14 bursts, mean size 2.71, burst IAT ≈ 2.44 s, gap IAT ≈ 394.7 s). Use all 38 cases incl. the 3 excluded failure-only cases — arrivals are real system inputs. |
| **quantities-quality-agent** | **No** | No quantity or quality columns exist. `parameters` (positions, slots, burn size/thickness, NFC flag) is process configuration, not a qty/quality outcome. Nothing to extract. |
| **distribution-fitting-agent** | **Yes** | Always. Fit distributions to all extracted samples: processing times, burst size / burst IAT / gap IAT, failure probabilities, retry delays. |

---

## 3. Per-agent extraction spec

### 3.1 durations-processing-times-agent

**Actual processing times**
- Unit: one sample per activity instance = `operation_end_time − time:timestamp` on the `start` row (seconds).
- Grouping: start at **activity × resource** level.
  - **High-volume activities** (e.g. `/vgr/pick_up_and_transport` ≈ 127, `/hbw/*` ≈ 104, `/wt/*`, `/mm/*`, `/sm/*`, `/ov/burn`): test whether duration differs across the resources serving the same activity. **Split only where the difference is real and measurable** (statistically significant *and* practically meaningful effect size); otherwise pool to activity level.
  - **Low-sample combos** (working threshold n < 10, to be confirmed by the agent): **pool within resource class** (merge same-class resources for that activity). If still low, pool to activity level.
- **Exclusions from the success-duration distribution:**
  - All instances of the 3 failure-terminated cases (`WF_102_16`, `WF_102_17`, `WF_104_9`) — truncation artifacts.
  - All 9 failed instances — a failed attempt is not a completed service (it feeds the failure model, not the success-duration distribution).
- **Special:** `/hw/human_review` is gated by `human_workstation_green_button_pressed` (mean 16.7 s vs planned 102 s); extract as a normal activity but flag the gating (flag present on 29 of 30 instances).

**Planned processing times (separate set)**
- Parse `planned_operation_time` to seconds; extract per activity (and per activity–resource where it varies within an activity; 22 unique values across 20 activities).
- Purpose: comparison/validation against actuals (e.g. `/ov/burn` planned 222 s vs mean actual 34.2 s). **Do not** use planned as the service time.

**Retry delays (failure/rework)**
- For each same-resource retry: `delay = (retry instance start time) − (failed instance complete time)`.
- Observed: `/wt/pick_up_and_transport` on `wt_1` (`WF_104_8` ×2, `WF_1107_7` ×1, `WF_109_6` ×1) → ≈ 4 events; also check the 2 `hbw_2` failures in continued cases for same-resource retries.
- Low sample → report mean + distribution fit with a caveat; **do not defer to manual modeling**.

### 3.2 inter-arrival-times-agent
- Arrival time per case = earliest `time:timestamp` in the case (= the `scheduled` row of the first activity `/hbw/unload`).
- Use **all 38 cases**, including the 3 excluded failure-only cases (arrivals are real system inputs).
- Extract:
  - Case arrival timestamps (38).
  - Inter-arrival times between consecutive arrivals (37).
  - Burst structure (14 bursts): **burst sizes** (14 values, mean 2.71), **within-burst IAT** (burst IAT, mean ≈ 2.44 s, cv 0.98), **between-burst IAT** (gap IAT, mean ≈ 394.7 s, cv 0.91).
- Model as a **two-regime** (burst + gap) arrival process, **not** the mixed mean IAT.

### 3.3 quantities-quality-agent
- **Not deployed.** No quantity or quality columns in the cleaned log. `parameters` is process configuration, not a qty/quality outcome. The only outcome signal is `lifecycle:state` (success/failure), handled by failure modeling.

### 3.4 distribution-fitting-agent
Fit and review distributions for:
- **Processing times** — per activity–resource (or pooled per §3.1), on successful instances.
- **Arrivals** — burst size, burst IAT, gap IAT (two-regime).
- **Failure probabilities** — per activity–resource, `P(failure) = failed instances / total instances`. Use **all 9 failures** (kept as real factory behavior) against the **full attempt base** (all 461 instances, including the 3 excluded cases' instances) — dropping failed attempts would bias the rate downward. Pool within resource class for low-sample combos.
- **Retry delays** — from §3.1 (low sample, caveat).
- Report fit statistics + goodness-of-fit; flag poor fits.

---

## 4. Exclusions & pooling (summary)

| Scope | Rule |
|---|---|
| Duration estimation | Exclude 3 failure-terminated cases (`WF_102_16`, `WF_102_17`, `WF_104_9`) **and** all 9 failed instances. |
| Routing / variant mix | Exclude the same 3 cases (already handled in Phase 2). |
| Failure probability | Keep **all 9 failures** + full attempt base (all 461 instances). |
| Arrivals | All 38 cases (no exclusions). |
| Pooling hierarchy | activity × resource → (low sample) activity × resource class → (still low) activity. |

---

## 5. QUESTIONS FOR USER (answered from context / tool evidence)

1. **Do the 3 failure-terminated cases feed the failure-probability estimate, or only routing/variant/duration exclusion?**
   *Chosen answer:* They are excluded from **duration** and **routing/variant** estimation, but their failure events are **kept** in the failure-probability estimate (all 9 failures / full attempt base). Rationale: dropping failed attempts biases the failure rate downward; the case-level exclusion targets routing/variant/duration, not failure counting.

2. **Are failed instances included in the success processing-time distribution?**
   *Chosen answer:* **No.** Fit the success-duration distribution on successful instances only; failed attempts feed the failure model and retry-delay extraction instead.

3. **Which timestamp defines a case arrival for IAT extraction?**
   *Chosen answer:* The earliest `time:timestamp` in the case = the `scheduled` row of the first activity `/hbw/unload` (queue entry / system entry), not the `start` row.

4. **Low-sample pooling threshold for activity–resource duration combos?**
   *Chosen answer:* Working threshold **n < 10** → pool within resource class; the durations agent confirms against actual per-combo counts and may pool to activity level if still low.

5. **Is `parameters` a quantities/quality source?**
   *Chosen answer:* **No** — it is process configuration (positions, slots, burn size/thickness, NFC flag). quantities-quality-agent is not deployed.
