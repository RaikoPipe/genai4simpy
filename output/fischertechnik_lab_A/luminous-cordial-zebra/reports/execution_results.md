# Execution Results — fischertechnik_lab_A / luminous-cordial-zebra

Recompile after spec update: placeholder `burn_workpiece_size` attributes replaced with verified values (spec-level only; attributes do NOT affect routing or durations).

## 1. Compile
`compile_spec_to_simulation` → **success**. simulation.py regenerated (2414 lines) from the updated spec, building on the existing run directory.

## 2. Execute (seed 1, `__main__`)
Ran **without errors**. 26 cases, 312 rows. Activity counts:
```
/dm/cylindrical_drill 2   /dm/lower 6   /hbw/get_empty_bucket 21   /hbw/store 13
/hbw/store_empty_bucket 27  /hbw/unload 27  /hw/human_review 19  /mm/deburr 13
/mm/drill 8   /mm/mill 5   /mm/transport_from_to 2   /ov/burn 17   /ov/temper 3
/pm/punch_gill 2   /pm/punch_recesses 1   /pm/punch_ribbing 2   /sm/sort 11
/sm/transport 13   /vgr/pick_up_and_transport 97   /wt/pick_up_and_transport 23
```
(Contract test additionally ran seeds 1,1,2; behavioural check ran 30 seeds; metamorphic ran 10 replications — all error-free.)

## 3. Contract test (OUTPUT CONTRACT v2)
**PASS — 25/25 checks, 0 failed, 0 warnings.**
- importable without side effects; required symbols present (run_single_replication, RESOURCE_CAPACITIES, SIMULATION_TIME, ARRIVAL_RATE_SCALE, FAILURES_ENABLED)
- event-log columns intact (9 columns, **unchanged**)
- reproducibility per seed (1,1,2); resources in RESOURCE_CAPACITIES; activity/variant vocabulary + capacities match spec
- no hard-coded observed case ids, no file I/O, knobs read at call time

## 4. Behavioural check (30 replications)
Verdict: **FAIL** (rule: PASS if all |bias| ≤ 20% on headline KPIs).
Headline KPI biases:
- completed_cases: sim 14.5 vs obs 3 (+382%)
- flow_time_completed_s: sim 1332 vs obs 656 (+103%)
- time_in_system_all_s: sim 1088 vs obs 660 (+65%)
- overlapping_steps_per_case: sim 0.826 vs obs 1.667 (−50%)

These are **PRE-EXISTING, documented gaps** (no-early-exit decision + two-phase arrival process + vgr queueing), **NOT caused by this spec-level attribute change** — the attributes carry `affects_routing_or_duration=false` and are not sampled by the engine.

## 5. Metamorphic tests (10 replications)
**PASS — MR1..MR4 all pass** (capacity↑, arrival-scale↑, failures-off, horizon×2 all behave correctly).

## Attribute verification (the point of this recompile)
The three updated `burn_workpiece_size` attribute blocks are correctly embedded in the SPEC JSON within simulation.py (the same location the previous version carried them; event-log columns unchanged per contract):
- **/ov/burn**: categorical, `deterministic_per_variant=true`, per_variant {WF_101:regular, WF_102:middle, WF_103:large, WF_104:maxi, WF_105:regular, WF_108:maxi, WF_109:regular, WF_1106:middle, WF_1107:large} ✓
- **/mm/drill**: empirical [30,30,30,40] (mean 32.5, std 5.0, n=4) ✓
- **/dm/cylindrical_drill**: empirical [50,60] (mean 55.0, std 7.07, n=2) ✓

Assumptions section updated: RESOLVED entry supersedes PLACEHOLDER; parameter_quantity {4,6,8,10} and parameter_burn_workpiece_thickness per-variant recorded for completeness (no simulation role); ejection position uniform {1,2,3} confirmed by observation 2/2/2.

**Note:** the generic compiler engine does not emit per-case attribute columns in the event log — the event log is fixed to the 9 contract columns (unchanged, per the "event-log columns unchanged" constraint). The attributes are carried in the embedded SPEC, matching the previous version's recording location.
