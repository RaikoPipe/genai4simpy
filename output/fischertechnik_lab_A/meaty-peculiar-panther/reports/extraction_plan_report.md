# Extraction Plan — Fischertechnik Lab A (Phase 3)

**Data basis:** `eventlog_cleaned.parquet` — 576 rows = 192 activity instances × 3 lifecycle transitions; 18 cases; 20 activities; 15 resources; window 2021-07-06 15:08:27.91 → 16:01:31.12 UTC (T ≈ 3183.2 s).
**Duration rule (binding):** `actual_duration = operation_end_time − time:timestamp` on the `start` row only. `complete_service_time` is never used (includes queueing).
**Attempt semantics (binding):** one `event_id` = one attempt; the `complete` row is terminal; a retry is a new `event_id` repeating the same process.

---

## 1. Extraction Items

### E1 — Service (processing) times per activity
- **Sample:** all 192 instances have start/end (`end_missing = 0`). Use **successful attempts only (184)** for duration samples; the 8 failed attempts (5× `/vgr/pick_up_and_transport` @ vgr_1, 2× `/hbw/store_empty_bucket` @ hbw_2, 1× `/hbw/unload` @ hbw_2; HTTP 418/401) are precondition failures and are excluded from duration samples (see Q1).
- **Grouping strategy:** one sample **per activity**, pooling the two identical-hardware machines of a pair (line 1 + line 2) wherever the same activity runs on both. **Never pool across different activities.** The topology shows no resource-specific duration behaviour beyond the VGR role split, which is explicitly pooled (below).
  - Pooled pairs: `/vgr/pick_up_and_transport` (vgr_1+vgr_2), `/ov/burn` (ov_1+ov_2), `/ov/temper` (ov_1+ov_2), `/wt/pick_up_and_transport` (wt_1+wt_2), `/mm/mill`, `/mm/deburr`, `/mm/drill` (mm_1+mm_2), `/sm/sort`, `/sm/transport` (sm_1+sm_2).
  - Single-resource activities (no pooling possible): `/hbw/unload` (hbw_2), `/hbw/store_empty_bucket` (hbw_2), `/hbw/get_empty_bucket` (hbw_1), `/hbw/store` (hbw_1), `/mm/transport_from_to` (mm_2), `/pm/punch_recesses`, `/pm/punch_gill`, `/pm/punch_ribbing` (pm_1), `/dm/lower`, `/dm/cylindrical_drill` (dm_2), `/hw/human_review` (hw_1).
- **VGR (binding):** a **single transport-time distribution** pooling vgr_1 and vgr_2 (identical hardware); **flag for revisit at the modeling stage** (vgr_2 = first transport of each case, vgr_1 = all subsequent).
- **Context-dependent parameter `workpiece_size` (binding):**
  - At `/ov/burn`: categorical (`regular/middle/large/maxi`) and **deterministic per variant** → extract the variant→size mapping (no distribution).
  - At drill steps (`/mm/drill`, `/dm/lower`, `/dm/cylindrical_drill`): numeric diameter (30/40/50/60) → check whether duration depends on it; if the per-value sample is too sparse to separate, pool and note it.
- **Sparsity handling:** several activities have n ≈ 2–4 (e.g. `/pm/punch_gill`, `/mm/transport_from_to`, `/dm/cylindrical_drill`, `/ov/temper`). Machine-pair pooling is the only permitted pooling; for n < 5 the distribution-fitting agent falls back to a deterministic mean (or conservative distribution) and flags the estimate.
- **Censoring:** the 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are **retained** for service-time estimation (binding context: excluded from routing inference only). All their in-window instances have complete start/end rows.

### E2 — Arrival process (two-phase, binding)
- **Sample:** case arrival = `scheduled` time of the case's first `/hbw/unload`; 18 cases.
- **Phase 1 — initial burst:** the first 8 cases arrive near-simultaneously (burst IAT mean ≈ 1.6 s). Extract the burst spread (max − min of the 8 arrival times) to parameterize the near-simultaneous release (e.g., near-zero IAT or a small spread distribution).
- **Phase 2 — steady state:** the remaining 10 cases → 9 inter-arrival times (gap IAT mean ≈ 377 s). Extract and fit a distribution.
- **Variant mix:** uniform 1/9 per variant (18 cases, exactly 2 per variant) — already in the spec; no separate extraction needed.

### E3 — Quantities / parameters (columns exist; no quality columns)
- **`quantity`** (4/6/8/10, drill/punch activities, 33/576 rows): extract per-activity value distribution; check duration dependence (e.g., drill/punch time vs. hole count). Pool across the machine pair where applicable; if too sparse to separate values, pool and note.
- **`workpiece_size`**: handled per E1 (categorical-deterministic at burn; numeric at drills).
- **Quality:** no defect/rework/scrap columns exist in the log → **no quality extraction**.
- **Skipped parameters (not stochastic model inputs):** `hbw_slot`, `use_nfc`, `start_position`, `end_position` (deterministic routing/position data); `sorting_machine_ejection_position` (already specified as stochastic uniform over {1,2,3} — no extraction); `temper_intensity`, `burn_workpiece_thickness` (recorded for reference; check duration dependence only if sample allows, otherwise note as unmodeled context).

