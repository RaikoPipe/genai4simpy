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
     "concurrent_with_previous": true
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
     "concurrent_with_previous": true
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
     "concurrent_with_previous": true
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
     "concurrent_with_previous": true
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
     "concurrent_with_previous": true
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
     "concurrent_with_previous": true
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
     "concurrent_with_previous": true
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
     "concurrent_with_previous": true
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
     "concurrent_with_previous": true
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
     "concurrent_with_previous": true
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
     "concurrent_with_previous": true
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
  "intra_case_concurrency": "/hbw/store_empty_bucket || /ov/burn; /hbw/store_empty_bucket || /vgr/pick_up_and_transport; /vgr/pick_up_and_transport || /hbw/get_empty_bucket",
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
  "Window 2021-07-06 15:08:27.9 -> 16:01:31.1 UTC (3183.2 s); 18 cases, 192 activity instances, 184 success / 8 failure (7x HTTP 418 precondition not met, 1x HTTP 401 not authorised).",
  "Censoring: 3 right-censored cases (WF_104_21, WF_108_18, WF_109_16) end at the window edge and are excluded from routing/variant-mix estimation; no left-censored cases; initial WIP at window start = 0.",
  "12 cases stop mid-process well inside the window without the terminal activity /hbw/store; these are modelled as early exits (scrap/abandonment), not window truncation. Early-exit probabilities per variant are estimated from 1-2 cases each and are LOW CONFIDENCE (flagged).",
  "Only 3 of 18 cases reach the terminal activity /hbw/store; per-variant main sequences for WF_103, WF_104, WF_105, WF_108, WF_109, WF_1107 are the longest observed partial sequences (no complete case) and are LOW CONFIDENCE.",
  "Machine assignment is deterministic per step position, not a random pool: the executing machine's floor suffix (_1/_2) follows the floor of the previous step (verified 13/13 ov/burn, 6/6 mm/mill, 4/4 mm/drill, 9/9 mm/deburr, 6/6 sm/sort, 9/9 sm/transport, 14/14 wt). Exception: /vgr/pick_up_and_transport always runs first on vgr_2 (16/16) and on vgr_1 for all subsequent occurrences (40/54 suffix matches; all 14 mismatches are vgr_2->vgr_1). The spec's per-step fixed resources encode this rule.",
  "Queue discipline: hbw class uses activity priority (learned order /hbw/store > /hbw/store_empty_bucket > /hbw/get_empty_bucket > /hbw/unload; 97.1% agreement vs 55.9% FIFO over 34 decision points); vgr class is FIFO (100% over 10 decision points); all other resource classes have no contention (100% extraneous waiting) and are modelled FIFO.",
  "Release control: open (no WIP cap, no completion trigger; 0% of releases within 30 s of a completion) but bursty - 7 bursts of size 1-8 (mean 2.57, burst IAT mean 1.59 s) separated by gaps (mean 377.5 s, 6 gaps). Model arrivals as burst/gap process, not a single exponential IAT.",
  "Intra-case concurrency: next step is requested before the previous one releases its resource in a material share of cases (0.72 overlapping steps/case overall, 1.67 in completed cases). Modelled concurrent pairs: (/hbw/store_empty_bucket, /ov/burn), (/hbw/store_empty_bucket, /vgr/pick_up_and_transport), (/vgr/pick_up_and_transport, /hbw/get_empty_bucket).",
  "Retries/failures: 8 failed instances (7x 418, 1x 401) are NOT re-attempted as new instances of the same activity in the log; the case either continues with the next workflow step (e.g. WF_109_15, WF_103_30 continue to /hbw/get_empty_bucket after a failed /vgr/pick_up_and_transport) or the case ends at the failure. Failure handling is therefore modelled as: on failure the case proceeds to its next step or terminates (early exit), with no automatic retry loop. Failure probabilities fitted in Phase 4 (see activities section).",
  "Waiting-time decomposition: 64.4% of all waiting is extraneous (resource idle while case waits - hand-off/transport/release delay); contention 20.2%, prioritization 15.4%. hbw shows the largest waits (mean 289 s, p90 924 s) driven by /hbw/unload (mean 609 s).",
  "planned_operation_time is the nominal duration; observed service time = operation_end_time - start-row timestamp. No preemption observed (no instance is interrupted and resumed).",
  "Resource-split decision (Phase 4, plan 1.2): dual-machine activities are pooled per activity because the spec schema has no per-resource duration field. /vgr/pick_up_and_transport: vgr_1 42.64 s (n=32) vs vgr_2 40.76 s (n=18), mean diff 4.6% < 30% (KS p=0.031, no visible shift) -> pooled. /ov/burn: ov_1 27.21 s (n=8) vs ov_2 34.85 s (n=5), diff 28.1% < 30%, KS p=0.079 -> pooled. /wt/pick_up_and_transport: wt_1 26.09 s (n=8) vs wt_2 29.09 s (n=6), non-overlapping ranges, KS p=0.0007, per-resource planned 22 vs 27 s -> a real split exists but is NOT modelled (schema limitation); pooled constant 27.377 s used, so wt_1 is slightly over-estimated and wt_2 slightly under-estimated. /sm/transport: sm_1 19.92 s (n=5) vs sm_2 14.53 s (n=4), diff 37.1% > 30%, KS p=0.016 -> real split, NOT modelled (schema limitation); pooled empirical used. /sm/sort: sm_1 11.70 s (n=4) vs sm_2 127.03 s (n=2), KS p=0.933 (no rejection, driven by the single 245.7 s outlier) -> pooled. mm_1/mm_2 sub-samples for /mm/mill, /mm/drill, /mm/deburr are n<=1 on one machine -> no split check possible, pooled.",
  "Per-variant service-time comparison (Phase 4, plan 1.3): only /vgr/pick_up_and_transport has variant cells with n>=4 (8 variants); max deviation from the pooled mean is +17.6% (WF_105) / -17.5% (WF_108, WF_1106), all < 30% -> no variant split. The other 5 deep activities (/hbw/unload, /hbw/store_empty_bucket, /ov/burn, /wt/pick_up_and_transport, /hw/human_review) have no variant cell with n>=4, so no variant comparison is statistically supportable; pooled per activity.",
  "/hbw/unload distribution choice: AIC nominally favours 3-parameter gamma (AIC 87.5) over shifted exponential (AIC 92.2), but the gamma MLE (a=0.906, loc=32.735, scale=5.577) implies CV=1.05 vs the observed CV=0.148 (a ~7x over-dispersion, mean 37.79 vs 39.29 s) - a small-sample location-parameter overfit. The shifted exponential (loc=32.735, scale=6.557, CV=0.167, KS p=0.707) matches both mean and CV, so it is retained as the better descriptive fit."
 ],
 "activities": [
  {
   "name": "/vgr/pick_up_and_transport",
   "eligible_resources": [
    "vgr_1",
    "vgr_2"
   ],
   "duration": {
    "family": "lognorm",
    "params": {
     "s": 0.10226,
     "loc": -80.56316,
     "scale": 121.88709
    },
    "mean": 41.965,
    "n": 50,
    "source": "run_python AIC fit (lognorm AIC 394.18, KS p=0.061; gamma AIC 394.33, KS p=0.063; uniform AIC 432.10 / expon AIC 436.23 rejected by KS p<0.001); vgr_1/vgr_2 pooled (means 42.64 vs 40.76 s, diff 4.6% < 30%, KS p=0.031 but no visible shift). Param key renamed sigma->s for scipy.stats.lognorm compatibility (value unchanged).",
    "confidence": "high",
    "bootstrap_mean_ci95": [
     38.566,
     45.547
    ]
   },
   "failure_probability": 0.1053,
   "on_failure": "none",
   "failure_ci95": [
    0.0403,
    0.1962
   ],
   "failure_basis": "5 failures / 55 attempts, Beta(1,1) posterior mean (f+1)/(n+2); all 5 are HTTP 418"
  },
  {
   "name": "/hbw/unload",
   "eligible_resources": [
    "hbw_2"
   ],
   "duration": {
    "family": "expon",
    "params": {
     "loc": 32.735,
     "scale": 6.5569
    },
    "mean": 39.292,
    "n": 16,
    "source": "run_python AIC fit: shifted-expon AIC 92.18 (KS p=0.707) vs gamma AIC 87.47 (KS p=0.172) - the gamma MLE (a=0.906, loc=32.735, scale=5.577) implies CV=1.05 vs observed CV=0.148 (7x over-dispersion, mean 37.79 vs 39.29 s) - a small-sample loc overfit; shifted-expon (loc=32.735, scale=6.557, CV=0.167) matches mean and CV, so it is retained (see assumptions)",
    "confidence": "high",
    "bootstrap_mean_ci95": [
     36.766,
     42.198
    ]
   },
   "failure_probability": 0.1053,
   "on_failure": "none",
   "failure_ci95": [
    0.0138,
    0.2729
   ],
   "failure_basis": "1 failure / 17 attempts, Beta(1,1) posterior mean; HTTP 401 (WF_108_18, censored 0.016 s, excluded from fitting)"
  },
  {
   "name": "/hbw/store_empty_bucket",
   "eligible_resources": [
    "hbw_2"
   ],
   "duration": {
    "family": "uniform",
    "params": {
     "loc": 32.641,
     "scale": 12.226
    },
    "mean": 39.429,
    "n": 13,
    "source": "run_python AIC fit (uniform AIC 65.09, KS p=0.644; lognorm AIC 70.91, KS p=0.798; gamma AIC 70.99, KS p=0.764; expon AIC 75.79, KS p=0.258)",
    "confidence": "high",
    "bootstrap_mean_ci95": [
     37.523,
     41.328
    ]
   },
   "failure_probability": 0.1765,
   "on_failure": "none",
   "failure_ci95": [
    0.0405,
    0.3835
   ],
   "failure_basis": "2 failures / 15 attempts, Beta(1,1) posterior mean; both HTTP 418"
  },
  {
   "name": "/wt/pick_up_and_transport",
   "eligible_resources": [
    "wt_1",
    "wt_2"
   ],
   "duration": {
    "family": "constant",
    "params": {
     "value": 27.377
    },
    "mean": 27.377,
    "n": 14,
    "source": "run_python: pooled deterministic check FAILS (pooled obs 27.377 s vs pooled planned 24.14 s = +13.4% > 10%), so constant = pooled observed mean. Real wt_1/wt_2 split exists (wt_1 26.09 s n=8 vs wt_2 29.09 s n=6, non-overlapping ranges, KS p=0.0007; per-resource planned 22 vs 27 s) but spec schema has no per-resource duration, so pooled constant used; split documented in assumptions",
    "confidence": "high"
   },
   "failure_probability": 0.0625,
   "on_failure": "none",
   "failure_ci95": [
    0.0017,
    0.218
   ],
   "failure_basis": "0 failures / 14 attempts, Beta(1,1) posterior mean"
  },
  {
   "name": "/hw/human_review",
   "eligible_resources": [
    "hw_1"
   ],
   "duration": {
    "family": "gamma",
    "params": {
     "a": 0.67207,
     "loc": 0.438,
     "scale": 19.18061
    },
    "mean": 13.996,
    "n": 14,
    "source": "run_python AIC fit (gamma AIC 74.24, KS p=0.371; lognorm AIC 96.81, KS p=0.828; expon AIC 101.00, KS p=0.068; uniform AIC 115.47, KS p=0.001 rejected); CV 1.37, high human variability, outlier 62.25 s kept",
    "confidence": "high",
    "bootstrap_mean_ci95": [
     5.242,
     23.701
    ]
   },
   "failure_probability": 0.0625,
   "on_failure": "none",
   "failure_ci95": [
    0.0017,
    0.218
   ],
   "failure_basis": "0 failures / 14 attempts, Beta(1,1) posterior mean"
  },
  {
   "name": "/ov/burn",
   "eligible_resources": [
    "ov_1",
    "ov_2"
   ],
   "duration": {
    "family": "uniform",
    "params": {
     "loc": 21.422,
     "scale": 20.36
    },
    "mean": 30.144,
    "n": 13,
    "source": "run_python AIC fit (uniform AIC 78.35, KS p=0.488; expon AIC 82.31, KS p=0.456; lognorm AIC 85.04, KS p=0.869; gamma AIC 85.06, KS p=0.861); ov_1/ov_2 pooled (means 27.21 vs 34.85 s, diff 28.1% < 30%, KS p=0.079)",
    "confidence": "high",
    "bootstrap_mean_ci95": [
     26.989,
     33.659
    ]
   },
   "failure_probability": 0.0667,
   "on_failure": "none",
   "failure_ci95": [
    0.0018,
    0.2316
   ],
   "failure_basis": "0 failures / 13 attempts, Beta(1,1) posterior mean"
  },
  {
   "name": "/hbw/get_empty_bucket",
   "eligible_resources": [
    "hbw_1"
   ],
   "duration": {
    "family": "expon",
    "params": {
     "loc": 30.797,
     "scale": 6.2649
    },
    "mean": 37.062,
    "n": 11,
    "source": "run_python AIC fit (expon AIC 62.37, KS p=0.212; gamma AIC 62.61, KS p=0.459; lognorm AIC 62.83, KS p=0.444; uniform AIC 63.34, KS p=0.008 rejected); far-fence outliers 30.797/43.624/48.594 s kept",
    "confidence": "high",
    "bootstrap_mean_ci95": [
     34.597,
     39.875
    ]
   },
   "failure_probability": 0.0769,
   "on_failure": "none",
   "failure_ci95": [
    0.0021,
    0.2646
   ],
   "failure_basis": "0 failures / 11 attempts, Beta(1,1) posterior mean"
  },
  {
   "name": "/mm/deburr",
   "eligible_resources": [
    "mm_1",
    "mm_2"
   ],
   "duration": {
    "family": "constant",
    "params": {
     "value": 14.111
    },
    "mean": 14.111,
    "n": 9,
    "source": "run_python deterministic check PASSED (obs mean 14.463 s deviates +2.5% from planned mean 14.111 s and CV 0.025 < 0.15) -> constant = planned value per policy 3.2 (planned varies 14/15 s across instances, mean 14.111); mm_1/mm_2 pooled (14.49 vs 14.24 s)",
    "confidence": "medium"
   },
   "failure_probability": 0.0909,
   "on_failure": "none",
   "failure_ci95": [
    0.0025,
    0.3085
   ],
   "failure_basis": "0 failures / 9 attempts, Beta(1,1) posterior mean"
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
    "quantiles": [
     14.39,
     14.4152,
     14.4404,
     14.4874,
     14.5562,
     14.625,
     14.6374,
     14.6498,
     15.3748,
     16.8124,
     18.25,
     18.6124,
     18.9748,
     19.2076,
     19.3108,
     19.414,
     20.1236,
     20.8332,
     21.266,
     21.422,
     21.578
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
    "mean": 17.5233,
    "n": 9,
    "source": "run_python empirical (3<=n<10), 21-pt linear quantiles of the 9 observed values; resource split documented in assumptions (sm_1 19.92 s n=5 vs sm_2 14.53 s n=4, diff 37.1% > 30%, KS p=0.016) but spec schema has no per-resource duration, so pooled empirical used",
    "confidence": "medium"
   },
   "failure_probability": 0.0909,
   "on_failure": "none",
   "failure_ci95": [
    0.0025,
    0.3085
   ],
   "failure_basis": "0 failures / 9 attempts, Beta(1,1) posterior mean"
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
    "quantiles": [
     5.047,
     5.0508,
     5.0545,
     5.0582,
     5.062,
     5.066,
     5.07,
     5.074,
     5.078,
     5.0902,
     5.1025,
     5.1148,
     5.127,
     5.1658,
     5.2045,
     5.2432,
     5.282,
     7.5708,
     9.8595,
     12.1482,
     14.437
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
    "mean": 6.6722,
    "n": 6,
    "source": "run_python empirical (3<=n<10), 21-pt linear quantiles of the 6 observed values; mm_1/mm_2 pooled (mm_2 has n=1, 14.437 s, kept)",
    "confidence": "medium"
   },
   "failure_probability": 0.125,
   "on_failure": "none",
   "failure_ci95": [
    0.0036,
    0.4096
   ],
   "failure_basis": "0 failures / 6 attempts, Beta(1,1) posterior mean"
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
    "quantiles": [
     8.36,
     8.4148,
     8.4695,
     8.5242,
     8.579,
     9.3523,
     10.1255,
     10.8988,
     11.672,
     11.9062,
     12.1405,
     12.3748,
     12.609,
     12.945,
     13.281,
     13.617,
     13.953,
     71.8897,
     129.8265,
     187.7632,
     245.7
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
    "mean": 50.1455,
    "n": 6,
    "source": "run_python empirical (3<=n<10), 21-pt linear quantiles of the 6 observed values; sm_1/sm_2 pooled (sm_2 n=2, mean 127.0 s, KS p=0.933, no split); far-fence outlier 245.7 s kept (no documented defect)",
    "confidence": "medium"
   },
   "failure_probability": 0.125,
   "on_failure": "none",
   "failure_ci95": [
    0.0036,
    0.4096
   ],
   "failure_basis": "0 failures / 6 attempts, Beta(1,1) posterior mean"
  },
  {
   "name": "/ov/temper",
   "eligible_resources": [
    "ov_1"
   ],
   "duration": {
    "family": "constant",
    "params": {
     "value": 56.0
    },
    "mean": 56.0,
    "n": 5,
    "source": "run_python deterministic check PASSED (obs mean 51.537 s deviates -8.0% from planned 56 s and CV 0.001 < 0.15) -> constant = planned value per policy 3.2 (observed range 51.45-51.61 s, planned is a conservative bound)",
    "confidence": "medium"
   },
   "failure_probability": 0.1429,
   "on_failure": "none",
   "failure_ci95": [
    0.0042,
    0.4593
   ],
   "failure_basis": "0 failures / 5 attempts, Beta(1,1) posterior mean"
  },
  {
   "name": "/mm/drill",
   "eligible_resources": [
    "mm_1",
    "mm_2"
   ],
   "duration": {
    "family": "empirical_quantiles",
    "params": {},
    "quantiles": [
     5.281,
     6.8161,
     8.3512,
     9.8863,
     11.4214,
     12.9565,
     14.4916,
     15.5424,
     15.6246,
     15.7068,
     15.789,
     15.8712,
     15.9534,
     16.0356,
     16.5473,
     17.2738,
     18.0002,
     18.7266,
     19.4531,
     20.1796,
     20.906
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
    "mean": 14.4412,
    "n": 4,
    "source": "run_python empirical (3<=n<10), 21-pt linear quantiles of the 4 observed values; mm_1/mm_2 pooled (mm_1 n=1, 20.906 s, sub-sample too small for split check)",
    "confidence": "medium"
   },
   "failure_probability": 0.1667,
   "on_failure": "none",
   "failure_ci95": [
    0.0051,
    0.5218
   ],
   "failure_basis": "0 failures / 4 attempts, Beta(1,1) posterior mean"
  },
  {
   "name": "/hbw/store",
   "eligible_resources": [
    "hbw_1"
   ],
   "duration": {
    "family": "empirical_quantiles",
    "params": {},
    "quantiles": [
     34.641,
     34.8738,
     35.1066,
     35.3394,
     35.5722,
     35.805,
     36.0378,
     36.2706,
     36.5034,
     36.7362,
     36.969,
     37.5065,
     38.044,
     38.5815,
     39.119,
     39.6565,
     40.194,
     40.7315,
     41.269,
     41.8065,
     42.344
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
    "mean": 37.9847,
    "n": 3,
    "source": "run_python empirical (3<=n<10), 21-pt linear quantiles of the 3 observed values; deviates -17.4% from planned 46 s so not deterministic",
    "confidence": "medium"
   },
   "failure_probability": 0.2,
   "on_failure": "none",
   "failure_ci95": [
    0.0063,
    0.6024
   ],
   "failure_basis": "0 failures / 3 attempts, Beta(1,1) posterior mean"
  },
  {
   "name": "/dm/cylindrical_drill",
   "eligible_resources": [
    "dm_2"
   ],
   "duration": {
    "family": "constant",
    "params": {
     "value": 23.992
    },
    "mean": 23.992,
    "n": 2,
    "source": "run_python fixed mean (n<3); deviates -49.0% from planned 47 s (planned not trustworthy here)",
    "confidence": "low"
   },
   "failure_probability": 0.25,
   "on_failure": "none",
   "failure_ci95": [
    0.0084,
    0.7076
   ],
   "failure_basis": "0 failures / 2 attempts, Beta(1,1) posterior mean"
  },
  {
   "name": "/dm/lower",
   "eligible_resources": [
    "dm_2"
   ],
   "duration": {
    "family": "constant",
    "params": {
     "value": 14.0
    },
    "mean": 14.0,
    "n": 2,
    "source": "run_python deterministic check PASSED (obs mean 14.008 s deviates +0.1% from planned 14 s and CV 0.013 < 0.15) -> constant = planned value per policy 3.2; n<3 so low confidence",
    "confidence": "low"
   },
   "failure_probability": 0.25,
   "on_failure": "none",
   "failure_ci95": [
    0.0084,
    0.7076
   ],
   "failure_basis": "0 failures / 2 attempts, Beta(1,1) posterior mean"
  },
  {
   "name": "/mm/transport_from_to",
   "eligible_resources": [
    "mm_2"
   ],
   "duration": {
    "family": "constant",
    "params": {
     "value": 12.0
    },
    "mean": 12.0,
    "n": 2,
    "source": "run_python deterministic check PASSED (obs mean 12.868 s deviates +7.2% from planned 12 s and CV 0.030 < 0.15) -> constant = planned value per policy 3.2; n<3 so low confidence",
    "confidence": "low"
   },
   "failure_probability": 0.25,
   "on_failure": "none",
   "failure_ci95": [
    0.0084,
    0.7076
   ],
   "failure_basis": "0 failures / 2 attempts, Beta(1,1) posterior mean"
  },
  {
   "name": "/pm/punch_recesses",
   "eligible_resources": [
    "pm_1"
   ],
   "duration": {
    "family": "constant",
    "params": {
     "value": 23.641
    },
    "mean": 23.641,
    "n": 2,
    "source": "run_python fixed mean (n<3); deviates -39.4% from planned 39 s",
    "confidence": "low"
   },
   "failure_probability": 0.25,
   "on_failure": "none",
   "failure_ci95": [
    0.0084,
    0.7076
   ],
   "failure_basis": "0 failures / 2 attempts, Beta(1,1) posterior mean"
  },
  {
   "name": "/pm/punch_ribbing",
   "eligible_resources": [
    "pm_1"
   ],
   "duration": {
    "family": "constant",
    "params": {
     "value": 27.391
    },
    "mean": 27.391,
    "n": 2,
    "source": "run_python fixed mean (n<3); deviates -29.8% from planned 39 s",
    "confidence": "low"
   },
   "failure_probability": 0.25,
   "on_failure": "none",
   "failure_ci95": [
    0.0084,
    0.7076
   ],
   "failure_basis": "0 failures / 2 attempts, Beta(1,1) posterior mean"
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
    "source": "run_python fixed value (single observation); deviates -21.5% from planned 35 s",
    "confidence": "low"
   },
   "failure_probability": 0.3333,
   "on_failure": "none",
   "failure_ci95": [
    0.0126,
    0.8419
   ],
   "failure_basis": "0 failures / 1 attempt, Beta(1,1) posterior mean"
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
   "source": "extract_inter_arrival_times (18 case release times, 7 bursts at 90 s threshold); empirical categorical per plan 3.4",
   "confidence": "medium",
   "bootstrap_mean_ci95": [
    1.29,
    4.58
   ]
  },
  "intra_burst_iat": {
   "family": "empirical_quantiles",
   "params": {},
   "quantiles": [
    0.509594,
    0.575105,
    0.640615,
    0.664057,
    0.687498,
    0.750211,
    0.812923,
    0.85458,
    0.896236,
    0.901069,
    0.905903,
    1.195332,
    1.484762,
    1.570263,
    1.655765,
    1.827914,
    2.000064,
    2.179526,
    2.358989,
    3.945091,
    5.531192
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
   "mean": 1.5894,
   "n": 11,
   "source": "extract_inter_arrival_times; 21-pt linear quantiles of the 11 observed intra-burst IATs (values 0.510-5.531 s); empirical resampling per plan 3.4",
   "confidence": "medium",
   "bootstrap_mean_ci95": [
    0.91,
    2.46
   ]
  },
  "inter_burst_gap": {
   "family": "empirical_quantiles",
   "params": {},
   "quantiles": [
    93.406176,
    139.109888,
    280.906176,
    317.874716,
    633.496824,
    799.956625
   ],
   "quantile_probs": [
    0.0,
    0.2,
    0.4,
    0.6,
    0.8,
    1.0
   ],
   "mean": 377.4584,
   "n": 6,
   "source": "extract_inter_arrival_times; 6-pt empirical quantiles of the 6 observed inter-burst gaps (values 93.406/139.110/280.906/317.875/633.497/799.957 s); empirical resampling per plan 3.4 (n=6 too small for parametric). Secondary option (NOT default): lognormal fit shape=0.7608, scale=289.441 (loc=0), median 289.4 s, mean 386.6 s, KS p=0.966 (no power at n=6)",
   "confidence": "low",
   "bootstrap_mean_ci95": [
    177.3,
    599.0
   ],
   "bootstrap_median_ci95": [
    116.3,
    716.7
   ]
  },
  "notes": "Burst segmentation threshold 90 s (plan's ~300 s is the median gap, not the threshold; any threshold in (5.53, 93.41] s reproduces the same structure: 7 bursts, 11 intra-burst IATs, 6 gaps). All 18 cases included, incl. 3 right-censored (release times fully observed in window; plan section 2). Empirical resampling per plan section 3.4 (n=6-7 too small for parametric fits). Confidence: burst_size medium (n=7), intra_burst_iat medium (n=11), inter_burst_gap low (n=6). Bootstrap 95% CIs (1000 resamples): burst size mean [1.29, 4.58], intra mean [0.91, 2.46] s, gap mean [177.3, 599.0] s, gap median [116.3, 716.7] s.",
  "first_release_offset_s": 0.0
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
