# Product Variants and Routings

## Overview

9 product variants (process_model_id), each with a distinct routing through the manufacturing system.
All variants start at `/hbw/unload` (hbw_2) and complete at `/hbw/store` (hbw_1).

| Variant | Probability | Cases | Completed | Early Exit Prob. | Steps |
|---------|-------------|-------|-----------|------------------|-------|
| WF_101 | 0.1081 | 4 | 2 | 0.500 | 16 |
| WF_102 | 0.1351 | 5 | 2 | 0.600 | 14 |
| WF_103 | 0.1351 | 5 | 2 | 0.600 | 17 |
| WF_104 | 0.0811 | 3 | 0 | 1.000 | 23 |
| WF_105 | 0.1081 | 4 | 2 | 0.500 | 14 |
| WF_108 | 0.0811 | 3 | 1 | 0.667 | 15 |
| WF_109 | 0.0811 | 3 | 2 | 0.333 | 17 |
| WF_1106 | 0.1622 | 6 | 1 | 0.833 | 14 |
| WF_1107 | 0.1081 | 4 | 1 | 0.750 | 14 |

## Variant Routings

### WF_101 (10.81%) — Complete Processing with Mill/Deburr/Sort
- **Early exit**: 50% at `/hbw/unload` (failure)
- **Main sequence** (16 steps):
  1. `/hbw/unload` → hbw_2
  2. `/vgr/pick_up_and_transport` → vgr_2
  3. `/hbw/store_empty_bucket` → hbw_2
  4. `/vgr/pick_up_and_transport` → vgr_1 *(concurrent with prev)*
  5. `/ov/burn` → ov_1
  6. `/ov/temper` → ov_1
  7. `/wt/pick_up_and_transport` → wt_1
  8. `/mm/mill` → mm_1
  9. `/mm/deburr` → mm_1
  10. `/sm/sort` → sm_1
  11. `/vgr/pick_up_and_transport` → vgr_1
  12. `/hw/human_review` → hw_1
  13. `/hbw/get_empty_bucket` → hbw_1
  14. `/vgr/pick_up_and_transport` → vgr_1 *(concurrent with prev)*
  15. `/vgr/pick_up_and_transport` → vgr_1
  16. `/hbw/store` → hbw_1

### WF_102 (13.51%) — Burn/Drill/Lower Path
- **Early exit**: 60% at `/vgr/pick_up_and_transport` (67%) or `/mm/drill` (33%)
- **Main sequence** (14 steps):
  1. `/hbw/unload` → hbw_2
  2. `/vgr/pick_up_and_transport` → vgr_2 (60%), vgr_1 (40%)
  3. `/hbw/store_empty_bucket` → hbw_2
  4. `/ov/burn` → ov_2 *(concurrent with prev)*
  5. `/wt/pick_up_and_transport` → wt_2
  6. `/mm/drill` → mm_2
  7. `/sm/transport` → sm_2
  8. `/dm/lower` → dm_2
  9. `/vgr/pick_up_and_transport` → vgr_1
  10. `/hw/human_review` → hw_1
  11. `/hbw/get_empty_bucket` → hbw_1
  12. `/vgr/pick_up_and_transport` → vgr_1 *(concurrent with prev)*
  13. `/vgr/pick_up_and_transport` → vgr_1
  14. `/hbw/store` → hbw_1

### WF_103 (13.51%) — Mill/Deburr/Punch Recesses Path
- **Early exit**: 60% at `/hw/human_review` (33%), `/vgr/pick_up_and_transport` (67%)
- **Main sequence** (17 steps):
  1. `/hbw/unload` → hbw_2
  2. `/vgr/pick_up_and_transport` → vgr_2
  3. `/hbw/store_empty_bucket` → hbw_2
  4. `/vgr/pick_up_and_transport` → vgr_1 *(concurrent with prev)*
  5. `/ov/burn` → ov_1
  6. `/ov/temper` → ov_1
  7. `/wt/pick_up_and_transport` → wt_1
  8. `/mm/mill` → mm_1
  9. `/mm/deburr` → mm_1
  10. `/sm/transport` → sm_1
  11. `/pm/punch_recesses` → pm_1
  12. `/vgr/pick_up_and_transport` → vgr_1
  13. `/hw/human_review` → hw_1
  14. `/hbw/get_empty_bucket` → hbw_1
  15. `/vgr/pick_up_and_transport` → vgr_1 *(concurrent with prev)*
  16. `/vgr/pick_up_and_transport` → vgr_1
  17. `/hbw/store` → hbw_1

