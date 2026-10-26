from src.single_agent.sandbox import PythonSandbox


def test_state_persists_and_trailing_expression_echoes(tmp_path):
    sb = PythonSandbox(str(tmp_path), timeout=60)
    try:
        assert sb.run("import pandas as pd\nx = 41").strip() == "(no output)"
        assert sb.run("x + 1").strip() == "42"
        assert "ZeroDivisionError" in sb.run("1/0")
        assert sb.run("x").strip() == "41"          # state survives an exception
        sb.run("open('f.txt','w').write('ok')")
        assert (tmp_path / "f.txt").read_text() == "ok"   # cwd = workspace
    finally:
        sb.close()


def test_timeout_restarts_session(tmp_path):
    sb = PythonSandbox(str(tmp_path), timeout=3)
    try:
        sb.run("y = 1")
        assert "time limit" in sb.run("import time; time.sleep(10)")
        assert "NameError" in sb.run("y")              # state lost after restart
        assert sb.restarts == 1
    finally:
        sb.close()


def test_overflow_guard_compresses_and_retries():
    from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
    from src.single_agent.agent import ContextOverflowGuard

    class Req:
        def __init__(self, messages): self.messages = messages
        def override(self, messages): return Req(messages)
    msgs = [HumanMessage("go")]
    for i in range(8):
        msgs += [AIMessage("", tool_calls=[{"name": "python", "id": f"c{i}", "args": {"code": "x" * 100}}]),
                 ToolMessage("out" * 100, tool_call_id=f"c{i}")]
    calls = []
    def handler(req):
        calls.append(req)
        if len(calls) == 1:
            raise ValueError("This model's maximum context length is 131072 tokens")
        return "ok"
    assert ContextOverflowGuard(keep=4).wrap_model_call(Req(msgs), handler) == "ok"
    retried = calls[1].messages
    cleared = [m for m in retried if isinstance(m, ToolMessage) and m.content == "[cleared: context limit]"]
    assert len(cleared) == 4 and retried[-1].content == "out" * 100
    assert retried[1].tool_calls[0]["args"]["code"] == "[cleared]"


def test_overflow_guard_caps_oversized_kept_call_and_escalates():
    from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
    from src.single_agent.agent import ContextOverflowGuard

    class Req:
        def __init__(self, messages): self.messages = messages
        def override(self, messages): return Req(messages)
    msgs = [HumanMessage("go")]
    for i in range(3):
        msgs += [AIMessage("", tool_calls=[{"name": "python", "id": f"c{i}", "args": {"code": "y" * 50000}}]),
                 ToolMessage("out", tool_call_id=f"c{i}")]
    calls = []
    def handler(req):
        calls.append(req)
        if len(calls) < 3:
            raise ValueError("This model's maximum context length is 131072 tokens")
        return "ok"
    assert ContextOverflowGuard(keep=4).wrap_model_call(Req(msgs), handler) == "ok"
    second, third = calls[1].messages, calls[2].messages
    assert len(second[-2].tool_calls[0]["args"]["code"]) < 9000           # kept but capped
    assert third[1].tool_calls[0]["args"]["code"] == "[cleared]"         # escalation: keep 1
    assert third[-2].tool_calls[0]["args"]["code"] != "[cleared]"
