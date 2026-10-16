"""Binding tool evidence: overriding a discovered spec element needs a logged justification."""
import json
import shutil

from src.genai4simpy_agent.spec import SpecStore, make_spec_tools
from src.genai4simpy_agent.spec_drafting import spec_evidence_deviations

RUN = "output/fischertechnik_lab_A/eager-nice-cow/reports"


def _store(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    root = __import__("pathlib").Path(__file__).resolve().parents[1]
    shutil.copytree(root / RUN / "evidence", tmp_path / "rep" / "evidence")
    logged = []
    st = SpecStore("rep", guard=lambda s: spec_evidence_deviations(s, "rep/evidence"),
                   decision_logger=lambda d, j, src: logged.append((d, j, src)))
    spec = json.load(open(root / RUN / "simulation_spec.json"))
    return st, spec, logged


def test_override_needs_justification(tmp_path, monkeypatch):
    st, spec, logged = _store(tmp_path, monkeypatch)
    w = {t.name: t for t in make_spec_tools(st, "topology-analysis-agent")}["write_spec_section"]
    no_exit = [{**v, "early_exit_probability": 0.0, "early_exit_after_n_steps": {}} for v in spec["variants"]]
    out = w.invoke({"section": "variants", "content": no_exit})
    assert out.startswith("Rejected") and "early_exit_probability" in out
    assert st.get("variants") is None
    out = w.invoke({"section": "variants", "content": no_exit, "justification": "context: absence = truncation",
                    "justification_source": "context_file"})
    assert out.startswith("Section 'variants' written")
    assert logged and all(src == "context_file" for _, _, src in logged)
    assert any(a.startswith("[evidence override, source=context_file]") for a in st.get("assumptions"))


def test_evidence_consistent_write_passes(tmp_path, monkeypatch):
    st, spec, logged = _store(tmp_path, monkeypatch)
    w = {t.name: t for t in make_spec_tools(st, "topology-analysis-agent")}["write_spec_section"]
    assert w.invoke({"section": "resources", "content": spec["resources"]}).startswith("Section 'resources' written")
    assert not logged
