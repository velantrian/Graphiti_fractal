"""Bounded docs/source parity checks; not runtime or production acceptance."""
import ast
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HISTORICAL = (
    "Day_2_Custom_Entities.md",
    "Day_3_4_Visualization_Queries.md",
    "Day_5_7_Fractal_Layers.md",
    "Day_8_9_Visualization_Performance.md",
    "Master_Project_Plan.md",
    "TESTING_AND_SIMPLE_AGENT.md",
    "HANDS_ON_TESTING.md",
    "REFACTORING_CHANGELOG.md",
    "GRAPH_CONNECTIVITY.md",
    "memory_ops.md",
)


def _read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def _constants(path, prefix):
    return {
        target.id: ast.literal_eval(node.value)
        for node in ast.parse(_read(path)).body
        if isinstance(node, ast.Assign)
        for target in node.targets
        if isinstance(target, ast.Name) and target.id.startswith(prefix)
    }


def _section(path, start):
    text = _read(path)
    return text.split(start, 1)[1].split("\n## ", 1)[0]


def test_documented_persist_statuses_match_runtime_declarations():
    statuses = set(_constants("simple_chat_agent.py", "PERSIST_").values())
    statuses.update(_constants("core/persist_outcomes.py", "PERSIST_").values())
    readme = _section("README.md", "## 💾 Видимость сохранения (persist outcome)")
    overview = _section("SYSTEM_OVERVIEW.md", "### Persist outcome statuses")
    readme_statuses = set(re.findall(r"`([a-z_]+)`", readme.split("\n\n- ⚠️", 1)[0])) - {"persist_id", "persist_status"}
    overview_statuses = set(re.findall(r"^\| `([a-z_]+)` \|", overview, re.M))
    assert statuses <= readme_statuses
    assert statuses == overview_statuses
    counters = _constants("simple_chat_agent.py", "_DOC_COUNTERS")["_DOC_COUNTERS"]
    for counter in counters:
        assert f"`{counter}`" in readme
        assert f"`{counter}`" in overview


def test_mcp_guide_lists_exact_tools_from_server_declarations():
    tools = {
        ast.literal_eval(kw.value)
        for node in ast.walk(ast.parse(_read("mcp_server/server.py")))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "Tool"
        for kw in node.keywords if kw.arg == "name"
    }
    documented = set(re.findall(r"^\| `(memory\.[a-z_]+)` \|", _read("docs/MCP_USAGE.md"), re.M))
    assert tools and documented == tools


def test_mcp_example_preserves_compatibility_and_documents_strict_mode():
    flag = "FRACTAL_MCP_REQUIRE_READ_RECEIPT"
    env = dict(line.split("=", 1) for line in _read(".env.example").splitlines()
               if line.strip() and not line.startswith("#") and "=" in line)
    client = json.loads(_read("mcp.json.example"))["mcpServers"]["fractal-memory"]["env"]
    assert env[flag] == client[flag] == "0"
    assert client["FRACTAL_USER_ID"] == env["FRACTAL_USER_ID"]
    assert any(isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
               and n.func.attr == "getenv" and n.args
               and isinstance(n.args[0], ast.Constant) and n.args[0].value == flag
               for n in ast.walk(ast.parse(_read("mcp_server/server.py"))))
    for path in ("README.md", "SYSTEM_OVERVIEW.md", "docs/MCP_USAGE.md"):
        assert f"{flag}=1" in _read(path)
        assert "memory.remember" in _read(path) and "memory.upload" in _read(path)


def test_current_docs_distinguish_bounded_retrieval_from_microsoft_graphrag():
    mode = next(n for n in ast.parse(_read("core/graphrag_policy.py")).body
                if isinstance(n, ast.ClassDef) and n.name == "RetrievalMode")
    modes = {ast.literal_eval(n.value) for n in mode.body if isinstance(n, ast.Assign)}
    for path in ("README.md", "SYSTEM_OVERVIEW.md"):
        doc = _read(path)
        assert modes <= set(re.findall(r"[a-z]+", doc.lower()))
        assert "GraphRAG-inspired" in doc
        assert "Microsoft GraphRAG / KAG / CAG" in doc
        assert "GRAPHRAG_RETRIEVAL.md" in doc


def test_historical_documents_are_marked_at_their_entrypoint():
    for name in HISTORICAL:
        text = _read("docs/" + name)
        header = "\n".join(text.splitlines()[:5])
        assert "HISTORICAL / NON-AUTHORITATIVE" in header, name
        assert "../README.md" in header and "TEST_DATABASE_ISOLATION.md" in header


def test_current_entrypoint_links_resolve():
    paths = ("README.md", "SYSTEM_OVERVIEW.md", "docs/ai/README.md", "docs/MCP_USAGE.md",
             "docs/README_Index.md", "docs/PROJECT_JOURNAL.md")
    for path in paths:
        doc = _read(path)
        for target in re.findall(r"\[[^\]\n]+\]\(([^)\s]+)\)", doc):
            if target.startswith(("https://", "http://", "mailto:", "#")):
                continue
            assert ((ROOT / path).parent / target.split("#", 1)[0]).exists(), (path, target)
