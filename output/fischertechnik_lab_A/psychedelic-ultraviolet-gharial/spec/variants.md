# Variants Specification

## Overview

**9 product variants** identified, each with equal probability **1/9 ≈ 0.1111**. All variants follow a canonical structure:

1. **Entry:** Raw material retrieval from `hbw_2` (except WF_104 which starts mid-process)
2. **Processing:** Variant-specific sequence of machining operations
3. **Exit:** Canonical warehouse-return via `hbw_1` (`/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`)

## Variant Mix

| Variant | Probability | Steps | Line | Key Differentiator |
|---------|-------------|-------|------|-------------------|
| WF_101 | 0.1111 | 15 | Line 1 | burn → temper → mill → deburr → sort → review |
| WF_102 | 0.1111 | 13 | Line 2 | wt → drill → transport → lower → review |
| WF_103 | 0.1111 | 16 | Line 1 | burn → temper → wt → mill → deburr → transport → punch_recesses |
| WF_104 | 0.1111 | 17 | Cross-line | Two-stage: Line 2 → Line 1, punch_gill |
| WF_105 | 0.1111 | 13 | Line 1 | burn → wt → deburr → sort → review (shortest Line 1) |
| WF_108 | 0.1111 | 15 | Line 2 | burn → wt → drill → deburr → sort → review |
| WF_109 | 0.1111 | 16 | Line 1 | burn → temper → wt → mill → deburr → transport → punch_ribbing |
| WF_1106 | 0.1111 | 14 | Line 2 | burn → wt → transport → cylindrical_drill → review |
| WF_1107 | 0.1111 | 15 | Line 1 | burn → wt → drill → transport → punch_ribbing → review |

## Detailed Routing Sequences

### WF_101 (Line 1 — Complete case observed)
```
1.  /hbw/unload              → hbw_2
2.  /vgr/pick_up_and_transport → vgr_2
3.  /hbw/store_empty_bucket  → hbw_2
4.  /vgr/pick_up_and_transport → vgr_1
5.  /ov/burn                 → ov_1
6.  /ov/temper               → ov_1
7.  /mm/mill                 → mm_1
8.  /mm/deburr               → mm_1
9.  /sm/sort                 → sm_1
10. /vgr/pick_up_and_transport → vgr_1
11. /hw/human_review         → hw_1
12. /vgr/pick_up_and_transport → vgr_1
13. /hbw/get_empty_bucket    → hbw_1
14. /vgr/pick_up_and_transport → vgr_1
15. /hbw/store               → hbw_1
```

### WF_102 (Line 2 — Complete case observed)
```
1.  /hbw/unload              → hbw_2
2.  /vgr/pick_up_and_transport → vgr_2
3.  /wt/pick_up_and_transport → wt_2
4.  /mm/drill                → mm_2
5.  /sm/transport            → sm_2
6.  /dm/lower                → dm_2
7.  /hbw/store_empty_bucket  → hbw_2
8.  /vgr/pick_up_and_transport → vgr_1
9.  /hw/human_review         → hw_1
10. /vgr/pick_up_and_transport → vgr_1
11. /hbw/get_empty_bucket    → hbw_1
12. /vgr/pick_up_and_transport → vgr_1
13. /hbw/store               → hbw_1
```

### WF_103 (Line 1)
```
1.  /hbw/unload              → hbw_2
2.  /vgr/pick_up_and_transport → vgr_2
3.  /hbw/store_empty_bucket  → hbw_2
4.  /vgr/pick_up_and_transport → vgr_1
5.  /ov/burn                 → ov_1
6.  /ov/temper               → ov_1
7.  /wt/pick_up_and_transport → wt_1
8.  /mm/mill                 → mm_1
9.  /mm/deburr               → mm_1
10. /sm/transport            → sm_1
11. /pm/punch_recesses       → pm_1
12. /vgr/pick_up_and_transport → vgr_1
13. /hw/human_review         → hw_1
14. /hbw/get_empty_bucket    → hbw_1
15. /vgr/pick_up_and_transport → vgr_1
16. /hbw/store               → hbw_1
```

### WF_104 (Cross-line — Two-stage design)
```
1.  /vgr/pick_up_and_transport → vgr_2        [no /hbw/unload — starts mid-process]
2.  /hbw/store_empty_bucket  → hbw_2
3.  /ov/burn                 → ov_2           [concurrent_with_previous: true]
4.  /wt/pick_up_and_transport → wt_2
5.  /mm/mill                 → mm_2
6.  /sm/sort                 → sm_2
7.  /vgr/pick_up_and_transport → vgr_2        [Line 2 transport]
8.  /vgr/pick_up_and_transport → vgr_1        [handoff to Line 1]
9.  /wt/pick_up_and_transport → wt_1
10. /mm/deburr               → mm_1
11. /sm/transport            → sm_1
12. /pm/punch_gill           → pm_1
13. /vgr/pick_up_and_transport → vgr_1
14. /hw/human_review         → hw_1
15. /hbw/get_empty_bucket    → hbw_1
16. /vgr/pick_up_and_transport → vgr_1
17. /hbw/store               → hbw_1
```

