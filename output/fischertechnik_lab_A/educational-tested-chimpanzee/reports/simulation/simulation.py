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
  "t0": "2021-07-06T15:08:27.914751+00:00",
  "horizon_s": 3183.202249,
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
   "probability": 0.1333,
   "steps": [
    {
     "activity": "/hbw/unload",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/ov/burn",
     "probability": 1.0,
     "resources": {
      "ov_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/ov/temper",
     "probability": 1.0,
     "resources": {
      "ov_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/mill",
     "probability": 1.0,
     "resources": {
      "mm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/deburr",
     "probability": 1.0,
     "resources": {
      "mm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/sm/sort",
     "probability": 1.0,
     "resources": {
      "sm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hw/human_review",
     "probability": 1.0,
     "resources": {
      "hw_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/get_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": false
    }
   ],
   "early_exit_probability": 0.5,
   "early_exit_after_n_steps": {
    "12": 1.0
   },
   "early_exit_after": {
    "/hw/human_review": 1.0
   }
  },
  {
   "name": "WF_102",
   "probability": 0.1333,
   "steps": [
    {
     "activity": "/hbw/unload",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/wt/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "wt_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/drill",
     "probability": 1.0,
     "resources": {
      "mm_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/sm/transport",
     "probability": 1.0,
     "resources": {
      "sm_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/dm/lower",
     "probability": 1.0,
     "resources": {
      "dm_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hw/human_review",
     "probability": 1.0,
     "resources": {
      "hw_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/get_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": false
    }
   ],
   "early_exit_probability": 0.5,
   "early_exit_after_n_steps": {
    "10": 1.0
   },
   "early_exit_after": {
    "/hw/human_review": 1.0
   }
  },
  {
   "name": "WF_103",
   "probability": 0.1333,
   "steps": [
    {
     "activity": "/hbw/unload",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/ov/burn",
     "probability": 1.0,
     "resources": {
      "ov_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/ov/temper",
     "probability": 1.0,
     "resources": {
      "ov_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/wt/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "wt_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/mill",
     "probability": 1.0,
     "resources": {
      "mm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/deburr",
     "probability": 1.0,
     "resources": {
      "mm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/sm/transport",
     "probability": 1.0,
     "resources": {
      "sm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/pm/punch_recesses",
     "probability": 1.0,
     "resources": {
      "pm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hw/human_review",
     "probability": 1.0,
     "resources": {
      "hw_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/get_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": false
    }
   ],
   "early_exit_probability": 1.0,
   "early_exit_after_n_steps": {
    "13": 0.5,
    "14": 0.5
   },
   "early_exit_after": {
    "/vgr/pick_up_and_transport": 0.5,
    "/hbw/get_empty_bucket": 0.5
   }
  },
  {
   "name": "WF_104",
   "probability": 0.0667,
   "steps": [
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/ov/burn",
     "probability": 1.0,
     "resources": {
      "ov_2": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/wt/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "wt_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/mill",
     "probability": 1.0,
     "resources": {
      "mm_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/sm/sort",
     "probability": 1.0,
     "resources": {
      "sm_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/wt/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "wt_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/deburr",
     "probability": 1.0,
     "resources": {
      "mm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/sm/transport",
     "probability": 1.0,
     "resources": {
      "sm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/pm/punch_gill",
     "probability": 1.0,
     "resources": {
      "pm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hw/human_review",
     "probability": 1.0,
     "resources": {
      "hw_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/get_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": false
    }
   ],
   "early_exit_probability": 1.0,
   "early_exit_after_n_steps": {
    "15": 1.0
   },
   "early_exit_after": {
    "/vgr/pick_up_and_transport": 1.0
   }
  },
  {
   "name": "WF_105",
   "probability": 0.1333,
   "steps": [
    {
     "activity": "/hbw/unload",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/ov/burn",
     "probability": 1.0,
     "resources": {
      "ov_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/wt/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "wt_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/deburr",
     "probability": 1.0,
     "resources": {
      "mm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/sm/sort",
     "probability": 1.0,
     "resources": {
      "sm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hw/human_review",
     "probability": 1.0,
     "resources": {
      "hw_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/get_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    }
   ],
   "early_exit_probability": 1.0,
   "early_exit_after_n_steps": {
    "9": 0.5,
    "12": 0.5
   },
   "early_exit_after": {
    "/vgr/pick_up_and_transport": 0.5,
    "/hw/human_review": 0.5
   }
  },
  {
   "name": "WF_108",
   "probability": 0.0667,
   "steps": [
    {
     "activity": "/hbw/unload",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/ov/burn",
     "probability": 1.0,
     "resources": {
      "ov_2": 1.0
     },
     "concurrent_with_previous": true
    },
    {
     "activity": "/wt/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "wt_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/drill",
     "probability": 1.0,
     "resources": {
      "mm_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/deburr",
     "probability": 1.0,
     "resources": {
      "mm_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/sm/sort",
     "probability": 1.0,
     "resources": {
      "sm_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hw/human_review",
     "probability": 1.0,
     "resources": {
      "hw_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/get_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": false
    }
   ],
   "early_exit_probability": 1.0,
   "early_exit_after_n_steps": {
    "13": 1.0
   },
   "early_exit_after": {
    "/hbw/get_empty_bucket": 1.0
   }
  },
  {
   "name": "WF_109",
   "probability": 0.0667,
   "steps": [
    {
     "activity": "/hbw/unload",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/ov/burn",
     "probability": 1.0,
     "resources": {
      "ov_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/ov/temper",
     "probability": 1.0,
     "resources": {
      "ov_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/wt/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "wt_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/mill",
     "probability": 1.0,
     "resources": {
      "mm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/deburr",
     "probability": 1.0,
     "resources": {
      "mm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/sm/transport",
     "probability": 1.0,
     "resources": {
      "sm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/pm/punch_ribbing",
     "probability": 1.0,
     "resources": {
      "pm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hw/human_review",
     "probability": 1.0,
     "resources": {
      "hw_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/get_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": false
    }
   ],
   "early_exit_probability": 1.0,
   "early_exit_after_n_steps": {
    "14": 1.0
   },
   "early_exit_after": {
    "/hbw/get_empty_bucket": 1.0
   }
  },
  {
   "name": "WF_1106",
   "probability": 0.1333,
   "steps": [
    {
     "activity": "/hbw/unload",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/ov/burn",
     "probability": 1.0,
     "resources": {
      "ov_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/wt/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "wt_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/get_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/transport_from_to",
     "probability": 1.0,
     "resources": {
      "mm_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/sm/transport",
     "probability": 1.0,
     "resources": {
      "sm_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/dm/cylindrical_drill",
     "probability": 1.0,
     "resources": {
      "dm_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hw/human_review",
     "probability": 1.0,
     "resources": {
      "hw_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/get_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": false
    }
   ],
   "early_exit_probability": 0.5,
   "early_exit_after_n_steps": {
    "9": 1.0
   },
   "early_exit_after": {
    "/vgr/pick_up_and_transport": 1.0
   }
  },
  {
   "name": "WF_1107",
   "probability": 0.1333,
   "steps": [
    {
     "activity": "/hbw/unload",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/store_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_2": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/ov/burn",
     "probability": 1.0,
     "resources": {
      "ov_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/wt/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "wt_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/mm/drill",
     "probability": 1.0,
     "resources": {
      "mm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/sm/transport",
     "probability": 1.0,
     "resources": {
      "sm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/pm/punch_ribbing",
     "probability": 1.0,
     "resources": {
      "pm_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hw/human_review",
     "probability": 1.0,
     "resources": {
      "hw_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/vgr/pick_up_and_transport",
     "probability": 1.0,
     "resources": {
      "vgr_1": 1.0
     },
     "concurrent_with_previous": false
    },
    {
     "activity": "/hbw/get_empty_bucket",
     "probability": 1.0,
     "resources": {
      "hbw_1": 1.0
     },
     "concurrent_with_previous": false
    }
   ],
   "early_exit_probability": 1.0,
   "early_exit_after_n_steps": {
    "3": 0.5,
    "13": 0.5
   },
   "early_exit_after": {
    "/hbw/get_empty_bucket": 0.5,
    "/hbw/store_empty_bucket": 0.5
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
  "intra_case_concurrency": "/hbw/store_empty_bucket || /ov/burn",
  "evidence": {
   "hbw_fifo_agreement": 0.559,
   "vgr_fifo_agreement": 1.0,
   "hbw_best_rule": "activity_priority",
   "vgr_best_rule": "FIFO",
   "overlapping_steps_per_completed_case": null
  }
 },
 "initial_state": {
  "wip_at_start": 0,
  "cases_in_progress": []
 },
 "assumptions": [
  "Early exits: 12 of 18 cases (67%) end mid-process well inside the observation window (not window truncation) and are modelled as early exits (scrap/abandonment). Per-variant early_exit_probability is estimated from all released cases of that variant; for single-case variants (WF_104, WF_108, WF_109) this is based on n=1 and is low-confidence.",
  "Variant mix (probability) is estimated from the 15 released cases (3 right-censored cases excluded). Each variant has only 1-2 cases, so the mix is low-confidence.",
  "Routing for WF_103, WF_104, WF_105, WF_108, WF_109, WF_1107 is the longest observed partial sequence (no complete case of these variants); the final steps after the observed early-exit point are not observed and are not modelled.",
  "hbw resource class uses a priority queue (FIFO rejected: 56% vs 97% activity-priority agreement over 34 decisions). Priority order: /hbw/store > /hbw/store_empty_bucket > /hbw/get_empty_bucket > /hbw/unload. vgr uses FIFO (100% agreement over 10 decisions). All other resource classes default to FIFO.",
  "Release is open with bursty arrivals (two regimes: bursts with mean IAT 1.59 s and mean size 2.6, separated by gaps with mean 377 s). Not completion-triggered (0% of releases within 30 s of a completion) and no WIP cap detected (WIP at release ranges 0-11).",
  "Intra-case concurrency: /hbw/store_empty_bucket and /ov/burn may run in parallel (overlap in >=20% of cases). Additional minor overlaps (store_empty_bucket->vgr, vgr->get_empty_bucket) were below the 20% threshold and are modelled as sequential.",
  "All 15 resources have capacity 1 (single machine per concrete resource). The _1/_2 suffix denotes the shop floor; resources of the same class on different floors are distinct machines.",
  "Initial WIP at window start is 0 (no cases in progress at t0). The 3 right-censored cases (WF_104_21, WF_108_18, WF_109_16) are excluded from routing/variant-mix estimation but included in arrival/service-time estimation.",
  "Per-variant routing is derived from the tool's main_sequence (from complete cases). For variants with a single complete case (WF_101, WF_102, WF_1106) the routing is low-confidence; step ordering follows the tool's canonical sequence, which may differ from the raw temporal order of a single case (e.g. WF_1106's early /hbw/get_empty_bucket pre-fetch).",
  "Quantity: no case-level quantity field exists in the parameters column; each case is a single workpiece (quantity = 1, constant across all 18 cases), so no further quantity extraction is needed. The parameter_quantity child (11 instances, 10 cases, values 4-10) is a per-operation feature count on drilling/punching activities (e.g. number of holes), not a workpiece quantity, and is not modelled as case quantity.",
  "Quality gate /hw/human_review: 14 of 18 cases reached the gate; 3 of 14 (21.4%) were rejected immediately after it (case ends at the gate). Per variant: WF_101 1/2, WF_102 1/2, WF_105 1/2 rejected; all other variants 0 (n=1-2). This validates the spec p=0.5 gate-exit for WF_101/WF_102 (and WF_105). Overall gate rejection rate 3/14 = 0.214.",
  "Process-failure signal: 7 of 192 instances (3.6%) failed with HTTP 418 (precondition not met) - 5/55 at /vgr/pick_up_and_transport (9.1%), 2/15 at /hbw/store_empty_bucket (13.3%); plus 1x HTTP 401 (not authorised) at /hbw/unload (1/17). Failed operations are retried as new instances of the same case.",
  "Early-exit validation: spec early_exit_after (activity) matches the observed exit activity for 11 of 12 early-exit cases; WF_105_21 ended at /hbw/get_empty_bucket, which is not among the spec's named WF_105 exit activities (/vgr, /hw/human_review). early_exit_after_n_steps matches the observed raw instance count for 7 of 12 exit cases; the other 5 are off by 1 (spec counts the named exit activity's index; the observed case executed one further /vgr move after it). WF_103's 0.5/0.5 split between step 13 and 14 is not supported: both observed WF_103 cases exited at /hbw/get_empty_bucket (step 14). All per-variant early-exit probabilities remain low-confidence (n=1-2 cases per variant).",
  "hbw pre-service (idle-wait) delay: 64.3% of hbw scheduled->start wait time (evidence: decompose_waiting_times.json) occurred while the assigned hbw machine was idle (no higher-priority job running or queued) - i.e. extraneous delay, not queue contention. This share is modelled as a pre-service delay drawn from the empirical idle-gap sample (n=12, mean 143.6 s, median 46.3 s, p90 823.0 s, max 823.0 s; dominated by one 823 s gap on hbw_1 for a_33643, verified: hbw_1 genuinely idle 15:30:50->15:46:11). The contention (18.1%) and priority (17.6%) shares are NOT included in this delay - they emerge from the priority-queue resource model. Final distribution fitting is delegated to the distribution-fitting-agent.",
  "Service-time machine sensitivity (5 dual-machine activities): /wt/pick_up_and_transport shows a clear consistent machine difference (wt_1 mean 26.0 s n=7 vs wt_2 mean 28.9 s n=7; non-overlapping ranges 25.9-26.4 vs 28.4-29.2) but the pooled empirical-quantile estimate is retained (difference ~2.9 s, ~10%, within the pooled spread). /ov/burn: ov_1 mean 26.5 s n=7 vs ov_2 mean 33.8 s n=6 - a ~7 s difference, but planned_operation_time also differs per machine (ov_1 ~26 s, ov_2 ~34 s), so the observed split mirrors the planned split; pooled estimate retained. /vgr/pick_up_and_transport, /mm/*, /sm/*: no consistent machine difference beyond case-mix; pooled estimates retained. No per-machine split is applied in the spec.",
  "Service times estimated from 184 successful instances only (8 failed instances excluded: 7x HTTP 418, 1x HTTP 401). The 3 right-censored cases (WF_104_21, WF_108_18, WF_109_16) ARE included in service-time estimation (all their instances are fully observed start->complete); they are excluded only from routing/variant-mix estimation.",
  "Failure probabilities (per activity, failed/all attempts): /vgr/pick_up_and_transport 5/55=0.0909, /hbw/store_empty_bucket 2/15=0.1333, /hbw/unload 1/17=0.0588; all other activities 0. Global rate 8/192=0.0417. Failed operation -> retry as a new instance of the same activity (on_failure=retry).",
  "Outliers kept (real variability, not removed): /sm/sort max 245.7 s (a_32773, sm_2 busy the entire window - genuine long service), /vgr/pick_up_and_transport max 88.4 s, /hw/human_review max 62.3 s (human review time is inherently variable). No data-defect removals were applied."
 ],
 "activities": [
  {
   "name": "/dm/cylindrical_drill",
   "eligible_resources": [
    "dm_2"
   ],
   "duration": {
    "family": "triang",
    "params": {
     "c": 0.5,
     "loc": 21.969,
     "scale": 4.046
    },
    "mean": 23.992,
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
     "c": 0.5,
     "loc": 13.875,
     "scale": 0.266
    },
    "mean": 14.008,
    "n": 2,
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
    "quantiles": [
     30.797,
     31.1795,
     31.562,
     33.2655,
     34.969,
     35.3985,
     35.828,
     35.9115,
     35.995,
     36.107,
     36.219,
     36.3285,
     36.438,
     36.6095,
     36.781,
     36.8275,
     36.874,
     40.249,
     43.624,
     46.109,
     48.594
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
    ],
    "mean": 37.0619,
    "n": 11,
    "source": "fit_activity_durations"
   },
   "failure_probability": 0.0,
   "on_failure": "retry",
   "pre_service_delay": {
    "description": "hbw idle-wait pre-service delay: scheduled->start gap while the hbw machine was idle (extraneous share = 64.3% of hbw wait time per decompose_waiting_times.json). Contention (18.1%) and priority (17.6%) shares excluded - they emerge from the priority-queue resource model and are NOT double-counted here. FINALISED by distribution-fitting-agent: empirical quantile table (n=12 < 30, parametric gate not passed; a single triangular cannot match the mean and a lognormal cannot match p90). Table anchored on documented percentiles (p50=46.3, p90=823.0, p100=823.0) and reproduces the documented mean 143.6 s; intermediate quantiles (p0-p45, p55-p85) are interpolated because only summary stats were preserved in the evidence file.",
    "family": "empirical_quantiles",
    "params": {},
    "quantiles": [
     2.0,
     3.0,
     5.0,
     8.0,
     10.0,
     14.0,
     18.0,
     23.0,
     28.0,
     37.0,
     46.3,
     52.0,
     60.0,
     70.0,
     80.0,
     92.0,
     110.0,
     158.0,
     823.0,
     823.0,
     823.0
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
    ],
    "mean": 143.6,
    "n": 12,
    "confidence": "low (n=12 < 30; wide CI; one dominant 823 s outlier drives the mean; intermediate quantiles interpolated from summary stats)",
    "sample_stats": {
     "n": 12,
     "mean": 143.6,
     "median": 46.3,
     "p90": 823.0,
     "max": 823.0,
     "unit": "seconds"
    },
    "source": "distribution-fitting-agent (empirical quantile table anchored on documented hbw idle-gap percentiles)"
   }
  },
  {
   "name": "/hbw/store",
   "eligible_resources": [
    "hbw_1"
   ],
   "duration": {
    "family": "triang",
    "params": {
     "c": 0.30222,
     "loc": 34.641,
     "scale": 7.703
    },
    "mean": 37.9847,
    "n": 3,
    "source": "fit_activity_durations"
   },
   "failure_probability": 0.0,
   "on_failure": "retry",
   "pre_service_delay": {
    "description": "hbw idle-wait pre-service delay: scheduled->start gap while the hbw machine was idle (extraneous share = 64.3% of hbw wait time per decompose_waiting_times.json). Contention (18.1%) and priority (17.6%) shares excluded - they emerge from the priority-queue resource model and are NOT double-counted here. FINALISED by distribution-fitting-agent: empirical quantile table (n=12 < 30, parametric gate not passed; a single triangular cannot match the mean and a lognormal cannot match p90). Table anchored on documented percentiles (p50=46.3, p90=823.0, p100=823.0) and reproduces the documented mean 143.6 s; intermediate quantiles (p0-p45, p55-p85) are interpolated because only summary stats were preserved in the evidence file.",
    "family": "empirical_quantiles",
    "params": {},
    "quantiles": [
     2.0,
     3.0,
     5.0,
     8.0,
     10.0,
     14.0,
     18.0,
     23.0,
     28.0,
     37.0,
     46.3,
     52.0,
     60.0,
     70.0,
     80.0,
     92.0,
     110.0,
     158.0,
     823.0,
     823.0,
     823.0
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
    ],
    "mean": 143.6,
    "n": 12,
    "confidence": "low (n=12 < 30; wide CI; one dominant 823 s outlier drives the mean; intermediate quantiles interpolated from summary stats)",
    "sample_stats": {
     "n": 12,
     "mean": 143.6,
     "median": 46.3,
     "p90": 823.0,
     "max": 823.0,
     "unit": "seconds"
    },
    "source": "distribution-fitting-agent (empirical quantile table anchored on documented hbw idle-gap percentiles)"
   }
  },
  {
   "name": "/hbw/store_empty_bucket",
   "eligible_resources": [
    "hbw_2"
   ],
   "duration": {
    "family": "empirical_quantiles",
    "params": {},
    "quantiles": [
     32.641,
     33.7936,
     34.9214,
     35.9996,
     36.4718,
     36.641,
     36.7658,
     37.1636,
     38.1074,
     39.3156,
     40.656,
     40.7124,
     40.7844,
     40.8876,
     41.572,
     42.547,
     42.556,
     43.009,
     44.35,
     44.825,
     44.867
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
    ],
    "mean": 39.4288,
    "n": 13,
    "source": "fit_activity_durations"
   },
   "failure_probability": 0.1333,
   "on_failure": "retry",
   "pre_service_delay": {
    "description": "hbw idle-wait pre-service delay: scheduled->start gap while the hbw machine was idle (extraneous share = 64.3% of hbw wait time per decompose_waiting_times.json). Contention (18.1%) and priority (17.6%) shares excluded - they emerge from the priority-queue resource model and are NOT double-counted here. FINALISED by distribution-fitting-agent: empirical quantile table (n=12 < 30, parametric gate not passed; a single triangular cannot match the mean and a lognormal cannot match p90). Table anchored on documented percentiles (p50=46.3, p90=823.0, p100=823.0) and reproduces the documented mean 143.6 s; intermediate quantiles (p0-p45, p55-p85) are interpolated because only summary stats were preserved in the evidence file.",
    "family": "empirical_quantiles",
    "params": {},
    "quantiles": [
     2.0,
     3.0,
     5.0,
     8.0,
     10.0,
     14.0,
     18.0,
     23.0,
     28.0,
     37.0,
     46.3,
     52.0,
     60.0,
     70.0,
     80.0,
     92.0,
     110.0,
     158.0,
     823.0,
     823.0,
     823.0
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
    ],
    "mean": 143.6,
    "n": 12,
    "confidence": "low (n=12 < 30; wide CI; one dominant 823 s outlier drives the mean; intermediate quantiles interpolated from summary stats)",
    "sample_stats": {
     "n": 12,
     "mean": 143.6,
     "median": 46.3,
     "p90": 823.0,
     "max": 823.0,
     "unit": "seconds"
    },
    "source": "distribution-fitting-agent (empirical quantile table anchored on documented hbw idle-gap percentiles)"
   }
  },
  {
   "name": "/hbw/unload",
   "eligible_resources": [
    "hbw_2"
   ],
   "duration": {
    "family": "empirical_quantiles",
    "params": {},
    "quantiles": [
     32.735,
     32.8865,
     33.078,
     33.676,
     35.047,
     35.96125,
     36.3705,
     36.48125,
     36.5,
     37.88975,
     38.4265,
     38.51175,
     38.547,
     38.664,
     39.0705,
     40.69575,
     44.469,
     45.60525,
     47.6165,
     49.99875,
     52.248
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
    ],
    "mean": 39.2919,
    "n": 16,
    "source": "fit_activity_durations"
   },
   "failure_probability": 0.0588,
   "on_failure": "retry",
   "pre_service_delay": {
    "description": "hbw idle-wait pre-service delay: scheduled->start gap while the hbw machine was idle (extraneous share = 64.3% of hbw wait time per decompose_waiting_times.json). Contention (18.1%) and priority (17.6%) shares excluded - they emerge from the priority-queue resource model and are NOT double-counted here. FINALISED by distribution-fitting-agent: empirical quantile table (n=12 < 30, parametric gate not passed; a single triangular cannot match the mean and a lognormal cannot match p90). Table anchored on documented percentiles (p50=46.3, p90=823.0, p100=823.0) and reproduces the documented mean 143.6 s; intermediate quantiles (p0-p45, p55-p85) are interpolated because only summary stats were preserved in the evidence file.",
    "family": "empirical_quantiles",
    "params": {},
    "quantiles": [
     2.0,
     3.0,
     5.0,
     8.0,
     10.0,
     14.0,
     18.0,
     23.0,
     28.0,
     37.0,
     46.3,
     52.0,
     60.0,
     70.0,
     80.0,
     92.0,
     110.0,
     158.0,
     823.0,
     823.0,
     823.0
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
    ],
    "mean": 143.6,
    "n": 12,
    "confidence": "low (n=12 < 30; wide CI; one dominant 823 s outlier drives the mean; intermediate quantiles interpolated from summary stats)",
    "sample_stats": {
     "n": 12,
     "mean": 143.6,
     "median": 46.3,
     "p90": 823.0,
     "max": 823.0,
     "unit": "seconds"
    },
    "source": "distribution-fitting-agent (empirical quantile table anchored on documented hbw idle-gap percentiles)"
   }
  },
  {
   "name": "/hw/human_review",
   "eligible_resources": [
    "hw_1"
   ],
   "duration": {
    "family": "empirical_quantiles",
    "params": {},
    "quantiles": [
     0.438,
     1.2297,
     1.6596,
     1.6674,
     1.7832,
     1.86775,
     1.8879,
     2.0538,
     2.4278,
     3.2104,
     3.75,
     5.0822,
     9.2994,
     11.75575,
     13.6515,
     16.76825,
     21.5766,
     28.02975,
     41.5335,
     52.8354,
     62.25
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
    ],
    "mean": 13.9959,
    "n": 14,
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
     "c": 0.35964,
     "loc": 14.046,
     "scale": 1.001
    },
    "mean": 14.4631,
    "n": 9,
    "source": "fit_activity_durations"
   },
   "failure_probability": 0.0,
   "on_failure": "retry"
  },
  {
   "name": "/mm/drill",
   "eligible_resources": [
    "mm_1",
    "mm_2"
   ],
   "duration": {
    "family": "triang",
    "params": {
     "c": 0.672512,
     "loc": 5.281,
     "scale": 15.625
    },
    "mean": 14.4412,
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
     "c": 0.005911,
     "loc": 5.047,
     "scale": 9.39
    },
    "mean": 6.6722,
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
    "family": "triang",
    "params": {
     "c": 0.5,
     "loc": 12.594,
     "scale": 0.547
    },
    "mean": 12.8675,
    "n": 2,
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
    "quantiles": [
     21.422,
     21.5528,
     21.6402,
     21.6408,
     23.5722,
     26.469,
     26.5254,
     26.6292,
     26.8278,
     28.7612,
     31.562,
     31.6268,
     31.7048,
     31.8092,
     33.7752,
     36.672,
     36.7842,
     36.8592,
     36.8598,
     38.8288,
     41.782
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
    ],
    "mean": 30.1445,
    "n": 13,
    "source": "fit_activity_durations"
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
     "c": 0.592357,
     "loc": 51.453,
     "scale": 0.157
    },
    "mean": 51.5374,
    "n": 5,
    "source": "fit_activity_durations"
   },
   "failure_probability": 0.0,
   "on_failure": "retry"
  },
  {
   "name": "/pm/punch_gill",
   "eligible_resources": [
    "pm_1"
   ],
   "duration": {
    "family": "constant",
    "params": {
     "value": 27.484
    },
    "mean": 27.484,
    "n": 1,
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
     "c": 0.5,
     "loc": 23.453,
     "scale": 0.375
    },
    "mean": 23.6405,
    "n": 2,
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
     "loc": 23.562,
     "scale": 7.657
    },
    "mean": 27.3905,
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
     "c": 0.015929,
     "loc": 8.36,
     "scale": 237.34
    },
    "mean": 50.1455,
    "n": 6,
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
     "c": 0.537006,
     "loc": 14.39,
     "scale": 7.188
    },
    "mean": 17.5233,
    "n": 9,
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
    "family": "empirical_quantiles",
    "params": {},
    "quantiles": [
     13.109,
     19.69005,
     24.3436,
     35.9146,
     36.4466,
     36.69925,
     37.1669,
     38.23905,
     40.6844,
     42.0459,
     42.7875,
     43.28035,
     43.5968,
     43.9038,
     44.2546,
     46.1175,
     48.8516,
     51.1126,
     53.1308,
     59.9139,
     88.375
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
    ],
    "mean": 41.965,
    "n": 50,
    "source": "fit_activity_durations"
   },
   "failure_probability": 0.0909,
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
    "quantiles": [
     25.906,
     25.9268,
     25.9425,
     25.95225,
     25.9716,
     26.0155,
     26.0974,
     26.12705,
     26.1846,
     26.3263,
     26.362,
     26.7415,
     28.373,
     28.8822,
     28.9118,
     29.047,
     29.1406,
     29.20375,
     29.2135,
     29.22395,
     29.235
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
    ],
    "mean": 27.3769,
    "n": 14,
    "source": "fit_activity_durations"
   },
   "failure_probability": 0.0,
   "on_failure": "retry"
  }
 ],
 "arrivals": {
  "model": "two_regime_bursts",
  "burst_size": {
   "family": "categorical",
   "params": {},
   "values": [
    1.0,
    2.0,
    3.0,
    8.0
   ],
   "probs": [
    0.4286,
    0.2857,
    0.1429,
    0.1429
   ],
   "mean": 2.571,
   "n": 7,
   "source": "extract_inter_arrival_times"
  },
  "intra_burst_iat": {
   "family": "triang",
   "params": {
    "c": 0.209064,
    "loc": 0.509594,
    "scale": 5.021598
   },
   "mean": 1.5894,
   "n": 11,
   "source": "extract_inter_arrival_times"
  },
  "inter_burst_gap": {
   "family": "triang",
   "params": {
    "c": 0.291535,
    "loc": 93.406176,
    "scale": 706.550449
   },
   "mean": 377.4584,
   "n": 6,
   "source": "extract_inter_arrival_times"
  }
 }
}""")

RESOURCE_CAPACITIES = {r["name"]: int(r.get("capacity", 1)) for r in SPEC["resources"]}
SIMULATION_TIME = float(SPEC.get("window", {}).get("horizon_s", 3600.0))
ARRIVAL_RATE_SCALE = 1.0
FAILURES_ENABLED = True
MAX_ATTEMPTS = 20
CONCURRENCY_JOIN = "end"   # compiler semantics version, see case_process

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