### WF_104 (8.11%) — Complex Multi-Cycle Path (No Complete Cases)
- **Early exit**: 100% — no complete cases observed; routing is longest partial sequence
- **Main sequence** (23 steps, partial):
  1. `/hbw/unload` → hbw_2
  2. `/vgr/pick_up_and_transport` → vgr_2
  3. `/hbw/store_empty_bucket` → hbw_2
  4. `/ov/burn` → ov_2 *(concurrent with prev)*
  5. `/wt/pick_up_and_transport` → wt_2
  6. `/sm/sort` → sm_2
  7. `/vgr/pick_up_and_transport` → vgr_1 (50%), vgr_2 (50%)
  8. `/vgr/pick_up_and_transport` → vgr_1
  9. `/wt/pick_up_and_transport` → wt_1
  10. `/mm/deburr` → mm_1
  11. `/sm/transport` → sm_1
  12. `/pm/punch_gill` → pm_1
  13. `/vgr/pick_up_and_transport` → vgr_1
  14. `/hw/human_review` → hw_1
  15. `/vgr/pick_up_and_transport` → vgr_2
  16. `/hbw/store_empty_bucket` → hbw_2
  17. `/ov/burn` → ov_2 *(concurrent with prev)*
  18. `/wt/pick_up_and_transport` → wt_2
  19. `/mm/mill` → mm_2
  20. `/sm/sort` → sm_2
  21. `/vgr/pick_up_and_transport` → vgr_2
  22. `/vgr/pick_up_and_transport` → vgr_1
  23. `/vgr/pick_up_and_transport` → vgr_1

### WF_105 (10.81%) — Burn/Deburr/Sort Path
- **Early exit**: 50% at `/sm/sort`
- **Main sequence** (14 steps):
  1. `/hbw/unload` → hbw_2
  2. `/vgr/pick_up_and_transport` → vgr_2
  3. `/hbw/store_empty_bucket` → hbw_2
  4. `/vgr/pick_up_and_transport` → vgr_1 *(concurrent with prev)*
  5. `/ov/burn` → ov_1
  6. `/wt/pick_up_and_transport` → wt_1
  7. `/mm/deburr` → mm_1
  8. `/sm/sort` → sm_1
  9. `/vgr/pick_up_and_transport` → vgr_1
  10. `/hw/human_review` → hw_1
  11. `/vgr/pick_up_and_transport` → vgr_1
  12. `/hbw/get_empty_bucket` → hbw_1 *(concurrent with prev)*
  13. `/vgr/pick_up_and_transport` → vgr_1 *(concurrent with prev)*
  14. `/hbw/store` → hbw_1

### WF_108 (8.11%) — Burn/Drill/Deburr/Sort Path
- **Early exit**: 67% at `/vgr/pick_up_and_transport` (50%) or `/sm/sort` (50%)
- **Main sequence** (15 steps):
  1. `/hbw/unload` → hbw_2
  2. `/vgr/pick_up_and_transport` → vgr_2
  3. `/hbw/store_empty_bucket` → hbw_2
  4. `/ov/burn` → ov_2 *(concurrent with prev)*
  5. `/wt/pick_up_and_transport` → wt_2
  6. `/mm/drill` → mm_2
  7. `/mm/deburr` → mm_2
  8. `/sm/sort` → sm_2
  9. `/vgr/pick_up_and_transport` → vgr_2
  10. `/vgr/pick_up_and_transport` → vgr_1
  11. `/hw/human_review` → hw_1
  12. `/vgr/pick_up_and_transport` → vgr_1
  13. `/hbw/get_empty_bucket` → hbw_1 *(concurrent with prev)*
  14. `/vgr/pick_up_and_transport` → vgr_1 *(concurrent with prev)*
  15. `/hbw/store` → hbw_1

