# Variants

## Variant Mix

| Variant | Probability | Cases | Completed | Early Exit Prob. | Main Steps |
|---------|-------------|-------|-----------|------------------|------------|
| WF_101 | 0.1579 | 6 | 2 | 0.667 | 16 |
| WF_102 | 0.1316 | 5 | 2 | 0.600 | 13 |
| WF_103 | 0.1316 | 5 | 0 | 1.000 | 13* |
| WF_104 | 0.1316 | 5 | 2 | 0.600 | 19 |
| WF_105 | 0.1053 | 4 | 2 | 0.500 | 14 |
| WF_108 | 0.0789 | 3 | 2 | 0.333 | 15 |
| WF_109 | 0.1053 | 4 | 0 | 1.000 | 13* |
| WF_1106 | 0.1053 | 4 | 2 | 0.500 | 14 |
| WF_1107 | 0.0526 | 2 | 2 | 0.000 | 15 |

*WF_103 and WF_109 have no complete cases; main sequences are longest observed partial sequences.

## Routing Sequences

### WF_101 (15.8%)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/sort
→ /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport
→ /vgr/pick_up_and_transport → /hbw/store
```
- **Early exits**: 75% at `/hw/human_review` (step 12), 25% at `/vgr/pick_up_and_transport` (step 15)
- **Resources**: hbw_2, vgr_2, vgr_1, ov_1, wt_1, mm_1, sm_1, hw_1, hbw_1

### WF_102 (13.2%)
```
/hbw/unload → /vgr/pick_up_and_transport → /ov/burn → /wt/pick_up_and_transport → /mm/drill
→ /sm/transport → /dm/lower → /vgr/pick_up_and_transport → /hw/human_review
→ /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store
```
- **Alternative** (50%): includes `/hbw/store_empty_bucket` after first transport
- **Early exits**: 33% at `/hbw/unload` (failure, step 0), 33% at `/hw/human_review` (step 8), 33% at `/vgr/pick_up_and_transport` (failure, step 10)
- **Resources**: hbw_2, vgr_2, ov_2, wt_2, mm_2, sm_2, dm_2, vgr_1, hw_1, hbw_1

### WF_103 (13.2%) — No Complete Cases
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/transport
→ /pm/punch_recesses → /vgr/pick_up_and_transport → /hw/human_review
```
- **Early exits**: 80% at `/hw/human_review` (step 13), 20% at `/ov/burn` (step 5)
- **Resources**: hbw_2, vgr_2, vgr_1, ov_1, wt_1, mm_1, sm_1, pm_1, hw_1

### WF_104 (13.2%)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn → /wt/pick_up_and_transport
→ /mm/mill → /sm/sort → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /wt/pick_up_and_transport
→ /mm/deburr → /sm/transport → /pm/punch_gill → /vgr/pick_up_and_transport → /hw/human_review
→ /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store
```
- **Alternative** (50%): omits `/hbw/store_empty_bucket` after first transport
- **Early exits**: 33% at `/hbw/unload` (failure, step 0), 33% at `/ov/burn` (step 4), 33% at `/hw/human_review` (step 14)
- **Resources**: hbw_2, vgr_2, vgr_1, ov_2, wt_2, wt_1, mm_2, mm_1, sm_2, sm_1, pm_1, hw_1, hbw_1

### WF_105 (10.5%)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /wt/pick_up_and_transport → /mm/deburr → /sm/sort → /vgr/pick_up_and_transport
→ /hw/human_review → /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport
→ /hbw/store
```
- **Alternative** (50%): extra `/vgr/pick_up_and_transport` before `/hbw/store`
- **Early exits**: 100% at `/sm/sort` (step 8)
- **Resources**: hbw_2, vgr_2, vgr_1, ov_1, wt_1, mm_1, sm_1, hw_1, hbw_1

### WF_108 (7.9%)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn → /wt/pick_up_and_transport
→ /mm/drill → /mm/deburr → /sm/sort → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport
→ /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport
→ /hbw/store
```
- **Early exits**: 100% at `/hw/human_review` (step 10)
- **Resources**: hbw_2, vgr_2, vgr_1, ov_2, wt_2, mm_2, sm_2, hw_1, hbw_1

### WF_109 (10.5%) — No Complete Cases
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/transport
→ /pm/punch_ribbing → /vgr/pick_up_and_transport → /hw/human_review
```
- **Early exits**: 100% at `/hw/human_review` (step 13)
- **Resources**: hbw_2, vgr_2, vgr_1, ov_1, wt_1, mm_1, sm_1, pm_1, hw_1

### WF_1106 (10.5%)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn → /wt/pick_up_and_transport
→ /mm/mill → /sm/transport → /dm/cylindrical_drill → /vgr/pick_up_and_transport → /hw/human_review
→ /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store
```
- **Alternative** (50%): `/mm/transport_from_to` instead of `/mm/mill`
- **Early exits**: 50% at `/dm/cylindrical_drill` (step 8), 50% at `/hw/human_review` (step 10)
- **Resources**: hbw_2, vgr_2, vgr_1, ov_2, wt_2, mm_2, sm_2, dm_2, hw_1, hbw_1

### WF_1107 (5.3%)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /wt/pick_up_and_transport → /mm/transport_from_to → /sm/transport → /pm/punch_ribbing
→ /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport
→ /vgr/pick_up_and_transport → /hbw/store
```
- **Alternative** (50%): `/mm/mill` + `/pm/punch_recesses` instead of `/mm/transport_from_to` + `/pm/punch_ribbing`
- **Early exits**: none (all cases complete)
- **Resources**: hbw_2, vgr_2, vgr_1, ov_1, wt_1, mm_1, sm_1, pm_1, hw_1, hbw_1

## Common Routing Backbone

All variants follow a common pattern:
1. **Unload** at `hbw_2`
2. **Transport** by `vgr_2`
3. **Store empty bucket** at `hbw_2` (optional in some variants)
4. **Transport** by `vgr_1`
5. **Burn** at `ov_1` or `ov_2`
6. **Variant-specific processing** (mill, drill, deburr, sort, punch, temper)
7. **Human review** at `hw_1`
8. **Get empty bucket** at `hbw_1` (conditional)
9. **Store** at `hbw_1` (terminal)

## Failure/Rework

9 failures observed across 461 activity instances (1.95% failure rate). Per key context, failures are modeled as **retry-on-same-resource with a delay**.
