"""SimPy model compiled from the simulation spec by src/genai4simpy_agent/compiler.py.

Implements output contract v2. All parameters live in SPEC (generated, do not edit by hand).
"""
import json
import random

import numpy as np
import pandas as pd
import scipy.stats
import simpy

SPEC = json.loads(r"""{
 "window": {
  "t0": "2021-06-25T14:24:03.106915+00:00",
  "horizon_s": 5831.573085,
  "terminal_activity": "/hbw/store",
  "first_activity": "/hbw/unload"
 },
 "resources": [
  {
   "name": "dm_2",
   "resource_class": "dm",
   "capacity": 1
  },
  {
   "name": "hbw_1",
   "resource_class": "hbw",
   "capacity": 1
  },
  {
   "name": "hbw_2",
   "resource_class": "hbw",
   "capacity": 1
  },
  {
   "name": "hw_1",
   "resource_class": "hw",
   "capacity": 1
  },
  {
   "name": "mm_1",
   "resource_class": "mm",
   "capacity": 1
  },
  {
   "name": "mm_2",
   "resource_class": "mm",
   "capacity": 1
  },
  {
   "name": "ov_1",
   "resource_class": "ov",
   "capacity": 1
  },
  {
   "name": "ov_2",
   "resource_class": "ov",
   "capacity": 1
  },
  {
   "name": "pm_1",
   "resource_class": "pm",
   "capacity": 1
  },
  {
   "name": "sm_1",
   "resource_class": "sm",
   "capacity": 1
  },
  {
   "name": "sm_2",
   "resource_class": "sm",
   "capacity": 1
  },
  {
   "name": "vgr_1",
   "resource_class": "vgr",
   "capacity": 1
  },
  {
   "name": "vgr_2",
   "resource_class": "vgr",
   "capacity": 1
  },
  {
   "name": "wt_1",
   "resource_class": "wt",
   "capacity": 1
  },
  {
   "name": "wt_2",
   "resource_class": "wt",
   "capacity": 1
  }
 ],
 "variants": [
  {
   "name": "WF_101",
   "probability": 0.1786,
   "steps": [
    {
     "activity": "/hbw/unload",
     "resources": {
      "hbw_2": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_2": 1.0
     }
    },
    {
     "activity": "/hbw/store_empty_bucket",
     "resources": {
      "hbw_2": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/ov/burn",
     "resources": {
      "ov_1": 1.0
     }
    },
    {
     "activity": "/ov/temper",
     "resources": {
      "ov_1": 1.0
     }
    },
    {
     "activity": "/wt/pick_up_and_transport",
     "resources": {
      "wt_1": 1.0
     }
    },
    {
     "activity": "/mm/mill",
     "resources": {
      "mm_1": 1.0
     }
    },
    {
     "activity": "/mm/deburr",
     "resources": {
      "mm_1": 1.0
     }
    },
    {
     "activity": "/sm/sort",
     "resources": {
      "sm_1": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_1": 1.0
     }
    },
    {
     "activity": "/hw/human_review",
     "resources": {
      "hw_1": 1.0
     }
    },
    {
     "activity": "/hbw/get_empty_bucket",
     "resources": {
      "hbw_1": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_1": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_1": 1.0
     }
    },
    {
     "activity": "/hbw/store",
     "resources": {
      "hbw_1": 1.0
     }
    }
   ]
  },
  {
   "name": "WF_102",
   "probability": 0.1786,
   "steps": [
    {
     "activity": "/hbw/unload",
     "resources": {
      "hbw_2": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_2": 1.0
     }
    },
    {
     "activity": "/hbw/store_empty_bucket",
     "resources": {
      "hbw_2": 1.0
     }
    },
    {
     "activity": "/ov/burn",
     "resources": {
      "ov_2": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/wt/pick_up_and_transport",
     "resources": {
      "wt_2": 1.0
     }
    },
    {
     "activity": "/mm/drill",
     "resources": {
      "mm_2": 1.0
     }
    },
    {
     "activity": "/sm/transport",
     "resources": {
      "sm_2": 1.0
     }
    },
    {
     "activity": "/dm/lower",
     "resources": {
      "dm_2": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_1": 1.0
     }
    },
    {
     "activity": "/hw/human_review",
     "resources": {
      "hw_1": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_1": 1.0
     }
    },
    {
     "activity": "/hbw/get_empty_bucket",
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_1": 1.0
     }
    },
    {
     "activity": "/hbw/store",
     "resources": {
      "hbw_1": 1.0
     }
    }
   ],
   "early_exit_probability": 0.6,
   "early_exit_after_n_steps": {
    "0": 0.667,
    "10": 0.333
   },
   "early_exit_after": {
    "/hbw/unload": 0.667,
    "/hw/human_review": 0.333
   }
  },
  {
   "name": "WF_103",
   "probability": 0.1786,
   "steps": [
    {
     "activity": "/hbw/unload",
     "resources": {
      "hbw_2": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_2": 1.0
     }
    },
    {
     "activity": "/hbw/store_empty_bucket",
     "resources": {
      "hbw_2": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/ov/burn",
     "resources": {
      "ov_1": 1.0
     }
    },
    {
     "activity": "/ov/temper",
     "resources": {
      "ov_1": 1.0
     }
    },
    {
     "activity": "/wt/pick_up_and_transport",
     "resources": {
      "wt_1": 1.0
     }
    },
    {
     "activity": "/mm/mill",
     "resources": {
      "mm_1": 1.0
     }
    },
    {
     "activity": "/mm/deburr",
     "resources": {
      "mm_1": 1.0
     }
    },
    {
     "activity": "/sm/transport",
     "resources": {
      "sm_1": 1.0
     }
    },
    {
     "activity": "/pm/punch_recesses",
     "resources": {
      "pm_1": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_1": 1.0
     }
    },
    {
     "activity": "/hw/human_review",
     "resources": {
      "hw_1": 1.0
     }
    },
    {
     "activity": "/hbw/get_empty_bucket",
     "resources": {
      "hbw_1": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_1": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_1": 1.0
     }
    },
    {
     "activity": "/hbw/store",
     "resources": {
      "hbw_1": 1.0
     }
    }
   ],
   "early_exit_probability": 0.4,
   "early_exit_after_n_steps": {
    "0": 1.0
   },
   "early_exit_after": {
    "/hbw/unload": 1.0
   }
  },
  {
   "name": "WF_104",
   "probability": 0.0714,
   "steps": [
    {
     "activity": "/hbw/unload",
     "resources": {
      "hbw_2": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_2": 1.0
     }
    },
    {
     "activity": "/hbw/store_empty_bucket",
     "resources": {
      "hbw_2": 1.0
     }
    },
    {
     "activity": "/ov/burn",
     "resources": {
      "ov_2": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/wt/pick_up_and_transport",
     "resources": {
      "wt_2": 1.0
     }
    },
    {
     "activity": "/mm/mill",
     "resources": {
      "mm_2": 1.0
     }
    },
    {
     "activity": "/sm/sort",
     "resources": {
      "sm_2": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_2": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_1": 1.0
     }
    },
    {
     "activity": "/wt/pick_up_and_transport",
     "resources": {
      "wt_1": 1.0
     }
    },
    {
     "activity": "/mm/deburr",
     "resources": {
      "mm_1": 1.0
     }
    },
    {
     "activity": "/sm/transport",
     "resources": {
      "sm_1": 1.0
     }
    },
    {
     "activity": "/pm/punch_gill",
     "resources": {
      "pm_1": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_1": 1.0
     }
    },
    {
     "activity": "/hw/human_review",
     "resources": {
      "hw_1": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_1": 1.0
     }
    },
    {
     "activity": "/hbw/get_empty_bucket",
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_1": 1.0
     }
    },
    {
     "activity": "/hbw/store",
     "resources": {
      "hbw_1": 1.0
     }
    }
   ],
   "early_exit_probability": 0.5,
   "early_exit_after_n_steps": {
    "18": 1.0
   },
   "early_exit_after": {
    "/vgr/pick_up_and_transport": 1.0
   }
  },
  {
   "name": "WF_105",
   "probability": 0.0714,
   "steps": [
    {
     "activity": "/hbw/unload",
     "resources": {
      "hbw_2": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_2": 1.0
     }
    },
    {
     "activity": "/hbw/store_empty_bucket",
     "resources": {
      "hbw_2": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/ov/burn",
     "resources": {
      "ov_1": 1.0
     }
    },
    {
     "activity": "/wt/pick_up_and_transport",
     "resources": {
      "wt_1": 1.0
     }
    },
    {
     "activity": "/mm/deburr",
     "resources": {
      "mm_1": 1.0
     }
    },
    {
     "activity": "/sm/sort",
     "resources": {
      "sm_1": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_1": 1.0
     }
    },
    {
     "activity": "/hw/human_review",
     "resources": {
      "hw_1": 1.0
     }
    },
    {
     "activity": "/hbw/get_empty_bucket",
     "resources": {
      "hbw_1": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_1": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_1": 1.0
     }
    },
    {
     "activity": "/hbw/store",
     "resources": {
      "hbw_1": 1.0
     }
    }
   ]
  },
  {
   "name": "WF_108",
   "probability": 0.0714,
   "steps": [
    {
     "activity": "/hbw/unload",
     "resources": {
      "hbw_2": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_2": 1.0
     }
    },
    {
     "activity": "/hbw/store_empty_bucket",
     "resources": {
      "hbw_2": 1.0
     }
    },
    {
     "activity": "/ov/burn",
     "resources": {
      "ov_2": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/wt/pick_up_and_transport",
     "resources": {
      "wt_2": 1.0
     }
    },
    {
     "activity": "/mm/drill",
     "resources": {
      "mm_2": 1.0
     }
    },
    {
     "activity": "/mm/deburr",
     "resources": {
      "mm_2": 1.0
     }
    },
    {
     "activity": "/sm/sort",
     "resources": {
      "sm_2": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_2": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_1": 1.0
     }
    },
    {
     "activity": "/hw/human_review",
     "resources": {
      "hw_1": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_1": 1.0
     }
    },
    {
     "activity": "/hbw/get_empty_bucket",
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_1": 1.0
     }
    },
    {
     "activity": "/hbw/store",
     "resources": {
      "hbw_1": 1.0
     }
    }
   ]
  },
  {
   "name": "WF_109",
   "probability": 0.0714,
   "steps": [
    {
     "activity": "/hbw/unload",
     "resources": {
      "hbw_2": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_2": 1.0
     }
    },
    {
     "activity": "/hbw/store_empty_bucket",
     "resources": {
      "hbw_2": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/ov/burn",
     "resources": {
      "ov_1": 1.0
     }
    },
    {
     "activity": "/ov/temper",
     "resources": {
      "ov_1": 1.0
     }
    },
    {
     "activity": "/wt/pick_up_and_transport",
     "resources": {
      "wt_1": 1.0
     }
    },
    {
     "activity": "/mm/mill",
     "resources": {
      "mm_1": 1.0
     }
    },
    {
     "activity": "/mm/deburr",
     "resources": {
      "mm_1": 1.0
     }
    },
    {
     "activity": "/sm/transport",
     "resources": {
      "sm_1": 1.0
     }
    },
    {
     "activity": "/pm/punch_ribbing",
     "resources": {
      "pm_1": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_1": 1.0
     }
    },
    {
     "activity": "/hw/human_review",
     "resources": {
      "hw_1": 1.0
     }
    },
    {
     "activity": "/hbw/get_empty_bucket",
     "resources": {
      "hbw_1": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_1": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_1": 1.0
     }
    },
    {
     "activity": "/hbw/store",
     "resources": {
      "hbw_1": 1.0
     }
    }
   ]
  },
  {
   "name": "WF_1106",
   "probability": 0.1071,
   "steps": [
    {
     "activity": "/hbw/unload",
     "resources": {
      "hbw_2": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_2": 1.0
     }
    },
    {
     "activity": "/hbw/store_empty_bucket",
     "resources": {
      "hbw_2": 1.0
     }
    },
    {
     "activity": "/ov/burn",
     "resources": {
      "ov_2": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/wt/pick_up_and_transport",
     "resources": {
      "wt_2": 1.0
     }
    },
    {
     "activity": "/mm/transport_from_to",
     "resources": {
      "mm_2": 1.0
     }
    },
    {
     "activity": "/sm/transport",
     "resources": {
      "sm_2": 1.0
     }
    },
    {
     "activity": "/dm/drill",
     "resources": {
      "dm_2": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_1": 1.0
     }
    },
    {
     "activity": "/hw/human_review",
     "resources": {
      "hw_1": 1.0
     }
    },
    {
     "activity": "/hbw/get_empty_bucket",
     "resources": {
      "hbw_1": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_1": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_1": 1.0
     }
    },
    {
     "activity": "/hbw/store",
     "resources": {
      "hbw_1": 1.0
     }
    }
   ],
   "early_exit_probability": 0.333,
   "early_exit_after_n_steps": {
    "10": 1.0
   },
   "early_exit_after": {
    "/hw/human_review": 1.0
   }
  },
  {
   "name": "WF_1107",
   "probability": 0.0714,
   "steps": [
    {
     "activity": "/hbw/unload",
     "resources": {
      "hbw_2": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_2": 1.0
     }
    },
    {
     "activity": "/hbw/store_empty_bucket",
     "resources": {
      "hbw_2": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/ov/burn",
     "resources": {
      "ov_1": 1.0
     }
    },
    {
     "activity": "/wt/pick_up_and_transport",
     "resources": {
      "wt_1": 1.0
     }
    },
    {
     "activity": "/mm/deburr",
     "resources": {
      "mm_1": 1.0
     }
    },
    {
     "activity": "/sm/transport",
     "resources": {
      "sm_1": 1.0
     }
    },
    {
     "activity": "/pm/punch_ribbing",
     "resources": {
      "pm_1": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_1": 1.0
     }
    },
    {
     "activity": "/hw/human_review",
     "resources": {
      "hw_1": 1.0
     }
    },
    {
     "activity": "/hbw/get_empty_bucket",
     "resources": {
      "hbw_1": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_1": 1.0
     }
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_1": 1.0
     }
    },
    {
     "activity": "/hbw/store",
     "resources": {
      "hbw_1": 1.0
     }
    }
   ]
  }
 ],
 "control_policies": {
  "queue_discipline": {
   "hbw": "priority",
   "vgr": "fifo"
  },
  "priority_order": {
   "hbw": [
    "/hbw/store",
    "/hbw/store_empty_bucket",
    "/hbw/get_empty_bucket",
    "/hbw/unload"
   ]
  },
  "release_rule": "open (bursty releases)",
  "intra_case_concurrency": "/hbw/store_empty_bucket || /ov/burn; /hbw/store_empty_bucket || /vgr/pick_up_and_transport; /vgr/pick_up_and_transport || /hbw/get_empty_bucket",
  "evidence": {
   "hbw_fifo_agreement": 0.441,
   "vgr_fifo_agreement": 1.0,
   "hbw_best_rule": "activity_priority",
   "vgr_best_rule": "FIFO",
   "overlapping_steps_per_completed_case": null
  }
 },
 "initial_state": {
  "wip_at_start": 0
 },
 "activities": [
  {
   "name": "/dm/cylindrical_drill",
   "eligible_resources": [
    "dm_2"
   ],
   "duration": {
    "family": "constant",
    "params": {
     "value": 29.983
    },
    "mean": 29.983,
    "n": 1,
    "source": "fit_activity_durations"
   },
   "failure_probability": 0.0,
   "on_failure": "retry"
  },
  {
   "name": "/dm/drill",
   "eligible_resources": [
    "dm_2"
   ],
   "duration": {
    "family": "triang",
    "params": {
     "c": 0.5,
     "loc": 20.969,
     "scale": 14.954
    },
    "mean": 28.446,
    "n": 2,
    "source": "fit_activity_durations"
   },
   "failure_probability": 0.0,
   "on_failure": "retry"
  },
  {
   "name": "/dm/lower",
   "eligible_resources": [
    "dm_2"
   ],
   "duration": {
    "family": "triang",
    "params": {
     "c": 0.484211,
     "loc": 13.811,
     "scale": 0.095
    },
    "mean": 13.858,
    "n": 3,
    "source": "fit_activity_durations"
   },
   "failure_probability": 0.0,
   "on_failure": "retry"
  },
  {
   "name": "/hbw/get_empty_bucket",
   "eligible_resources": [
    "hbw_1"
   ],
   "duration": {
    "family": "empirical_quantiles",
    "params": {},
    "mean": 38.243,
    "n": 22,
    "source": "fit_activity_durations",
    "quantiles": [
     25.984,
     26.9936,
     33.964,
     34.38715,
     35.7082,
     36.42275,
     36.8549,
     37.08205,
     37.2972,
     37.3998,
     37.5145,
     38.34365,
     39.08,
     39.2948,
     39.3963,
     40.1325,
     40.4254,
     40.80775,
     40.8766,
     51.29565,
     54.018
    ],
    "quantile_probs": [
     0.0,
     0.05,
     0.1,
     0.15,
     0.2,
     0.25,
     0.3,
     0.35,
     0.4,
     0.45,
     0.5,
     0.55,
     0.6,
     0.65,
     0.7,
     0.75,
     0.8,
     0.85,
     0.9,
     0.95,
     1.0
    ]
   },
   "failure_probability": 0.0,
   "on_failure": "retry"
  },
  {
   "name": "/hbw/store",
   "eligible_resources": [
    "hbw_1"
   ],
   "duration": {
    "family": "empirical_quantiles",
    "params": {},
    "mean": 38.647,
    "n": 21,
    "source": "fit_activity_durations",
    "quantiles": [
     35.327,
     36.173,
     36.25,
     36.516,
     36.751,
     37.214,
     37.562,
     37.831,
     38.254,
     38.945,
     39.031,
     39.075,
     39.094,
     39.923,
     39.969,
     39.984,
     39.984,
     40.798,
     40.811,
     40.939,
     41.156
    ],
    "quantile_probs": [
     0.0,
     0.05,
     0.1,
     0.15,
     0.2,
     0.25,
     0.3,
     0.35,
     0.4,
     0.45,
     0.5,
     0.55,
     0.6,
     0.65,
     0.7,
     0.75,
     0.8,
     0.85,
     0.9,
     0.95,
     1.0
    ]
   },
   "failure_probability": 0.0,
   "on_failure": "retry"
  },
  {
   "name": "/hbw/store_empty_bucket",
   "eligible_resources": [
    "hbw_2"
   ],
   "duration": {
    "family": "empirical_quantiles",
    "params": {},
    "mean": 37.9827,
    "n": 23,
    "source": "fit_activity_durations",
    "quantiles": [
     32.126,
     32.3057,
     32.785,
     34.4766,
     34.6206,
     35.431,
     36.2804,
     36.4266,
     36.5288,
     36.7294,
     38.141,
     38.4184,
     40.081,
     40.0984,
     40.1362,
     40.3525,
     40.54,
     41.694,
     42.1996,
     44.0174,
     44.31
    ],
    "quantile_probs": [
     0.0,
     0.05,
     0.1,
     0.15,
     0.2,
     0.25,
     0.3,
     0.35,
     0.4,
     0.45,
     0.5,
     0.55,
     0.6,
     0.65,
     0.7,
     0.75,
     0.8,
     0.85,
     0.9,
     0.95,
     1.0
    ]
   },
   "failure_probability": 0.0417,
   "on_failure": "retry"
  },
  {
   "name": "/hbw/unload",
   "eligible_resources": [
    "hbw_2"
   ],
   "duration": {
    "family": "empirical_quantiles",
    "params": {},
    "mean": 40.6344,
    "n": 24,
    "source": "fit_activity_durations",
    "quantiles": [
     32.858,
     33.17865,
     34.8209,
     35.35035,
     36.0226,
     36.2695,
     36.407,
     37.3865,
     37.9114,
     38.00465,
     38.314,
     38.59865,
     39.881,
     40.8243,
     43.79,
     45.6015,
     46.443,
     47.9962,
     50.3584,
     51.378,
     52.115
    ],
    "quantile_probs": [
     0.0,
     0.05,
     0.1,
     0.15,
     0.2,
     0.25,
     0.3,
     0.35,
     0.4,
     0.45,
     0.5,
     0.55,
     0.6,
     0.65,
     0.7,
     0.75,
     0.8,
     0.85,
     0.9,
     0.95,
     1.0
    ]
   },
   "failure_probability": 0.1429,
   "on_failure": "retry"
  },
  {
   "name": "/hw/human_review",
   "eligible_resources": [
    "hw_1"
   ],
   "duration": {
    "family": "empirical_quantiles",
    "params": {},
    "mean": 19.9201,
    "n": 22,
    "source": "fit_activity_durations",
    "quantiles": [
     0.545,
     0.6597,
     0.822,
     1.3908,
     2.143,
     3.3855,
     4.1769,
     5.74735,
     6.9894,
     7.60155,
     8.43,
     9.56645,
     10.031,
     11.44605,
     22.645,
     27.499,
     37.126,
     54.62775,
     60.6315,
     62.84215,
     82.16
    ],
    "quantile_probs": [
     0.0,
     0.05,
     0.1,
     0.15,
     0.2,
     0.25,
     0.3,
     0.35,
     0.4,
     0.45,
     0.5,
     0.55,
     0.6,
     0.65,
     0.7,
     0.75,
     0.8,
     0.85,
     0.9,
     0.95,
     1.0
    ]
   },
   "failure_probability": 0.0,
   "on_failure": "retry"
  },
  {
   "name": "/mm/deburr",
   "eligible_resources": [
    "mm_1",
    "mm_2"
   ],
   "duration": {
    "family": "empirical_quantiles",
    "params": {},
    "mean": 14.2325,
    "n": 18,
    "source": "fit_activity_durations",
    "quantiles": [
     14.012,
     14.01455,
     14.029,
     14.04985,
     14.068,
     14.08125,
     14.0941,
     14.09495,
     14.1062,
     14.16165,
     14.2185,
     14.25225,
     14.2686,
     14.2951,
     14.2968,
     14.32175,
     14.3846,
     14.44935,
     14.4846,
     14.5142,
     14.674
    ],
    "quantile_probs": [
     0.0,
     0.05,
     0.1,
     0.15,
     0.2,
     0.25,
     0.3,
     0.35,
     0.4,
     0.45,
     0.5,
     0.55,
     0.6,
     0.65,
     0.7,
     0.75,
     0.8,
     0.85,
     0.9,
     0.95,
     1.0
    ]
   },
   "failure_probability": 0.0,
   "on_failure": "retry"
  },
  {
   "name": "/mm/drill",
   "eligible_resources": [
    "mm_2"
   ],
   "duration": {
    "family": "triang",
    "params": {
     "c": 0.963334,
     "loc": 5.093,
     "scale": 10.391
    },
    "mean": 11.8725,
    "n": 6,
    "source": "fit_activity_durations"
   },
   "failure_probability": 0.0,
   "on_failure": "retry"
  },
  {
   "name": "/mm/mill",
   "eligible_resources": [
    "mm_1",
    "mm_2"
   ],
   "duration": {
    "family": "empirical_quantiles",
    "params": {},
    "mean": 7.2902,
    "n": 13,
    "source": "fit_activity_durations",
    "quantiles": [
     5.094,
     5.1036,
     5.1126,
     5.1204,
     5.1238,
     5.125,
     5.1334,
     5.1424,
     5.1526,
     5.1612,
     5.169,
     5.226,
     5.2644,
     5.2656,
     5.2964,
     5.342,
     10.649,
     14.209,
     14.275,
     14.3782,
     14.5
    ],
    "quantile_probs": [
     0.0,
     0.05,
     0.1,
     0.15,
     0.2,
     0.25,
     0.3,
     0.35,
     0.4,
     0.45,
     0.5,
     0.55,
     0.6,
     0.65,
     0.7,
     0.75,
     0.8,
     0.85,
     0.9,
     0.95,
     1.0
    ]
   },
   "failure_probability": 0.0,
   "on_failure": "retry"
  },
  {
   "name": "/mm/transport_from_to",
   "eligible_resources": [
    "mm_2"
   ],
   "duration": {
    "family": "constant",
    "params": {
     "value": 12.279
    },
    "mean": 12.279,
    "n": 1,
    "source": "fit_activity_durations"
   },
   "failure_probability": 0.0,
   "on_failure": "retry"
  },
  {
   "name": "/ov/burn",
   "eligible_resources": [
    "ov_1",
    "ov_2"
   ],
   "duration": {
    "family": "empirical_quantiles",
    "params": {},
    "mean": 28.9276,
    "n": 24,
    "source": "fit_activity_durations",
    "quantiles": [
     20.871,
     20.9248,
     20.9873,
     21.03135,
     21.0432,
     21.06125,
     25.3517,
     26.0098,
     26.5082,
     26.58125,
     28.733,
     30.9127,
     30.9808,
     31.47515,
     31.5492,
     32.707,
     36.1124,
     36.3468,
     36.6154,
     40.78135,
     41.515
    ],
    "quantile_probs": [
     0.0,
     0.05,
     0.1,
     0.15,
     0.2,
     0.25,
     0.3,
     0.35,
     0.4,
     0.45,
     0.5,
     0.55,
     0.6,
     0.65,
     0.7,
     0.75,
     0.8,
     0.85,
     0.9,
     0.95,
     1.0
    ]
   },
   "failure_probability": 0.0,
   "on_failure": "retry"
  },
  {
   "name": "/ov/temper",
   "eligible_resources": [
    "ov_1"
   ],
   "duration": {
    "family": "empirical_quantiles",
    "params": {},
    "mean": 50.992,
    "n": 10,
    "source": "fit_activity_durations",
    "quantiles": [
     50.876,
     50.8895,
     50.903,
     50.91195,
     50.9196,
     50.92625,
     50.9321,
     50.9408,
     50.9552,
     50.96805,
     50.9685,
     50.96895,
     50.9874,
     51.0081,
     51.0339,
     51.06225,
     51.087,
     51.10725,
     51.1233,
     51.12465,
     51.126
    ],
    "quantile_probs": [
     0.0,
     0.05,
     0.1,
     0.15,
     0.2,
     0.25,
     0.3,
     0.35,
     0.4,
     0.45,
     0.5,
     0.55,
     0.6,
     0.65,
     0.7,
     0.75,
     0.8,
     0.85,
     0.9,
     0.95,
     1.0
    ]
   },
   "failure_probability": 0.2857,
   "on_failure": "retry"
  },
  {
   "name": "/pm/punch_gill",
   "eligible_resources": [
    "pm_1"
   ],
   "duration": {
    "family": "triang",
    "params": {
     "c": 0.5,
     "loc": 27.548,
     "scale": 0.389
    },
    "mean": 27.7425,
    "n": 2,
    "source": "fit_activity_durations"
   },
   "failure_probability": 0.0,
   "on_failure": "retry"
  },
  {
   "name": "/pm/punch_recesses",
   "eligible_resources": [
    "pm_1"
   ],
   "duration": {
    "family": "triang",
    "params": {
     "c": 0.666667,
     "loc": 23.627,
     "scale": 0.09
    },
    "mean": 23.677,
    "n": 3,
    "source": "fit_activity_durations"
   },
   "failure_probability": 0.0,
   "on_failure": "retry"
  },
  {
   "name": "/pm/punch_ribbing",
   "eligible_resources": [
    "pm_1"
   ],
   "duration": {
    "family": "triang",
    "params": {
     "c": 0.262993,
     "loc": 23.592,
     "scale": 7.985
    },
    "mean": 26.6382,
    "n": 4,
    "source": "fit_activity_durations"
   },
   "failure_probability": 0.0,
   "on_failure": "retry"
  },
  {
   "name": "/sm/sort",
   "eligible_resources": [
    "sm_1",
    "sm_2"
   ],
   "duration": {
    "family": "empirical_quantiles",
    "params": {},
    "mean": 10.4339,
    "n": 11,
    "source": "fit_activity_durations",
    "quantiles": [
     8.817,
     8.956,
     9.095,
     9.6255,
     10.156,
     10.2035,
     10.251,
     10.2585,
     10.266,
     10.3445,
     10.423,
     10.4305,
     10.438,
     10.4615,
     10.485,
     10.5555,
     10.626,
     11.313,
     12.0,
     12.108,
     12.216
    ],
    "quantile_probs": [
     0.0,
     0.05,
     0.1,
     0.15,
     0.2,
     0.25,
     0.3,
     0.35,
     0.4,
     0.45,
     0.5,
     0.55,
     0.6,
     0.65,
     0.7,
     0.75,
     0.8,
     0.85,
     0.9,
     0.95,
     1.0
    ]
   },
   "failure_probability": 0.0,
   "on_failure": "retry"
  },
  {
   "name": "/sm/transport",
   "eligible_resources": [
    "sm_1",
    "sm_2"
   ],
   "duration": {
    "family": "empirical_quantiles",
    "params": {},
    "mean": 16.6539,
    "n": 15,
    "source": "fit_activity_durations",
    "quantiles": [
     14.546,
     14.6496,
     14.7164,
     14.7545,
     14.786,
     14.8425,
     14.9736,
     15.2662,
     16.5938,
     17.475,
     17.531,
     17.6542,
     17.7618,
     17.8502,
     17.8936,
     17.907,
     17.9202,
     17.9629,
     18.0668,
     18.2058,
     18.378
    ],
    "quantile_probs": [
     0.0,
     0.05,
     0.1,
     0.15,
     0.2,
     0.25,
     0.3,
     0.35,
     0.4,
     0.45,
     0.5,
     0.55,
     0.6,
     0.65,
     0.7,
     0.75,
     0.8,
     0.85,
     0.9,
     0.95,
     1.0
    ]
   },
   "failure_probability": 0.0,
   "on_failure": "retry"
  },
  {
   "name": "/vgr/pick_up_and_transport",
   "eligible_resources": [
    "vgr_1",
    "vgr_2"
   ],
   "duration": {
    "family": "empirical_quantiles",
    "params": {},
    "mean": 34.5422,
    "n": 112,
    "source": "fit_activity_durations",
    "quantiles": [
     5.483,
     13.16735,
     19.3006,
     19.44705,
     19.6462,
     20.47775,
     21.0504,
     22.2242,
     35.8612,
     37.6381,
     38.2735,
     41.68415,
     43.5038,
     44.2409,
     44.9228,
     46.21625,
     47.0332,
     48.89155,
     50.4855,
     51.0751,
     53.231
    ],
    "quantile_probs": [
     0.0,
     0.05,
     0.1,
     0.15,
     0.2,
     0.25,
     0.3,
     0.35,
     0.4,
     0.45,
     0.5,
     0.55,
     0.6,
     0.65,
     0.7,
     0.75,
     0.8,
     0.85,
     0.9,
     0.95,
     1.0
    ]
   },
   "failure_probability": 0.0088,
   "on_failure": "retry"
  },
  {
   "name": "/wt/pick_up_and_transport",
   "eligible_resources": [
    "wt_1",
    "wt_2"
   ],
   "duration": {
    "family": "empirical_quantiles",
    "params": {},
    "mean": 27.1782,
    "n": 26,
    "source": "fit_activity_durations",
    "quantiles": [
     12.361,
     26.22225,
     26.2655,
     26.27725,
     26.283,
     26.3115,
     26.3275,
     26.36975,
     26.424,
     26.49175,
     26.5155,
     26.6195,
     27.36,
     29.61525,
     29.6475,
     29.66775,
     29.673,
     29.87325,
     29.882,
     29.8915,
     29.894
    ],
    "quantile_probs": [
     0.0,
     0.05,
     0.1,
     0.15,
     0.2,
     0.25,
     0.3,
     0.35,
     0.4,
     0.45,
     0.5,
     0.55,
     0.6,
     0.65,
     0.7,
     0.75,
     0.8,
     0.85,
     0.9,
     0.95,
     1.0
    ]
   },
   "failure_probability": 0.0,
   "on_failure": "retry"
  }
 ],
 "arrivals": {
  "model": "two_regime_bursts",
  "burst_size": {
   "family": "categorical",
   "values": [
    1,
    2,
    3,
    9
   ],
   "probs": [
    0.5385,
    0.2308,
    0.1538,
    0.0769
   ],
   "mean": 2.154,
   "n": 13,
   "source": "extract_inter_arrival_times"
  },
  "intra_burst_iat": {
   "family": "empirical_quantiles",
   "params": {},
   "mean": 1.3661,
   "n": 15,
   "source": "extract_inter_arrival_times",
   "quantiles": [
    0.734662,
    0.741509,
    0.765091,
    0.796699,
    0.80116,
    0.804718,
    0.810567,
    0.82305,
    0.83692,
    0.851327,
    0.866142,
    0.870021,
    0.905391,
    1.022057,
    1.484787,
    1.619657,
    1.773559,
    2.302902,
    2.694859,
    3.150011,
    3.719952
   ],
   "quantile_probs": [
    0.0,
    0.05,
    0.1,
    0.15,
    0.2,
    0.25,
    0.3,
    0.35,
    0.4,
    0.45,
    0.5,
    0.55,
    0.6,
    0.65,
    0.7,
    0.75,
    0.8,
    0.85,
    0.9,
    0.95,
    1.0
   ]
  },
  "inter_burst_gap": {
   "family": "empirical_quantiles",
   "params": {},
   "mean": 404.7661,
   "n": 12,
   "source": "extract_inter_arrival_times",
   "quantiles": [
    35.615614,
    35.694128,
    51.221945,
    136.271627,
    205.071125,
    245.432801,
    265.388144,
    268.33821,
    286.478666,
    310.315517,
    326.573129,
    341.751992,
    353.722598,
    368.589997,
    391.182177,
    405.676687,
    410.453991,
    532.512023,
    721.587613,
    1079.650834,
    1475.266862
   ],
   "quantile_probs": [
    0.0,
    0.05,
    0.1,
    0.15,
    0.2,
    0.25,
    0.3,
    0.35,
    0.4,
    0.45,
    0.5,
    0.55,
    0.6,
    0.65,
    0.7,
    0.75,
    0.8,
    0.85,
    0.9,
    0.95,
    1.0
   ]
  }
 }
}""")

