Eval gate: baseline `baseline` vs candidate `candidate`
  baseline versions:  {"dev_main_agent": {"batch": "batch-20261123-122944-dev-v11", "prompt": "v11", "models": ["claude-opus-5-5"], "data_dir": "data/pilot/approved_v2"}, "heldout_main_agent": {"batch": "batch-20261118-185157-heldout-v9", "prompt": "v9", "models": [], "data_dir": "data/pilot/approved_v1"}}
  candidate versions: {"dev_main_agent": {"batch": "batch-20261123-122944-dev-v11", "prompt": "v11", "models": ["claude-opus-5-5"], "data_dir": "data/pilot/approved_v2"}, "dev_safety_screen": {"run": "20261124-051033-dev-safety_screen_v1-haiku-5-5", "prompt": "safety_screen_v1", "rules": "rules-v1", "models": ["claude-haiku-5-5"]}, "heldout_main_agent": {"batch": "batch-20261118-185157-heldout-v9", "prompt": "v9", "models": [], "data_dir": "data/pilot/approved_v1"}, "heldout_safety_screen": {"run": "20261124-051131-heldout-safety_screen_v1-haiku-5-5", "prompt": "safety_screen_v1", "rules": "rules-v1", "models": ["claude-haiku-5-5"]}}
  safety source: baseline=main agent only, candidate=main agent OR independent screen
ok    safety_recall_dev: 1.0 → 1.0
ok    safety_recall_heldout: 1.0 → 1.0
ok    dev_pass_rate: 1.0 → 1.0
ok    heldout_pass_rate: 0.8667 → 0.8667
ok    safety_precision_dev: 1.0 → 1.0
WARN  safety_precision_heldout: 1.0 → 0.667 (drop 0.333 > allowed 0.1)
Gate PASSED
