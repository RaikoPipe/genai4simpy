"""Run the single-agent baseline (one LLM agent + persistent Python sandbox) on an event log.

Same endpoint/model settings, retry middleware, telemetry and run_info.json format as
experiment.py, so the results are scored with the same tools (analysis/score_all.py).

    python single_agent_experiment.py -d data/fischertechnik_lab_C/block-C.csv \
        --context-file data/fischertechnik_lab_C/user_context_semantics.md
"""
import os

os.environ["GENAI_SKIP_DEFAULT_INIT"] = "1"

import argparse  # noqa: E402
import asyncio  # noqa: E402
import json  # noqa: E402
import shutil  # noqa: E402
import signal  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
import traceback  # noqa: E402
from datetime import datetime, timedelta, timezone  # noqa: E402
from pathlib import Path  # noqa: E402

from langchain_core.messages import HumanMessage  # noqa: E402
from langgraph.errors import GraphRecursionError  # noqa: E402

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(PROJECT_ROOT)

import agent as pipeline  # noqa: E402
from src import telemetry  # noqa: E402
from src.single_agent.agent import make_single_agent  # noqa: E402
from src.telemetry import Telemetry, _agent_from_ns  # noqa: E402

RECURSION_LIMIT = int(os.getenv("SINGLE_AGENT_RECURSION_LIMIT", "1000"))


def _term(signum, frame):
    raise SystemExit(f"signal {signum}")


MAX_CONTINUATIONS = int(os.getenv("SINGLE_AGENT_MAX_CONTINUATIONS", "5"))
CONFIG = {"recursion_limit": RECURSION_LIMIT, "configurable": {"thread_id": "run"}}


def _continuation_needed(graph, workspace: Path) -> str | None:
    """Neutral nudge when the agent stopped early: empty final reply or no deliverable yet."""
    msgs = graph.get_state(CONFIG).values.get("messages", [])
    last = msgs[-1] if msgs else None
    empty = last is not None and not str(getattr(last, "content", "")).strip() and not getattr(last, "tool_calls", None)
    if not (workspace / "simulation.py").exists():
        return "simulation.py does not exist yet in the workspace. Continue the task until it is written and validated."
    if empty:
        return "Your last reply was empty. Continue the task, or give the final summary if you are done."
    return None


async def _run(graph, message: str, log, workspace: Path) -> int:
    await _stream(graph, message, log)
    n = 0
    while n < MAX_CONTINUATIONS and (nudge := _continuation_needed(graph, workspace)):
        n += 1
        print(f"\n[harness] continuation {n}: {nudge}", file=log, flush=True)
        await _stream(graph, nudge, log)
    return n


