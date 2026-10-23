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
