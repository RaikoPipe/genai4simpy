# Extraction Plan Report — fischertechnik_lab_C (run: sturdy-friendly-marten)

## 1. Data Basis

- 379 activity instances, 37 cases, 21 activities, 15 resources, 9 process-model variants; window 2021-07-01 18:48:23 → 20:19:24 UTC (≈ 5,461.5 s).
- Lifecycle layout `scheduled → start → complete`; service duration = start timestamp → `operation_end_time`. All 379 instances have a complete start/end pair (0 missing, 0 negative; mean ≈ 31.2 s, max ≈ 185.1 s).
- **No window-edge censoring** (0 right-censored, 0 left-censored, initial WIP 0) → no censored cases to exclude.
- 24 early exits (5 failure-ending scrap, 19 success-ending abandonment); every instance in them is complete, so they are usable for service-time estimation.
- 5 failed instances: 3× `/vgr/pick_up_and_transport` (vgr_1), 2× `/hbw/unload` (hbw_2).

## 2. Service-Time Extraction

- **Grouping: per activity** (21 activities), from start→end timestamps.
- **Exception — per activity × resource:** `/vgr/pick_up_and_transport` is split into **vgr_1** (main/outfeed transport, 68 instances) and **vgr_2** (infeed transport, 36 instances). The topology shows these are different physical operations (different roles and travel), so pooling would mix two populations. All other multi-resource activities (`/ov/burn`, `/mm/*`, `/wt/*`, `/sm/*`) run the same operation on paired per-track machines with no evidence of resource-specific behaviour → pooled per activity. No split needed for `hbw`: no activity runs on both hbw_1 and hbw_2 (infeed vs outfeed activities are already distinct).
- **Populations:** service-time distributions fitted from **successful** instances; **failure probabilities** estimated per activity from all instances (5 failures).
- **Exclusions:** the 0.03 s `/hbw/unload` instance is a data error → excluded from duration fitting, retained in the failure count (the failure event itself is real).
- **`/ov/burn`:** fit to **observed** durations (mean ≈ 31 s), not the planned 222 s — `planned_operation_time` is a target, and the twin must reflect actual behaviour.
- Waiting times (scheduled→start) are queueing/hand-off delay, not service time — excluded from service distributions.

## 3. Arrival-Process Extraction

- **Single global arrival process**: one order stream into hbw — 37 case releases (first `/hbw/unload` per case). **Do not split by variant**: the 9 process models are interleaved draws from one stream; after arrival, cases are split by process-model proportions (WF_101 0.108, WF_102 0.135, WF_103 0.135, WF_104 0.081, WF_105 0.108, WF_108 0.081, WF_109 0.081, WF_1106 0.162, WF_1107 0.108).
- **Structure:** open, bursty releases — 12 bursts (mean size ≈ 3.1, within-burst IAT ≈ 2 s) separated by gaps (≈ 419 s). Fit a **two-regime process** (burst size + gap IAT + within-burst IAT), not a single mixed IAT.
- No WIP cap and no completion-triggered release detected.

## 4. Quantities & Quality

- **Quantities: skip.** No quantity columns exist in the log; each case is a single workpiece — no quantity statistics to extract.
- **Quality: one quality column** — `human_workstation_green_button_pressed` (17 `/hw/human_review` instances; 1.0 = accept). Extract the review pass rate and cross-check against observed rework loops; use it to calibrate the **WF_104 rework branch probability** (probabilistic branch after human review).

## 5. Distribution Review (final step)

- Runs **last**, after all other extractions: 22 service-time distributions (21 activities + vgr_1/vgr_2 split), 3 arrival components (burst size, gap IAT, within-burst IAT); failure probabilities and the review pass rate are point estimates.
- Small samples (many activities have n < 20) → conservative families (constant/mean, exponential, lognormal, gamma); no overfitting; report fit diagnostics and flag any distribution that cannot be supported by its sample.

## 6. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| durations-processing-times-agent | **Yes** | Start/end exist for all 379 instances. Per-activity service times (with the vgr_1/vgr_2 split for `/vgr/pick_up_and_transport`) + per-activity failure probabilities (5 failures). Excludes the 0.03 s `/hbw/unload` outlier from duration fitting; uses observed (not planned) `/ov/burn` times. |
| inter-arrival-times-agent | **Yes** | 37 case releases. Single global burst/gap arrival process (no per-variant split); also verifies the variant-mix proportions used for the post-arrival split. |
| quantities-quality-agent | **Yes (narrow scope)** | No quantity columns → quantity statistics skipped. Extracts the human-review pass rate from the green-button flag (17 instances) to calibrate the WF_104 rework branch. |
| distribution-fitting-agent | **Yes (runs last)** | Reviews/finalises all distributions; conservative fitting given small per-activity samples; may pool vgr_1/vgr_2 if the two samples prove statistically indistinguishable. |

## 7. Assumptions & Notes

1. The 0.03 s `/hbw/unload` instance is excluded from duration fitting as a data error but kept in the failure count.
2. Early-exit cases (5 scrap + 19 abandonment) are not censored — all their instances have complete start/end and are used for service-time estimation (consistent with the topology finding that arrival/service-time estimation may use all cases).
3. The vgr_1/vgr_2 split is the only activity × resource split, justified by the distinct functional roles in the topology; the distribution-fitting agent may pool them if the samples are indistinguishable.
4. Burst/gap arrival parameters describe this 91-minute window only; stationarity over longer horizons is unverified (carried over from the topology report).
5. The WF_104 rework branch probability is calibrated from human-review outcomes (green-button flag + observed rework loops); no WF_104 case completes within the window, so the loop exit is inferred, not observed end-to-end.