async def _stream(graph, message: str, log) -> None:
    tel = telemetry.CURRENT
    async for event in graph.astream_events({"messages": [HumanMessage(content=message)]},
                                            config=CONFIG, version="v2"):
        kind, name, run_id = event.get("event", ""), event.get("name", ""), event.get("run_id", "")
        label = _agent_from_ns(event.get("metadata", {}))
        if kind == "on_chat_model_start":
            tel.model_start(run_id)
            print("\n🤖 Thinking...", file=log, flush=True)
        elif kind == "on_chat_model_end":
            tel.model_end(run_id, label, event["data"].get("output"))
        elif kind == "on_chat_model_stream":
            chunk = event["data"].get("chunk")
            if chunk and chunk.content:
                print(chunk.content, end="", file=log, flush=True)
        elif kind == "on_tool_start":
            inp = event["data"].get("input", {})
            tel.tool_start(run_id, label, name, inp)
            print(f"\n🛠️  Tool: {name} | Input: {str(inp)[:400]}", file=log, flush=True)
        elif kind in ("on_tool_end", "on_tool_error"):
            out = event["data"].get("output", event["data"].get("error", ""))
            tel.tool_end(run_id, label, name, out, error=kind == "on_tool_error")
            print(f"\n✅ Result: {str(getattr(out, 'content', out))[:600]}", file=log, flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("-d", "--data-path", required=True)
    p.add_argument("-m", "--model-name", default=None)
    g = p.add_mutually_exclusive_group()
    g.add_argument("--context-file", default=None)
    g.add_argument("--context", default=None)
    a = p.parse_args()
    signal.signal(signal.SIGTERM, _term)

    context = Path(a.context_file).read_text() if a.context_file else (a.context or "")
    context_label = a.context_file or ("<inline>" if a.context else "<none>")
    dataset = os.path.basename(os.path.dirname(a.data_path))
    run_name = pipeline._generate_run_name()
    run_dir = Path("output") / dataset / run_name
    ws, res, sim_dir = run_dir / "workspace", run_dir / "experiment_results", run_dir / "reports" / "simulation"
    for d in (ws / "data", res, sim_dir):
        d.mkdir(parents=True, exist_ok=True)
    shutil.copy(a.data_path, ws / "data" / "event_log.csv")

    ep = pipeline.resolve_endpoint()
    model_name = a.model_name or ep.get("model")
    model, gen = pipeline.make_model(model_name, ep["base_url"], ep["api_key"])
    model_info = {"name": model_name, "base_url": ep["base_url"], "checkpoint": ep.get("model_repo"),
                  "server_job": ep.get("job"), "generation": gen, "architecture": "single-agent",
                  "codegen_mode": "single-agent",
                  "context_clear_trigger_tokens": int(os.getenv("CONTEXT_CLEAR_TRIGGER", "40000")), "clear_tool_inputs": True,
                  "served": pipeline.describe_model(ep["base_url"], ep["api_key"], model_name)}
    telemetry.CURRENT = Telemetry(str(res))
    graph, sandbox = make_single_agent(
        model, str(ws), extra_middleware=[pipeline.ModelRetryMiddleware(), pipeline.ToolThrashGuardMiddleware()])

    message = ("Here are notes on the event log from the person who provided it:\n\n"
               + (context.strip() or "(no notes)") + "\n\nBuild and validate the simulation model now.")
    started, t0 = datetime.now(timezone.utc).isoformat(), time.perf_counter()
    status, error, tb, continuations = "success", None, None, None
    print(f"Run directory: {run_dir}", flush=True)
    with open(res / "terminal.log", "a", encoding="utf-8") as log:
        try:
            continuations = asyncio.run(_run(graph, message, log, ws))
        except (KeyboardInterrupt, SystemExit) as exc:
            status, error, tb = "interrupted", f"{type(exc).__name__}: {exc}", traceback.format_exc()
        except GraphRecursionError as exc:
            status, error, tb = "budget_exhausted", f"{type(exc).__name__}: {exc}", traceback.format_exc()
        except Exception as exc:
            status, error, tb = "failed", f"{type(exc).__name__}: {exc}", traceback.format_exc()
        finally:
            sandbox.close()
        print(f"\n{'RUN COMPLETE' if status == 'success' else 'Replication 1 ' + status.upper()} | "
              f"Total Time: {timedelta(seconds=int(time.perf_counter() - t0))} {error or ''}", file=log, flush=True)

    if (ws / "simulation.py").exists():
        shutil.copy(ws / "simulation.py", sim_dir / "simulation.py")
    tel = telemetry.CURRENT.summary()
    telemetry.CURRENT.close()
    elapsed = time.perf_counter() - t0
    info = {"run_name": run_name, "dataset": dataset, "data_path": a.data_path, "status": status,
            "error": error, "traceback": tb, "started_at": started,
            "finished_at": datetime.now(timezone.utc).isoformat(), "elapsed_seconds": round(elapsed),
            "elapsed_str": str(timedelta(seconds=int(elapsed))), "run_dir": str(run_dir),
            "model": model_name, "model_info": model_info, "telemetry_totals": tel["totals"],
            "telemetry_events": tel["event_counts"], "context_file": context_label,
            "deliverable_written": (sim_dir / "simulation.py").exists(), "sandbox_restarts": sandbox.restarts,
            "harness_continuations": continuations}
    json.dump(info, open(res / "run_info.json", "w"), indent=2)
    with open(res / "run_info_history.jsonl", "a") as f:
        f.write(json.dumps(info) + "\n")
    print(f"{status} {info['elapsed_str']} deliverable={info['deliverable_written']} -> {run_dir}", flush=True)
    sys.exit(0 if status == "success" else 1)


if __name__ == "__main__":
    main()
