# Extraction Plan Report — fischertechnik_lab_C (run: lumpy-realistic-spider)

**Basis.** Cleaned log: 1137 rows, 379 activity instances (374 success / 5 failure), 37 cases,
21 activities, 15 resources; window ≈ 5461.5 s; no window-edge censoring (0 right-, 0 left-censored,
0 initial WIP). Service time = `start` row timestamp → `complete` row timestamp (equivalently
`complete_service_time`).

## 1. Extraction items

### 1.1 Service times (per activity)
- **Scope:** all 21 activities, fitted from the 374 successful instances.
- **Grouping strategy:** per activity. Per activity × resource **only for
  `/vgr/pick_up_and_transport`** (split vgr_1 vs vgr_2 — distinct roles: vgr_2 = first pick-up,
  vgr_1 = subsequent pick-ups; all 3 vgr failures occurred on vgr_1). All other activities are
  pooled per activity: hbw_1/hbw_2, pm_1, hw_1, dm_2 are 1:1 with their activities, and the
  topology shows no resource-specific behaviour for the ov/mm/wt/sm line pairs.
- **`/ov/burn`:** fit to observed durations (actual mean ≈ 31 s), **not** `planned_operation_time`
  (222 s) — the twin models actual behaviour.
- **Exclusions:** the 5 failed instances (used only for failure probabilities, §1.3) and the
  0.03 s `/hbw/unload` outlier (data error).

### 1.2 Arrival process (single global stream)
- **Scope:** one global order stream into hbw — the 37 case start times (first `/hbw/unload` per
  case). Variants are interleaved draws split by the spec's variant proportions; no per-variant
  arrival process.
- **Structure:** burst/gap process (12 bursts), not the mixed mean IAT (129.3 s). Fit three
  components:
  1. inter-burst gap distribution (11 gaps; mean 418.8 s, median 416.8 s),
  2. intra-burst spacing distribution (25 spacings; mean 1.97 s, median 1.08 s),
  3. burst size distribution (12 bursts; mean 3.08, max 9).

### 1.3 Probabilities (direct proportion estimates, reviewed by distribution agent)
| Quantity | Estimate | Basis |
|---|---|---|
| Failure `/hbw/unload` (scrap) | 2/37 ≈ 0.054 | 2 failed instances (hbw_2, HTTP 401) |
| Failure `/vgr/pick_up_and_transport` (scrap) | 3/104 ≈ 0.029 | 3 failed instances (all vgr_1, HTTP 418); modelled per-activity per context |
| WF_104 rework branch after `/hw/human_review` | from observed WF_104 cases entering the rework loop | small sample: 3 cases, 0 complete — flagged |
| WF_1106 drill branch | p(`/dm/drill`) ≈ 4/6 ≈ 0.667 | 4 drill vs 2 cylindrical_drill at the branch position |

### 1.4 Quantities / quality
- **Skipped:** no quantity or quality columns exist in the log (`parameters` is context only:
  slot, use_nfc). Nothing to extract.

## 2. Exclusions summary
- 5 failed instances → excluded from duration fitting; used only for failure probabilities.
- 0.03 s `/hbw/unload` instance → excluded from fitting (data error).
- 19 success-terminated interior-incomplete cases → excluded from routing/step-presence
  (already encoded in spec); their completed activity durations **are** used for service-time
  fitting.
- No censored cases to exclude (no window-edge truncation).

## 3. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| durations-processing-times-agent | **Yes** | Start/end exist for all instances; per-activity service times for 21 activities with `/vgr/pick_up_and_transport` split by resource (vgr_1/vgr_2); excludes 5 failures + 0.03 s outlier; `/ov/burn` from observed mean (~31 s), not planned 222 s. |
| inter-arrival-times-agent | **Yes** | Single global burst/gap arrival process: fit inter-burst gap, intra-burst spacing, and burst size from the 37 case start times (12 bursts). |
| quantities-quality-agent | **No** | No quantity or quality columns in the log; nothing to extract. |
| distribution-fitting-agent | **Yes** | Review all fitted distributions (21+ service-time distributions, 3 arrival components) and validate the small-count proportion estimates (failure 2/37 & 3/104, WF_104 rework, WF_1106 drill branch) with confidence intervals. |

## 4. Notes
- WF_104 rework probability rests on 3 partial cases (0 complete) — small-sample estimate,
  flagged for review.
- Failure probabilities are small-count binomial estimates; report with confidence intervals.
- Waiting times (e.g. `/hbw/unload` mean 465 s) are queueing effects of the priority/FIFO
  disciplines already in the spec — no separate extraction needed.
