"""Drives mcp_server.py over real stdio against each agent project's venv. Skips if a project is missing."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SERVER = ROOT / "bridge" / "mcp_server.py"
PROJECTS = {"forgeai": ROOT.parent, "cloudforge": Path(os.environ.get("CLOUDFORGE_DIR") or ROOT.parent.parent / "cloud_agent")}


def _py(proj: Path) -> Path | None:
    for rel in (".venv/Scripts/python.exe", ".venv/bin/python"):
        if (proj / rel).exists():
            return proj / rel
    return None


def _session(pkg: str, ws: Path, requests: list[dict], extra: list[str] | None = None) -> list[dict]:
    py = _py(PROJECTS[pkg])
    if py is None:
        pytest.skip(f"{pkg} venv not found")
    inp = "".join(json.dumps(r) + "\n" for r in requests)
    p = subprocess.run([str(py), str(SERVER), "--package", pkg, "--workspace", str(ws), "--host-approves", *(extra or [])],
                       input=inp, capture_output=True, text=True, timeout=120)
    return [json.loads(x) for x in p.stdout.splitlines() if x.strip()]


def _call(i: int, name: str, args: dict) -> dict:
    return {"jsonrpc": "2.0", "id": i, "method": "tools/call", "params": {"name": name, "arguments": args}}


def test_lean_profile_is_smaller_than_full(tmp_path: Path) -> None:
    def size(profile: str) -> tuple[int, int]:
        out = _session("cloudforge", tmp_path, [{"jsonrpc": "2.0", "id": 1, "method": "tools/list"}], ["--profile", profile])
        tools = out[0]["result"]["tools"]
        return len(tools), len(json.dumps(tools))

    (n_lean, b_lean), (n_full, b_full) = size("lean"), size("full")
    assert n_lean < n_full and b_lean < b_full * 0.7
    assert b_lean < 12_000


@pytest.mark.parametrize("pkg", ["forgeai", "cloudforge"])
def test_handshake_list_read_deny_and_forced(pkg: str, tmp_path: Path) -> None:
    (tmp_path / "a.txt").write_text("hello bridge")
    out = _session(pkg, tmp_path, [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
        _call(3, "read_file", {"path": "a.txt"}),
        _call(4, "read_file", {"path": "../../etc/passwd"}),
        _call(5, "delete_path", {"path": "a.txt"}),
        _call(6, "nope", {}),
        _call(7, "skills_search", {"goal": "aws eks"}),
    ], ["--profile", "full"])
    by = {r["id"]: r for r in out}
    lean = _session(pkg, tmp_path, [_call(1, "delete_path", {"path": "a.txt"})])
    assert "Unknown tool" in lean[0]["result"]["content"][0]["text"]
    assert by[1]["result"]["serverInfo"]["name"] == f"{pkg}-bridge"
    names = {t["name"] for t in by[2]["result"]["tools"]}
    assert {"read_file", "skills_search", "skill_load"} <= names
    assert "create_python_tool" not in names
    assert "hello bridge" in by[3]["result"]["content"][0]["text"]
    assert by[4]["result"]["isError"]
    assert by[5]["result"]["isError"] and "Refused" in by[5]["result"]["content"][0]["text"]
    assert (tmp_path / "a.txt").exists()
    assert by[6]["result"]["isError"]
    assert not by[7]["result"]["isError"]
