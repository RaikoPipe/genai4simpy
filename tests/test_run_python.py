from src.genai4simpy_agent.tools import make_run_python


def test_run_python_executes_with_project_interpreter(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("SECRET_API_KEY", "x")
    rp = make_run_python(timeout=60, work_dir="wf")
    out = rp.invoke({"code": "import os, pandas; print('ok', os.getcwd().endswith('wf'), 'SECRET_API_KEY' in os.environ)"})
    assert out.strip() == "ok True False", out


def test_spec_store_parallel_writes(tmp_path, monkeypatch):
    import json
    from concurrent.futures import ThreadPoolExecutor
    from src.genai4simpy_agent.spec import SpecStore
    monkeypatch.chdir(tmp_path)
    st = SpecStore("rep")
    secs = ["assumptions"] * 20 + ["resources"] * 20
    def put(i_sec):
        i, sec = i_sec
        st.put(sec, [f"a{i}"] if sec == "assumptions" else [{"name": f"r{i}", "resource_class": "r"}], "t")
    with ThreadPoolExecutor(8) as ex:
        list(ex.map(put, enumerate(secs)))
    spec = json.load(open(st.path))
    assert {"assumptions", "resources"} <= set(spec)


def test_telemetry_counts_streamed_usage(tmp_path, monkeypatch):
    import json, os
    from langchain_core.messages import AIMessageChunk
    from src.telemetry import Telemetry
    monkeypatch.setenv("GENAI_SKIP_DEFAULT_INIT", "1")
    monkeypatch.setenv("LLM_BASE_URL", "http://localhost:1/v1"); monkeypatch.setenv("LLM_SKIP_HEALTHCHECK", "1")
    import agent
    model, _ = agent.make_model("x", "http://localhost:1/v1", "k")
    assert model.stream_usage is True          # usage must be requested for streamed responses
    tel = Telemetry(str(tmp_path))
    tel.model_start("r1")
    tel.model_end("r1", "coder", AIMessageChunk(content="", usage_metadata={
        "input_tokens": 100, "output_tokens": 40, "total_tokens": 140,
        "output_token_details": {"reasoning": 30}}))
    tel.close()
    t = json.load(open(os.path.join(tmp_path, "telemetry.json")))["totals"]
    assert (t["input_tokens"], t["output_tokens"], t["reasoning_tokens"]) == (100, 40, 30)


def test_run_dir_backend_maps_absolute_paths(tmp_path, monkeypatch):
    monkeypatch.setenv("GENAI_SKIP_DEFAULT_INIT", "1")
    from agent import RunDirBackend
    (tmp_path / "reports").mkdir()
    (tmp_path / "reports" / "r.md").write_text("x")
    b = RunDirBackend(root_dir=str(tmp_path), virtual_mode=True)
    assert b._resolve_path(str(tmp_path / "reports" / "r.md")) == (tmp_path / "reports" / "r.md").resolve()
    assert b._resolve_path("/reports/r.md") == (tmp_path / "reports" / "r.md").resolve()
    import pytest
    with pytest.raises(ValueError):
        b._resolve_path("/../etc/passwd")
