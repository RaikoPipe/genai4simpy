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
  "t0": "2021-06-25T16:48:38.711729+00:00",
  "horizon_s": 2586.728271,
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
   "probability": 0.1538,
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
   ],
   "early_exit_probability": 0.5,
   "early_exit_after_n_steps": {
    "10": 1.0
   },
   "early_exit_after": {
    "/vgr/pick_up_and_transport": 1.0
   }
  },
  {
   "name": "WF_102",
   "probability": 0.2308,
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
    "8": 1.0
   },
   "early_exit_after": {
    "/vgr/pick_up_and_transport": 1.0
   }
  },
  {
   "name": "WF_103",
   "probability": 0.1538,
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
   "early_exit_probability": 0.5,
   "early_exit_after_n_steps": {
    "10": 1.0
   },
   "early_exit_after": {
    "/sm/transport": 1.0
   }
  },
  {
   "name": "WF_104",
   "probability": 0.0769,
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
   "name": "WF_105",
   "probability": 0.0769,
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
   "probability": 0.0769,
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
    }
   ],
   "early_exit_probability": 1.0,
   "early_exit_after_n_steps": {
    "11": 1.0
   },
   "early_exit_after": {
    "/hw/human_review": 1.0
   }
  },
  {
   "name": "WF_109",
   "probability": 0.0769,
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
    }
   ],
   "early_exit_probability": 1.0,
   "early_exit_after_n_steps": {
    "13": 1.0
   },
   "early_exit_after": {
    "/hw/human_review": 1.0
   }
  },
  {
   "name": "WF_1106",
   "probability": 0.0769,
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
     "activity": "/vgr/pick_up_and_transport",
     "resources": {
      "vgr_1": 1.0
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
     "activity": "/hbw/store",
     "resources": {
      "hbw_1": 1.0
     }
    }
   ]
  },
  {
   "name": "WF_1107",
   "probability": 0.0769,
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
    }
   ],
   "early_exit_probability": 1.0,
   "early_exit_after_n_steps": {
    "9": 1.0
   },
   "early_exit_after": {
    "/vgr/pick_up_and_transport": 1.0
   }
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
  "intra_case_concurrency": "/hbw/store_empty_bucket || /ov/burn; /hbw/store_empty_bucket || /vgr/pick_up_and_transport",
  "evidence": {
   "hbw_fifo_agreement": 0.423,
   "vgr_fifo_agreement": 1.0,
   "hbw_best_rule": "case_age",
   "vgr_best_rule": "FIFO",
   "overlapping_steps_per_completed_case": null
  }
 },
 "initial_state": {
  "wip_at_start": 0
 },
 "activities": [
  {
   "name": "/dm/drill",
   "eligible_resources": [
    "dm_2"
   ],
   "duration": {
    "family": "constant",
    "params": {
     "value": 35.75
    },
    "mean": 35.75,
    "n": 1,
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
     "c": 0.758065,
     "loc": 13.703,
     "scale": 0.186
    },
    "mean": 13.812,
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
    "family": "triang",
    "params": {
     "c": 0.439197,
     "loc": 32.611,
     "scale": 15.435
    },
    "mean": 39.2574,
    "n": 7,
    "source": "fit_activity_durations"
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
    "family": "triang",
    "params": {
     "c": 0.618053,
     "loc": 31.518,
     "scale": 10.059
    },
    "mean": 37.1796,
    "n": 7,
    "source": "fit_activity_durations"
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
    "mean": 37.7068,
    "n": 13,
    "source": "fit_activity_durations",
    "quantiles": [
     32.287,
     32.4802,
     32.9716,
     34.0594,
     35.1028,
     36.124,
     36.1246,
     36.1876,
     36.3754,
     36.5436,
     36.702,
     37.593,
     38.543,
     39.611,
     40.155,
     40.437,
     40.587,
     40.953,
     41.751,
     42.885,
     44.187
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
   "name": "/hbw/unload",
   "eligible_resources": [
    "hbw_2"
   ],
   "duration": {
    "family": "empirical_quantiles",
    "params": {},
    "mean": 39.7767,
    "n": 13,
    "source": "fit_activity_durations",
    "quantiles": [
     32.655,
     32.805,
     33.271,
     34.369,
     34.747,
     34.765,
     35.647,
     36.2446,
     36.2734,
     37.139,
     38.423,
     38.4416,
     38.4754,
     38.5396,
     41.3562,
     45.549,
     45.6216,
     46.758,
     50.022,
     51.3668,
     51.752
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
   "name": "/hw/human_review",
   "eligible_resources": [
    "hw_1"
   ],
   "duration": {
    "family": "triang",
    "params": {
     "c": 0.225933,
     "loc": 1.095,
     "scale": 85.968
    },
    "mean": 32.5283,
    "n": 9,
    "source": "fit_activity_durations"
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
    "family": "triang",
    "params": {
     "c": 0.245564,
     "loc": 13.92,
     "scale": 1.409
    },
    "mean": 14.4037,
    "n": 9,
    "source": "fit_activity_durations"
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
     "c": 0.992352,
     "loc": 5.199,
     "scale": 10.068
    },
    "mean": 12.7115,
    "n": 4,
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
    "family": "triang",
    "params": {
     "c": 0.017963,
     "loc": 5.138,
     "scale": 9.297
    },
    "mean": 6.778,
    "n": 6,
    "source": "fit_activity_durations"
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
     "value": 12.326
    },
    "mean": 12.326,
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
    "mean": 28.9835,
    "n": 13,
    "source": "fit_activity_durations",
    "quantiles": [
     20.832,
     20.9508,
     21.0462,
     21.0948,
     23.0598,
     25.983,
     26.319,
     26.5844,
     26.7086,
     26.7568,
     26.767,
     29.1874,
     30.8282,
     30.9098,
     31.187,
     31.562,
     34.2722,
     36.1786,
     36.4774,
     38.6714,
     41.813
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
    "family": "triang",
    "params": {
     "c": 0.857143,
     "loc": 50.889,
     "scale": 0.203
    },
    "mean": 51.012,
    "n": 5,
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
    "family": "constant",
    "params": {
     "value": 23.702
    },
    "mean": 23.702,
    "n": 1,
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
     "c": 0.5,
     "loc": 23.499,
     "scale": 12.268
    },
    "mean": 29.633,
    "n": 2,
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
    "family": "triang",
    "params": {
     "c": 0.391753,
     "loc": 8.903,
     "scale": 3.395
    },
    "mean": 10.39,
    "n": 5,
    "source": "fit_activity_durations"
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
    "family": "triang",
    "params": {
     "c": 0.448429,
     "loc": 14.843,
     "scale": 3.597
    },
    "mean": 16.5649,
    "n": 8,
    "source": "fit_activity_durations"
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
    "family": "triang",
    "params": {
     "c": 0.883407,
     "loc": 5.636436,
     "scale": 48.841074
    },
    "mean": 36.6718,
    "n": 46,
    "source": "fit_activity_durations"
   },
   "failure_probability": 0.0612,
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
    "mean": 27.881,
    "n": 14,
    "source": "fit_activity_durations",
    "quantiles": [
     25.781,
     26.0982,
     26.3008,
     26.3697,
     26.3846,
     26.3945,
     26.4036,
     26.4094,
     26.4242,
     26.4606,
     26.476,
     26.99855,
     29.2326,
     29.92045,
     29.9211,
     29.92175,
     29.9368,
     29.96075,
     29.9835,
     30.0073,
     30.032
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
    3,
    6
   ],
   "probs": [
    0.25,
    0.5,
    0.25
   ],
   "mean": 3.25,
   "n": 4,
   "source": "extract_inter_arrival_times"
  },
  "intra_burst_iat": {
   "family": "triang",
   "params": {
    "c": 0.023122,
    "loc": 0.614947,
    "scale": 8.832085
   },
   "mean": 1.8015,
   "n": 9,
   "source": "extract_inter_arrival_times"
  },
  "inter_burst_gap": {
   "family": "triang",
   "params": {
    "c": 0.997403,
    "loc": 384.784639,
    "scale": 456.897381
   },
   "mean": 688.9874,
   "n": 3,
   "source": "extract_inter_arrival_times"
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
