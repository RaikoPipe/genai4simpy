"""Single-agent baseline: one LLM agent with a persistent Python sandbox.

No pipeline tools (no discovery/verification tools, no typed spec, no compiler). The agent gets
a condensed task prompt with a generic DES checklist and the same output contract v2 as the
pipeline, so both are scored identically.
"""
from __future__ import annotations

import os

from langchain.agents import create_agent
from langchain.agents.middleware import AgentMiddleware, ClearToolUsesEdit, ContextEditingMiddleware
from langchain_core.tools import tool

from src.genai4simpy_agent.prompts import OUTPUT_CONTRACT
from src.single_agent.sandbox import PythonSandbox

SYSTEM_PROMPT = f"""\
You are an experienced simulation engineer. Build a discrete-event simulation (DES) model in \
Python/SimPy of the manufacturing system that produced the event log in your workspace. The \
model must reproduce the system's behaviour: throughput, flow times, waiting, utilisation, \
routing and failures.

## Environment
- Tool `python`: a persistent Python session (variables survive between calls) whose working \
directory is your workspace. pandas, numpy, scipy and simpy are installed; there is no \
internet access. Print compact summaries, never whole tables. A call that runs longer than \
the time limit is aborted and the session restarts (state lost).
- Event log: `data/event_log.csv`. Notes on the data are in the first user message.
- Deliverable: write the model to `simulation.py` in the workspace, satisfying the OUTPUT \
CONTRACT below. Finish with a short summary of the model, its assumptions, and how you \
validated it.

## Suggested approach
1. Understand the log: columns, what one row and one lifecycle transition mean, cases, \
activities, resources, product variants, the observation window.
2. Derive structure and parameters from the data. Typical elements of a DES model of an event \
log — check which ones the data support:
   - case arrival / release process (rates, bursts, initial work in progress);
   - routing per variant: step sequence, optional or repeated steps, rework, cases that stop \
early (and which cases are only cut off by the window — do not treat those as real behaviour);
   - resources, resource pools and capacities, and which resource performs which step;
   - queue discipline at shared resources (FIFO or priorities);
   - steps of one case that run in parallel;
   - service-time distributions (fit or empirical; keep real variability);
   - failures, retries and their effect on the case.
3. Implement `simulation.py`, run it, and validate it against the log over many replications: \
compare simulated and observed KPIs (completed cases, flow time, waiting, utilisation, \
activity durations, variant mix). Fix structural causes of deviations; do not tune numbers \
blindly.
4. Never hard-code observed case ids or timestamps (no trace replay): the model must generate \
its own cases.

{OUTPUT_CONTRACT}

## Rules
- Autonomous run: do not ask questions; decide, and state your assumptions in the summary.
- Use relative paths inside the workspace only.
"""


class ContextOverflowGuard(AgentMiddleware):
    """If the server rejects a request for exceeding the context window, compress the history and
    retry (the approximate token count used by context clearing can underestimate). Escalates:
    1) clear all but the last ``keep`` tool exchanges and cap oversized kept tool inputs/outputs
    (e.g. a degenerate multi-thousand-line code argument), 2) keep only the last exchange."""

    MAX_KEPT_CHARS = 8000

    def __init__(self, keep: int = 4):
        super().__init__()
        self.keep = keep

    @classmethod
    def _cap(cls, v):
        if isinstance(v, str) and len(v) > cls.MAX_KEPT_CHARS:
            h = cls.MAX_KEPT_CHARS // 2
            return v[:h] + f"\n... [{len(v) - cls.MAX_KEPT_CHARS} characters cleared: context limit] ...\n" + v[-h:]
        return v

    def _compress(self, request, keep: int):
        from langchain_core.messages import AIMessage, ToolMessage
        msgs = list(request.messages)
        tool_idx = [i for i, m in enumerate(msgs) if isinstance(m, ToolMessage)]
        old = set(tool_idx[:-keep]) if len(tool_idx) > keep else set()
        cut_ids = {msgs[i].tool_call_id for i in old}
        out = []
        for i, m in enumerate(msgs):
            if i in old:
                m = m.model_copy(update={"content": "[cleared: context limit]"})
            elif isinstance(m, ToolMessage):
                m = m.model_copy(update={"content": self._cap(m.content)})
            elif isinstance(m, AIMessage) and m.tool_calls:
                m = m.model_copy(update={"content": self._cap(m.content), "tool_calls": [
                    {**tc, "args": {k: "[cleared]" if tc["id"] in cut_ids else self._cap(v)
                                    for k, v in tc["args"].items()}}
                    for tc in m.tool_calls]})
            out.append(m)
        return request.override(messages=out)

    @staticmethod
    def _is_overflow(exc) -> bool:
        return "maximum context length" in str(exc)

    def wrap_model_call(self, request, handler):
        for keep in (None, self.keep, 1):
            try:
                return handler(request if keep is None else self._compress(request, keep))
            except Exception as exc:
                if keep == 1 or not self._is_overflow(exc):
                    raise

    async def awrap_model_call(self, request, handler):
        for keep in (None, self.keep, 1):
            try:
                return await handler(request if keep is None else self._compress(request, keep))
            except Exception as exc:
                if keep == 1 or not self._is_overflow(exc):
                    raise


def make_single_agent(model, workspace: str, extra_middleware: list | None = None,
                      sandbox_timeout: int = 600):
    """Return (agent graph, sandbox). The caller closes the sandbox when the run ends."""
    sandbox = PythonSandbox(workspace, timeout=sandbox_timeout)

    @tool(description=(
        "Execute Python code in a persistent session (state is kept between calls) whose working "
        "directory is the workspace. Returns stdout/stderr and the value of a trailing expression. "
        f"Time limit {sandbox_timeout} s per call; output is truncated if very long."
    ))
    def python(code: str) -> str:
        return sandbox.run(code)

    middleware = [*(extra_middleware or []), ContextOverflowGuard(),
                  ContextEditingMiddleware(edits=[ClearToolUsesEdit(
                      trigger=int(os.getenv("CONTEXT_CLEAR_TRIGGER", "40000")), keep=6, clear_tool_inputs=True,
                      placeholder="[older tool call cleared to save context; files in the workspace are unchanged]")])]
    from langgraph.checkpoint.memory import InMemorySaver
    # Checkpointer: the driver can continue the same conversation (see single_agent_experiment.py).
    graph = create_agent(model=model, tools=[python], system_prompt=SYSTEM_PROMPT, middleware=middleware,
                         name="single-agent", checkpointer=InMemorySaver())
    return graph, sandbox