### WF_105 (Line 1)
```
1.  /hbw/unload              → hbw_2
2.  /vgr/pick_up_and_transport → vgr_2
3.  /hbw/store_empty_bucket  → hbw_2
4.  /vgr/pick_up_and_transport → vgr_1
5.  /ov/burn                 → ov_1
6.  /wt/pick_up_and_transport → wt_1
7.  /mm/deburr               → mm_1
8.  /sm/sort                 → sm_1
9.  /vgr/pick_up_and_transport → vgr_1
10. /hw/human_review         → hw_1
11. /hbw/get_empty_bucket    → hbw_1
12. /vgr/pick_up_and_transport → vgr_1
13. /hbw/store               → hbw_1
```

### WF_108 (Line 2)
```
1.  /hbw/unload              → hbw_2
2.  /vgr/pick_up_and_transport → vgr_2
3.  /hbw/store_empty_bucket  → hbw_2
4.  /ov/burn                 → ov_2           [concurrent_with_previous: true]
5.  /wt/pick_up_and_transport → wt_2
6.  /mm/drill                → mm_2
7.  /mm/deburr               → mm_2
8.  /sm/sort                 → sm_2
9.  /vgr/pick_up_and_transport → vgr_2
10. /vgr/pick_up_and_transport → vgr_1
11. /hw/human_review         → hw_1
12. /vgr/pick_up_and_transport → vgr_1
13. /hbw/get_empty_bucket    → hbw_1
14. /vgr/pick_up_and_transport → vgr_1
15. /hbw/store               → hbw_1
```

### WF_109 (Line 1)
```
1.  /hbw/unload              → hbw_2
2.  /vgr/pick_up_and_transport → vgr_2
3.  /hbw/store_empty_bucket  → hbw_2
4.  /vgr/pick_up_and_transport → vgr_1
5.  /ov/burn                 → ov_1
6.  /ov/temper               → ov_1
7.  /wt/pick_up_and_transport → wt_1
8.  /mm/mill                 → mm_1
9.  /mm/deburr               → mm_1
10. /sm/transport            → sm_1
11. /pm/punch_ribbing        → pm_1
12. /vgr/pick_up_and_transport → vgr_1
13. /hw/human_review         → hw_1
14. /hbw/get_empty_bucket    → hbw_1
15. /vgr/pick_up_and_transport → vgr_1
16. /hbw/store               → hbw_1
```

### WF_1106 (Line 2 — Complete case observed)
```
1.  /hbw/unload              → hbw_2
2.  /vgr/pick_up_and_transport → vgr_2
3.  /ov/burn                 → ov_2
4.  /wt/pick_up_and_transport → wt_2
5.  /hbw/get_empty_bucket    → hbw_1
6.  /mm/transport_from_to    → mm_2
7.  /sm/transport            → sm_2
8.  /dm/cylindrical_drill    → dm_2
9.  /vgr/pick_up_and_transport → vgr_1
10. /hw/human_review         → hw_1
11. /vgr/pick_up_and_transport → vgr_1
12. /hbw/get_empty_bucket    → hbw_1
13. /vgr/pick_up_and_transport → vgr_1
14. /hbw/store               → hbw_1
```

### WF_1107 (Line 1)
```
1.  /hbw/unload              → hbw_2
2.  /vgr/pick_up_and_transport → vgr_2
3.  /hbw/store_empty_bucket  → hbw_2
4.  /vgr/pick_up_and_transport → vgr_1
5.  /ov/burn                 → ov_1
6.  /wt/pick_up_and_transport → wt_1
7.  /mm/drill                → mm_1
8.  /sm/transport            → sm_1
9.  /pm/punch_ribbing        → pm_1
10. /vgr/pick_up_and_transport → vgr_1
11. /hw/human_review         → hw_1
12. /vgr/pick_up_and_transport → vgr_1
13. /hbw/get_empty_bucket    → hbw_1
14. /vgr/pick_up_and_transport → vgr_1
15. /hbw/store               → hbw_1
```

## Routing Notes

### Canonical Warehouse-Return Ending
All variants end with the canonical sequence:
```
/hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store
```
This ending was added to 6 variants where it was absent in the observed data due to time-window truncation.

### Intra-Case Concurrency
- **WF_104:** `/ov/burn` starts concurrently with `/hbw/store_empty_bucket` (concurrent_with_previous: true)
- **WF_108:** `/ov/burn` starts concurrently with `/hbw/store_empty_bucket` (concurrent_with_previous: true)

### Cross-Line Routing (WF_104)
WF_104 is the only variant that uses both production lines:
- **Stage 1 (Line 2):** `ov_2` → `wt_2` → `mm_2` → `sm_2`
- **Stage 2 (Line 1):** `wt_1` → `mm_1` → `sm_1` → `pm_1`
- Handoff between stages via `vgr_2` → `vgr_1` transport sequence

### Early Exits
No early exits are modeled. Per user context, all cases are expected to complete the full routing including the canonical warehouse-return ending. Cases that appear to stop mid-process in the data are attributed to time-window truncation.