### E4 — Failure rates and retry delay (unified mechanism, binding)
- **Per-activity failure rate:** failures / attempts per activity, treating 418 and 401 as a **single unified retry mechanism**:
  - `/vgr/pick_up_and_transport`: 5 failures (on vgr_1)
  - `/hbw/store_empty_bucket`: 2 failures (on hbw_2)
  - `/hbw/unload`: 1 failure (on hbw_2)
  - all other activities: 0 observed failures (rate 0; keep a small default or 0 at modeling stage).
- **Retry delay:** for each of the 8 failed attempts, extract `scheduled(retry attempt) − complete(failed attempt)`. Because the mechanism is unified, pool the 8 observations into one retry-delay estimate (fallback: deterministic mean).

### E5 — Distribution review (always)
Fit/review distributions for every extracted sample: 20 per-activity processing-time samples, steady-state IAT sample (n=9), burst spread, retry delay (n=8). Report fit statistics and flag sparse samples (n < 5) for deterministic fallback.

---

## 2. Agent Deployment Recommendation

| Sub-Agent | Deploy? | Reason |
|---|---|---|
| `durations-processing-times-agent` | **Yes** | Start/end exist for all 192 instances. Extract per-activity processing times with machine-pair pooling (never across activities), VGR pooled into one distribution (flagged), failed attempts excluded from duration samples, `workpiece_size` branched by activity (categorical at burn, numeric at drills). |
| `inter-arrival-times-agent` | **Yes** | 18 case arrivals. Two-phase extraction: initial near-simultaneous burst (first 8 cases, extract spread) + steady-state IATs (10 cases, 9 gaps) for distribution fitting. |
| `quantities-quality-agent` | **Yes (limited scope)** | `quantity` and `workpiece_size` columns exist → extract per-activity parameter distributions and check duration dependence. No quality/defect columns exist → no quality extraction. Burn size is deterministic per variant (mapping only). |
| `distribution-fitting-agent` | **Yes** | Fit/review all extracted samples (20 processing-time samples, steady-state IATs, burst spread, retry delay); enforce deterministic fallback + flags for sparse samples (n < 5). |

---

## 3. Exclusions and Skips (summary)

| Item | Decision | Why |
|---|---|---|
| 8 failed attempts (418/401) | Excluded from duration samples; used for failure rates + retry delay | Precondition failures likely truncate execution; binding context treats them as a retry mechanism — the successful re-attempt represents the process. |
| 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) | **Retained** for service-time and arrival estimation | Binding context: excluded from routing inference only. |
| `complete_service_time` | Not used for durations | Spans scheduled→complete, includes queueing delay. |
| Quality/defect extraction | Skipped | No such columns in the log. |
| `sorting_machine_ejection_position` | Skipped | Already specified stochastic uniform {1,2,3}. |
| `hbw_slot`, `use_nfc`, `start/end_position` | Skipped | Deterministic routing/position data, not stochastic parameters. |
| Cross-activity pooling | Forbidden | Binding context: pool only machine pairs performing the same activity. |

---

## 4. QUESTIONS FOR USER

*(Autonomous mode — each answered from data evidence / binding context; logged for review.)*

1. **Should the 8 failed attempts be included in processing-time samples?**
   → **No.** They are precondition failures (418/401) that likely end execution early, so their durations are not representative of the full service. They are used only for per-activity failure rates and the retry-delay estimate. The successful re-attempt (new `event_id`) represents the process.

2. **Are the 4 incomplete cases excluded from service-time/arrival estimation?**
   → **No — retained.** Binding context (topology report): excluded from routing inference only; all their in-window instances have complete start/end rows (`end_missing = 0`).

3. **Should VGR transport times be split by vgr_1 vs vgr_2 (first vs subsequent transport)?**
   → **No — pooled into a single distribution** per the binding context (identical hardware), with an explicit flag to revisit at the modeling stage.

4. **Should the retry delay be estimated per activity or pooled?**
   → **Pooled** across the 8 failures, since 418 and 401 are one unified retry mechanism (binding context). Only 8 observations total; fallback to a deterministic mean if fitting is poor.

5. **Does `quantity` (4/6/8/10) or drill diameter (30/40/50/60) drive processing time?**
   → **Check per activity during extraction.** If the per-value sample is too sparse to separate (likely, given 33/576 and 57/576 populated rows), pool within the activity and note the unverified dependence.

6. **Is `burn_workpiece_size` at `/ov/burn` stochastic?**
   → **No — deterministic per variant** (binding context). Extract the variant→size mapping (regular/middle/large/maxi) as a lookup, no distribution.