RESOURCE_CAPACITIES = {r["name"]: int(r.get("capacity", 1)) for r in SPEC["resources"]}
SIMULATION_TIME = float(SPEC.get("window", {}).get("horizon_s", 3600.0))
ARRIVAL_RATE_SCALE = 1.0
FAILURES_ENABLED = True
MAX_ATTEMPTS = 20
CONCURRENCY_JOIN = "next"   # compiler semantics version, see case_process

COLUMNS = ["case_id", "variant", "activity", "resource", "case_arrival", "queue_enter",
           "time:timestamp", "operation_end_time", "lifecycle:state"]


def make_sampler(dist, rng):
    """Spec distribution -> zero-argument sampler (never negative)."""
    fam, p = dist["family"], dist.get("params", {})
    if fam == "constant":
        return lambda: float(p["value"])
    if fam == "categorical":
        v, pr = np.asarray(dist["values"], float), np.asarray(dist["probs"], float)
        return lambda: float(rng.choice(v, p=pr / pr.sum()))
    if fam == "empirical_quantiles":
        q, pr = np.asarray(dist["quantiles"], float), np.asarray(dist["quantile_probs"], float)
        return lambda: float(np.interp(rng.uniform(), pr, q))
    d = getattr(scipy.stats, fam)(**p)
    return lambda: max(0.0, float(d.rvs(random_state=rng)))


