"""No target-system vocabulary may appear in prompts or tool descriptions (validity: no leakage)."""
import os
import re

import pandas as pd
import pytest

BLOCKS = ["A", "B", "C"]
# Ordinary English words that are also activity-path segments; their generic use in tool
# docstrings ("store intermediate results", waiting cause "transport") is not a dataset hint.
GENERIC_WORDS = {"store", "transport"}


def _vocabulary() -> set[str]:
    vocab = set()
    for b in BLOCKS:
        df = pd.read_csv(f"data/fischertechnik_lab_{b}/block-{b}.csv")
        for col in ("concept:name", "org:resource", "process_model_id", "case"):
            vocab |= {str(v) for v in df[col].dropna().unique()}
        vocab.add(str(pd.to_datetime(df["time:timestamp"], format="ISO8601").min())[:16].replace(" ", "T"))
    # resource classes and activity path segments, e.g. 'hbw', 'burn'
    vocab |= {re.sub(r"_\d+$", "", v) for v in list(vocab) if re.match(r"^[a-z]+_\d+$", v)}
    vocab |= {seg for v in list(vocab) if v.startswith("/") for seg in v.strip("/").split("/") if len(seg) > 3}
    return {v for v in vocab if len(v) >= 3} - GENERIC_WORDS


@pytest.fixture(scope="module")
def audit(tmp_path_factory):
    os.environ.setdefault("LLM_BASE_URL", "http://localhost:1/v1"); os.environ["LLM_SKIP_HEALTHCHECK"] = "1"
    os.environ["GENAI_SKIP_DEFAULT_INIT"] = "1"
    from agent import create_run_agent
    r = create_run_agent("leakage_test", "x", "data/fischertechnik_lab_C/block-C.csv", "dummy")
    import shutil
    shutil.rmtree("output/leakage_test", ignore_errors=True)
    return r["audit"]


def test_prompts_and_tool_descriptions_are_dataset_neutral(audit):
    vocab = _vocabulary()
    hits = []
    for agent, a in audit.items():
        texts = {"<prompt>": a["prompt"], **a["tools"]}
        for where, text in texts.items():
            for v in vocab:
                if re.search(r"(?<![A-Za-z0-9_])" + re.escape(v) + r"(?![A-Za-z0-9_])", text):
                    hits.append(f"{agent}/{where}: {v}")
    assert not hits, "target-system vocabulary leaked:\n" + "\n".join(sorted(set(hits))[:40])


def test_single_agent_prompt_is_dataset_neutral(tmp_path):
    from src.single_agent.agent import SYSTEM_PROMPT, make_single_agent
    from langchain_core.language_models.fake_chat_models import FakeListChatModel
    graph, sb = make_single_agent(FakeListChatModel(responses=["x"]), str(tmp_path))
    sb.close()
    vocab = _vocabulary()
    hits = [v for v in vocab if re.search(r"(?<![A-Za-z0-9_])" + re.escape(v) + r"(?![A-Za-z0-9_])", SYSTEM_PROMPT)]
    assert not hits, hits