### WF_109 (8.11%) — Mill/Deburr/Punch Ribbing Path
- **Early exit**: 33% at `/mm/deburr`
- **Main sequence** (17 steps):
  1. `/hbw/unload` → hbw_2
  2. `/vgr/pick_up_and_transport` → vgr_2
  3. `/hbw/store_empty_bucket` → hbw_2
  4. `/vgr/pick_up_and_transport` → vgr_1 *(concurrent with prev)*
  5. `/ov/burn` → ov_1
  6. `/ov/temper` → ov_1
  7. `/wt/pick_up_and_transport` → wt_1
  8. `/mm/mill` → mm_1
  9. `/mm/deburr` → mm_1
  10. `/sm/transport` → sm_1
  11. `/pm/punch_ribbing` → pm_1
  12. `/vgr/pick_up_and_transport` → vgr_1
  13. `/hw/human_review` → hw_1
  14. `/hbw/get_empty_bucket` → hbw_1
  15. `/vgr/pick_up_and_transport` → vgr_1 *(concurrent with prev)*
  16. `/vgr/pick_up_and_transport` → vgr_1
  17. `/hbw/store` → hbw_1

### WF_1106 (16.22%) — Burn/Transport/Drill Path (Most Frequent)
- **Early exit**: 83% at `/dm/drill` (60%) or `/dm/cylindrical_drill` (40%)
- **Main sequence** (14 steps):
  1. `/hbw/unload` → hbw_2
  2. `/vgr/pick_up_and_transport` → vgr_2
  3. `/hbw/store_empty_bucket` → hbw_2
  4. `/ov/burn` → ov_2 *(concurrent with prev)*
  5. `/wt/pick_up_and_transport` → wt_2
  6. `/mm/transport_from_to` → mm_2
  7. `/sm/transport` → sm_2
  8. `/dm/drill` → dm_2
  9. `/vgr/pick_up_and_transport` → vgr_1
  10. `/hw/human_review` → hw_1
  11. `/vgr/pick_up_and_transport` → vgr_1
  12. `/hbw/get_empty_bucket` → hbw_1 *(concurrent with prev)*
  13. `/vgr/pick_up_and_transport` → vgr_1 *(concurrent with prev)*
  14. `/hbw/store` → hbw_1

### WF_1107 (10.81%) — Burn/Transport/Punch Gill Path
- **Early exit**: 75% at `/pm/punch_gill` (33%), `/vgr/pick_up_and_transport` (33%), `/hbw/unload` (33%)
- **Main sequence** (14 steps):
  1. `/hbw/unload` → hbw_2
  2. `/vgr/pick_up_and_transport` → vgr_2
  3. `/hbw/store_empty_bucket` → hbw_2
  4. `/vgr/pick_up_and_transport` → vgr_1 *(concurrent with prev)*
  5. `/ov/burn` → ov_1
  6. `/mm/transport_from_to` → mm_1
  7. `/sm/transport` → sm_1
  8. `/pm/punch_gill` → pm_1
  9. `/vgr/pick_up_and_transport` → vgr_1
  10. `/hw/human_review` → hw_1
  11. `/hbw/get_empty_bucket` → hbw_1
  12. `/vgr/pick_up_and_transport` → vgr_1 *(concurrent with prev)*
  13. `/vgr/pick_up_and_transport` → vgr_1
  14. `/hbw/store` → hbw_1

## Common Routing Patterns

All variants share a common structure:
1. **Initial phase** (shop floor 2): unload → transport → store_empty_bucket → burn
2. **Processing phase**: variant-specific machining (mill, drill, deburr, punch, sort, transport)
3. **Finishing phase** (shop floor 1): human_review → get_empty_bucket → store

The `/vgr/pick_up_and_transport` activity is the most frequent (80 instances), serving as the primary material handling mechanism between all stations.
