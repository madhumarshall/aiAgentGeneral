import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bridge"))
import bridge  # noqa: E402


def test_install_merge_and_uninstall(tmp_path: Path) -> None:
    (tmp_path / "AGENTS.md").write_text("# mine\n")
    (tmp_path / ".mcp.json").write_text(json.dumps({"mcpServers": {"other": {"command": "x"}}}))
    bridge.install("cloud", "copilot", tmp_path, skills="all")
    bridge.install("cloud", "copilot", tmp_path, skills="all")  # idempotent
    text = (tmp_path / "AGENTS.md").read_text()
    assert text.startswith("# mine") and text.count("forge-bridge-cloudforge:begin") == 1
    cfg = json.loads((tmp_path / ".mcp.json").read_text())
    assert set(cfg["mcpServers"]) == {"other", "cloudforge"}
    assert (tmp_path / ".mcp.json.bak").exists()
    assert list((tmp_path / ".github" / "skills").glob("cloudforge-*/SKILL.md"))
    bridge.install("cloud", "copilot", tmp_path, remove=True)
    assert "forge-bridge" not in (tmp_path / "AGENTS.md").read_text()
    assert set(json.loads((tmp_path / ".mcp.json").read_text())["mcpServers"]) == {"other"}


def test_gemini_and_codex(tmp_path: Path) -> None:
    bridge.install("general", "gemini", tmp_path)
    g = json.loads((tmp_path / ".gemini" / "settings.json").read_text())
    assert "forgeai" in g["mcpServers"] and "tools" not in g["mcpServers"]["forgeai"]
    assert "[mcp_servers.forgeai]" in "\n".join(bridge.install("general", "codex", tmp_path))
