"""Dry run of single_agent_experiment.py with a scripted fake model (no inference server)."""
import json
import sys

from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage

SIM = "RESOURCE_CAPACITIES={'m_1':1}\\nSIMULATION_TIME=10.0\\nARRIVAL_RATE_SCALE=1.0\\nFAILURES_ENABLED=True\\n"


class _ToolFake(GenericFakeChatModel):
    def bind_tools(self, tools, **kw):
        return self


def test_driver_end_to_end(tmp_path, monkeypatch):
    import single_agent_experiment as sae
    msgs = iter([
        AIMessage(content="", tool_calls=[{"name": "python", "id": "c1",
                                           "args": {"code": f"open('simulation.py','w').write(\"{SIM}\")\nimport pandas as pd\nlen(pd.read_csv('data/event_log.csv'))"}}]),
        AIMessage(content="Done: model written."),
    ])
    monkeypatch.setattr(sae.pipeline, "resolve_endpoint", lambda: {"base_url": "http://x/v1", "api_key": "k", "model": "fake"})
    monkeypatch.setattr(sae.pipeline, "make_model", lambda *a, **k: (_ToolFake(messages=msgs, disable_streaming=True), {"temperature": 0}))
    monkeypatch.setattr(sae.pipeline, "describe_model", lambda *a, **k: {})
    monkeypatch.setattr(sae.pipeline, "_generate_run_name", lambda: "dryrun")
    monkeypatch.setattr(sys, "argv", ["x", "-d", "data/fischertechnik_lab_C/block-C.csv", "--context", "notes"])
    import shutil, os
    try:
        try:
            sae.main()
        except SystemExit as e:
            assert e.code == 0
        rd = "output/fischertechnik_lab_C/dryrun"
        info = json.load(open(f"{rd}/experiment_results/run_info.json"))
        assert info["status"] == "success" and info["deliverable_written"]
        assert info["model_info"]["architecture"] == "single-agent"
        assert info["telemetry_totals"]["tool_calls"] == 1
        assert os.path.exists(f"{rd}/reports/simulation/simulation.py")
    finally:
        shutil.rmtree("output/fischertechnik_lab_C/dryrun", ignore_errors=True)


def test_driver_nudges_after_empty_reply(tmp_path, monkeypatch):
    import single_agent_experiment as sae
    msgs = iter([
        AIMessage(content=""),                      # premature empty stop -> harness continues
        AIMessage(content="", tool_calls=[{"name": "python", "id": "c1",
                                           "args": {"code": f"open('simulation.py','w').write(\"{SIM}\")"}}]),
        AIMessage(content="Done."),
    ])
    monkeypatch.setattr(sae.pipeline, "resolve_endpoint", lambda: {"base_url": "http://x/v1", "api_key": "k", "model": "fake"})
    monkeypatch.setattr(sae.pipeline, "make_model", lambda *a, **k: (_ToolFake(messages=msgs, disable_streaming=True), {}))
    monkeypatch.setattr(sae.pipeline, "describe_model", lambda *a, **k: {})
    monkeypatch.setattr(sae.pipeline, "_generate_run_name", lambda: "dryrun2")
    monkeypatch.setattr(sys, "argv", ["x", "-d", "data/fischertechnik_lab_C/block-C.csv", "--context", "n"])
    import shutil
    try:
        try:
            sae.main()
        except SystemExit:
            pass
        info = json.load(open("output/fischertechnik_lab_C/dryrun2/experiment_results/run_info.json"))
        assert info["deliverable_written"] and info["harness_continuations"] == 1
    finally:
        shutil.rmtree("output/fischertechnik_lab_C/dryrun2", ignore_errors=True)
