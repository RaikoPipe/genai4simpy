# Variants

**9 product variants** (`process_model_id`) are observed. The variant mix is approximately uniform (1/9 each) based on 18 released cases. Only 3 variants have complete cases (reaching `/hbw/store`).

## Variant Summary

| Variant | Probability | Cases | Completed | Steps | Early Exit Prob. | Early Exit After |
|---------|-------------|-------|-----------|-------|-----------------|-----------------|
| `WF_101` | 0.1333 | 2 | 1 | 15 | 50% | `/hw/human_review` (step 12) |
| `WF_102` | 0.1333 | 2 | 1 | 13 | 50% | `/hw/human_review` (step 10) |
| `WF_103` | 0.1333 | 2 | 0 | 14 | 100% | `/vgr/pick_up_and_transport` (13) or `/hbw/get_empty_bucket` (14) |
| `WF_104` | 0.0667 | 1 | 0 | 15 | 100% | `/vgr/pick_up_and_transport` (15) |
| `WF_105` | 0.1333 | 2 | 0 | 12 | 100% | `/vgr/pick_up_and_transport` (9) or `/hw/human_review` (12) |
| `WF_108` | 0.0667 | 1 | 0 | 13 | 100% | `/hbw/get_empty_bucket` (13) |
| `WF_109` | 0.0667 | 1 | 0 | 14 | 100% | `/hbw/get_empty_bucket` (14) |
| `WF_1106` | 0.1333 | 2 | 1 | 14 | 50% | `/vgr/pick_up_and_transport` (9) |
| `WF_1107` | 0.1333 | 2 | 0 | 13 | 100% | `/hbw/store_empty_bucket` (3) or `/hbw/get_empty_bucket` (13) |

## Detailed Routing

### WF_101 (complete)
1. `/hbw/unload` (hbw_2)
2. `/vgr/pick_up_and_transport` (vgr_2)
3. `/hbw/store_empty_bucket` (hbw_2)
4. `/vgr/pick_up_and_transport` (vgr_1) — **concurrent with previous**
5. `/ov/burn` (ov_1)
6. `/ov/temper` (ov_1)
7. `/mm/mill` (mm_1)
8. `/mm/deburr` (mm_1)
9. `/sm/sort` (sm_1)
10. `/vgr/pick_up_and_transport` (vgr_1)
11. `/hw/human_review` (hw_1)
12. `/vgr/pick_up_and_transport` (vgr_1)
13. `/hbw/get_empty_bucket` (hbw_1) — **concurrent with previous**
14. `/vgr/pick_up_and_transport` (vgr_1)
15. `/hbw/store` (hbw_1)

### WF_102 (complete)
1. `/hbw/unload` (hbw_2)
2. `/vgr/pick_up_and_transport` (vgr_2)
3. `/wt/pick_up_and_transport` (wt_2)
4. `/mm/drill` (mm_2)
5. `/sm/transport` (sm_2)
6. `/dm/lower` (dm_2)
7. `/hbw/store_empty_bucket` (hbw_2)
8. `/vgr/pick_up_and_transport` (vgr_1) — **concurrent with previous**
9. `/hw/human_review` (hw_1)
10. `/vgr/pick_up_and_transport` (vgr_1)
11. `/hbw/get_empty_bucket` (hbw_1) — **concurrent with previous**
12. `/vgr/pick_up_and_transport` (vgr_1)
13. `/hbw/store` (hbw_1)

### WF_103 (partial — no complete case)
1. `/hbw/unload` (hbw_2)
2. `/vgr/pick_up_and_transport` (vgr_2)
3. `/hbw/store_empty_bucket` (hbw_2)
4. `/vgr/pick_up_and_transport` (vgr_1) — **concurrent with previous**
5. `/ov/burn` (ov_1)
6. `/ov/temper` (ov_1)
7. `/wt/pick_up_and_transport` (wt_1)
8. `/mm/mill` (mm_1)
9. `/mm/deburr` (mm_1)
10. `/sm/transport` (sm_1)
11. `/pm/punch_recesses` (pm_1)
12. `/vgr/pick_up_and_transport` (vgr_1)
13. `/hw/human_review` (hw_1)
14. `/hbw/get_empty_bucket` (hbw_1)

### WF_104 (partial — no initial unload)
1. `/vgr/pick_up_and_transport` (vgr_2)
2. `/hbw/store_empty_bucket` (hbw_2)
3. `/ov/burn` (ov_2) — **concurrent with previous**
4. `/wt/pick_up_and_transport` (wt_2)
5. `/mm/mill` (mm_2)
6. `/sm/sort` (sm_2)
7. `/vgr/pick_up_and_transport` (vgr_2)
8. `/vgr/pick_up_and_transport` (vgr_1)
9. `/wt/pick_up_and_transport` (wt_1)
10. `/mm/deburr` (mm_1)
11. `/sm/transport` (sm_1)
12. `/pm/punch_gill` (pm_1)
13. `/vgr/pick_up_and_transport` (vgr_1)
14. `/hw/human_review` (hw_1)
15. `/hbw/get_empty_bucket` (hbw_1)