def run_single_replication(seed):
    random.seed(seed)
    np.random.seed(seed)
    rng = np.random.default_rng(seed)
    env = simpy.Environment()
    log = []

    cls_of = {r["name"]: r.get("resource_class", r["name"]) for r in SPEC["resources"]}
    cp = SPEC.get("control_policies", {}) or {}
    disc, prio = cp.get("queue_discipline", {}) or {}, cp.get("priority_order", {}) or {}
    res = {}
    for name, cap in RESOURCE_CAPACITIES.items():
        if disc.get(cls_of.get(name, name)) == "priority":
            res[name] = simpy.PriorityResource(env, capacity=int(cap))
        else:
            res[name] = simpy.Resource(env, capacity=int(cap))

    acts = {a["name"]: a for a in SPEC["activities"]}
    dur = {n: make_sampler(a["duration"], rng) for n, a in acts.items()}
    variants = SPEC["variants"]
    vprob = np.array([max(v.get("probability", 0.0), 0.0) for v in variants], float)
    vprob = vprob / vprob.sum() if vprob.sum() > 0 else np.full(len(variants), 1 / len(variants))

    def priority_of(resource, activity):
        order = prio.get(cls_of.get(resource, resource), [])
        return order.index(activity) if activity in order else len(order)

    def pick_resource(step, act):
        shares = {r: w for r, w in (step.get("resources") or {}).items() if r in res and w > 0}
        if shares:
            names = list(shares)
            w = np.array([shares[n] for n in names], float)
            return names[int(rng.choice(len(names), p=w / w.sum()))]
        elig = [r for r in act.get("eligible_resources", []) if r in res] or list(res)
        return min(elig, key=lambda r: (res[r].count + len(res[r].queue), rng.uniform()))

    def do_step(case, step):
        act = acts[step["activity"]]
        p_fail = float(act.get("failure_probability", 0.0)) if FAILURES_ENABLED else 0.0
        for _ in range(MAX_ATTEMPTS):
            r = pick_resource(step, act)
            q = env.now
            req = (res[r].request(priority=priority_of(r, act["name"]))
                   if isinstance(res[r], simpy.PriorityResource) else res[r].request())
            with req:
                yield req
                s = env.now
                yield env.timeout(dur[act["name"]]())
                e = env.now
            failed = rng.uniform() < p_fail
            log.append((case["id"], case["variant"], act["name"], r, case["arrival"], q, s, e,
                        "failure" if failed else "success"))
            if not failed:
                return True
            if act.get("on_failure", "retry") != "retry":
                return False
        return False

    def case_process(case, v, start_index=0):
        steps = v["steps"]
        exit_after = None
        if rng.uniform() < float(v.get("early_exit_probability", 0.0)):
            opts = v.get("early_exit_after_n_steps") or {}
            if opts:
                ks = list(opts)
                w = np.array([opts[k] for k in ks], float)
                exit_after = int(ks[int(rng.choice(len(ks), p=w / w.sum()))])
        background, done = [], 0
        for i in range(start_index, len(steps)):
            step = steps[i]
            if exit_after is not None and done >= exit_after:
                return
            if float(step.get("probability", 1.0)) < 1.0 and rng.uniform() > float(step["probability"]):
                continue
            # v2 ("next"): a background step overlaps only with the step(s) marked concurrent with
            # it; it is joined before the next step that is NOT concurrent_with_previous.
            # v1 ("end"): background steps were joined only before the last step of the case.
            if background and ((CONCURRENCY_JOIN == "next" and not step.get("concurrent_with_previous", False))
                               or i == len(steps) - 1):
                yield simpy.AllOf(env, background)
                background = []
            nxt_concurrent = i + 1 < len(steps) and steps[i + 1].get("concurrent_with_previous", False)
            if nxt_concurrent:
                background.append(env.process(do_step(case, step)))
                ok = True
            else:
                ok = yield env.process(do_step(case, step))
            if not ok:
                return
            done += 1

    counter = [0]

    def gated(case, v, start_index):
        with wip_gate.request() as token:
            yield token
            case["arrival"] = env.now
            yield env.process(case_process(case, v, start_index))

    def release(v=None, start_index=0):
        if v is None:
            v = variants[int(rng.choice(len(variants), p=vprob))]
        counter[0] += 1
        case = {"id": f"case_{counter[0]}", "variant": v["name"], "arrival": env.now}
        env.process(gated(case, v, start_index) if wip_gate is not None else case_process(case, v, start_index))

    arr = SPEC.get("arrivals", {}) or {}
    model = arr.get("model", "renewal")

    wip_gate = (simpy.Resource(env, capacity=int(arr["wip_cap"]))
                if model == "wip_controlled" and arr.get("wip_cap") else None)

    def arrivals():
        scale = float(ARRIVAL_RATE_SCALE)
        if arr.get("initial_burst"):
            k0 = max(1, int(round(make_sampler(arr["initial_burst"], rng)())))
            gap0 = make_sampler(arr["intra_burst_iat"], rng) if arr.get("intra_burst_iat") else (lambda: 1.0)
            for j in range(k0):
                release()
                yield env.timeout(gap0() / scale)
        if model in ("two_regime_bursts", "batch"):
            size, gap = make_sampler(arr["burst_size"], rng), make_sampler(arr["inter_burst_gap"], rng)
            intra = make_sampler(arr["intra_burst_iat"], rng) if arr.get("intra_burst_iat") else (lambda: 0.0)
            while True:
                k = max(1, int(round(size())))
                for j in range(k):
                    release()
                    if j < k - 1:
                        yield env.timeout(intra() / scale)
                yield env.timeout(gap() / scale)
        else:
            iat = make_sampler(arr["interarrival"], rng)
            while True:
                release()
                yield env.timeout(iat() / scale)

    # initial work in progress (no observed case ids are used)
    for c in (SPEC.get("initial_state", {}) or {}).get("cases_in_progress", []):
        v = next((x for x in variants if x["name"] == c.get("variant")), None)
        if v is None:
            continue
        idx = next((i for i, s in enumerate(v["steps"]) if s["activity"] == c.get("current_activity")), 0)
        release(v, idx)

    env.process(arrivals())
    env.run(until=SIMULATION_TIME)
    return pd.DataFrame(log, columns=COLUMNS)


if __name__ == "__main__":
    df = run_single_replication(1)
    print(df.groupby("activity").size().to_string())
    print("cases:", df["case_id"].nunique(), "rows:", len(df))
