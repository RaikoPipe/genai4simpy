"""Persistent, resource-limited Python session for the single-agent baseline.

A worker process (same interpreter as the pipeline, isolated mode, scrubbed environment,
CPU/memory limits, workspace as cwd) keeps a global namespace between calls, like a notebook
kernel. If a call exceeds its timeout the worker is killed and restarted (state is lost and
the agent is told so).
"""
from __future__ import annotations

import json
import os
import struct
import subprocess
import sys
import threading

from src.genai4simpy_agent.tools import _SAFE_ENV_KEYS, _limit_child

MAX_OUTPUT_CHARS = 12000

_WORKER = r'''
import ast, contextlib, io, json, struct, sys, traceback
g = {"__name__": "__sandbox__"}
inp, out = sys.stdin.buffer, sys.stdout.buffer
real_stdout = sys.stdout
while True:
    head = inp.read(4)
    if len(head) < 4:
        break
    code = json.loads(inp.read(struct.unpack(">I", head)[0]).decode())["code"]
    buf = io.StringIO()
    try:
        tree = ast.parse(code, "<cell>", "exec")
        last = tree.body.pop() if tree.body and isinstance(tree.body[-1], ast.Expr) else None
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            exec(compile(tree, "<cell>", "exec"), g)
            if last is not None:   # echo the value of a trailing expression, like a notebook
                val = eval(compile(ast.Expression(last.value), "<cell>", "eval"), g)
                if val is not None:
                    print(repr(val))
    except BaseException:
        buf.write(traceback.format_exc(limit=8))
    data = json.dumps({"output": buf.getvalue()}).encode()
    out.write(struct.pack(">I", len(data)) + data)
    out.flush()
'''


class PythonSandbox:
    def __init__(self, workspace: str, timeout: int = 600, cpu_seconds: int = 7200):
        self.workspace = os.path.abspath(workspace)
        self.timeout = timeout
        self.cpu_seconds = cpu_seconds
        self.proc: subprocess.Popen | None = None
        self.restarts = 0

    def _start(self) -> None:
        env = {k: os.environ[k] for k in _SAFE_ENV_KEYS if k in os.environ}
        env.update(HOME=self.workspace, MPLBACKEND="Agg", PYTHONHASHSEED="0")
        os.makedirs(self.workspace, exist_ok=True)
        self.proc = subprocess.Popen([sys.executable, "-I", "-u", "-c", _WORKER], stdin=subprocess.PIPE,
                                     stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, cwd=self.workspace,
                                     env=env, preexec_fn=_limit_child(self.cpu_seconds))

    def close(self) -> None:
        if self.proc and self.proc.poll() is None:
            self.proc.kill()
        self.proc = None

    def run(self, code: str) -> str:
        if self.proc is None or self.proc.poll() is not None:
            note = "" if self.proc is None else "[session had died and was restarted; previous state is lost]\n"
            self._start()
        else:
            note = ""
        payload = json.dumps({"code": code}).encode()
        result: dict = {}

        def _io():
            try:
                self.proc.stdin.write(struct.pack(">I", len(payload)) + payload)
                self.proc.stdin.flush()
                head = self.proc.stdout.read(4)
                if len(head) == 4:
                    result["out"] = json.loads(self.proc.stdout.read(struct.unpack(">I", head)[0]))["output"]
            except Exception as exc:  # broken pipe after a crash
                result["err"] = f"{type(exc).__name__}: {exc}"

        t = threading.Thread(target=_io, daemon=True)
        t.start()
        t.join(self.timeout)
        if t.is_alive() or "out" not in result:
            crashed = not t.is_alive()
            self.close()
            self.restarts += 1
            why = (f"the session crashed ({result.get('err', 'killed: memory/CPU limit?')})" if crashed
                   else f"the code exceeded the {self.timeout} s time limit")
            return note + f"ERROR: {why}. The session was restarted; all variables are lost."
        out = result["out"] or "(no output)"
        if len(out) > MAX_OUTPUT_CHARS:
            half = MAX_OUTPUT_CHARS // 2
            out = out[:half] + f"\n... [{len(out) - MAX_OUTPUT_CHARS} characters truncated] ...\n" + out[-half:]
        return note + out