### WF_105 (partial)
1. `/hbw/unload` (hbw_2)
2. `/vgr/pick_up_and_transport` (vgr_2)
3. `/hbw/store_empty_bucket` (hbw_2)
4. `/vgr/pick_up_and_transport` (vgr_1) — **concurrent with previous**
5. `/ov/burn` (ov_1)
6. `/wt/pick_up_and_transport` (wt_1)
7. `/mm/deburr` (mm_1)
8. `/sm/sort` (sm_1)
9. `/vgr/pick_up_and_transport` (vgr_1)
10. `/hw/human_review` (hw_1)
11. `/hbw/get_empty_bucket` (hbw_1)
12. `/vgr/pick_up_and_transport` (vgr_1)

### WF_108 (partial)
1. `/hbw/unload` (hbw_2)
2. `/vgr/pick_up_and_transport` (vgr_2)
3. `/hbw/store_empty_bucket` (hbw_2)
4. `/ov/burn` (ov_2) — **concurrent with previous**
5. `/wt/pick_up_and_transport` (wt_2)
6. `/mm/drill` (mm_2)
7. `/mm/deburr` (mm_2)
8. `/sm/sort` (sm_2)
9. `/vgr/pick_up_and_transport` (vgr_2)
10. `/vgr/pick_up_and_transport` (vgr_1)
11. `/hw/human_review` (hw_1)
12. `/vgr/pick_up_and_transport` (vgr_1)
13. `/hbw/get_empty_bucket` (hbw_1) — **concurrent with previous**

### WF_109 (partial)
1. `/hbw/unload` (hbw_2)
2. `/vgr/pick_up_and_transport` (vgr_2)
3. `/hbw/store_empty_bucket` (hbw_2)
4. `/vgr/pick_up_and_transport` (vgr_1) — **concurrent with previous**
5. `/ov/burn` (ov_1)
6. `/ov/temper` (ov_1)
7. `/wt/pick_up_and_transport` (wt_1)
8. `/mm/mill` (mm_1)
9. `/mm/deburr` (mm_1)
10. `/sm/transport` (sm_1)
11. `/pm/punch_ribbing` (pm_1)
12. `/vgr/pick_up_and_transport` (vgr_1)
13. `/hw/human_review` (hw_1)
14. `/hbw/get_empty_bucket` (hbw_1)

### WF_1106 (complete)
1. `/hbw/unload` (hbw_2)
2. `/vgr/pick_up_and_transport` (vgr_2)
3. `/ov/burn` (ov_2)
4. `/wt/pick_up_and_transport` (wt_2)
5. `/hbw/get_empty_bucket` (hbw_1)
6. `/mm/transport_from_to` (mm_2)
7. `/sm/transport` (sm_2)
8. `/dm/cylindrical_drill` (dm_2)
9. `/vgr/pick_up_and_transport` (vgr_1)
10. `/hw/human_review` (hw_1)
11. `/vgr/pick_up_and_transport` (vgr_1)
12. `/hbw/get_empty_bucket` (hbw_1) — **concurrent with previous**
13. `/vgr/pick_up_and_transport` (vgr_1)
14. `/hbw/store` (hbw_1)

### WF_1107 (partial)
1. `/hbw/unload` (hbw_2)
2. `/vgr/pick_up_and_transport` (vgr_2)
3. `/hbw/store_empty_bucket` (hbw_2)
4. `/vgr/pick_up_and_transport` (vgr_1) — **concurrent with previous**
5. `/ov/burn` (ov_1)
6. `/wt/pick_up_and_transport` (wt_1)
7. `/mm/drill` (mm_1)
8. `/sm/transport` (sm_1)
9. `/pm/punch_ribbing` (pm_1)
10. `/vgr/pick_up_and_transport` (vgr_1)
11. `/hw/human_review` (hw_1)
12. `/vgr/pick_up_and_transport` (vgr_1)
13. `/hbw/get_empty_bucket` (hbw_1) — **concurrent with previous**

## Common Routing Structure

All variants follow a common pattern:
1. **Entry:** `/hbw/unload` at `hbw_2` (except WF_104)
2. **Transport to processing:** `/vgr/pick_up_and_transport` at `vgr_2`
3. **Processing:** Variant-specific machining, heat treatment, sorting, punching
4. **Quality gate:** `/hw/human_review` at `hw_1`
5. **Exit:** `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store` at `hbw_1` (complete cases only)

## Notes

- Routing for incomplete variants is based on longest observed partial sequences and may be incomplete.
- WF_104 lacks the initial `/hbw/unload` step, suggesting mid-process entry.
- Early exits represent scrap/abandonment, not window truncation.
