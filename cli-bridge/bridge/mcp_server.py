"""Stdio MCP server exposing a ForgeAI/CloudForge tool registry to any MCP-capable CLI.

Run with the agent project's own Python so its package is importable:
    <project>/.venv/bin/python mcp_server.py --package cloudforge --workspace /path

Protocol: newline-delimited JSON-RPC 2.0 on stdin/stdout (logs go to stderr only).
Safety: every call goes through the agent's PolicyEngine. DENY is refused. ASK is
accepted only with --host-approves (the host CLI then shows its own approval prompt
for the tool call). Actions flagged force_approval (cloud changes, secrets, deletes)
are refused unless FORGE_BRIDGE_ALLOW_FORCED=1 is set.
"""

from __future__ import annotations

import argparse
import importlib
import json
import os
import sys
from pathlib import Path
from typing import Any

PROTOCOL = "2024-11-05"
HIDDEN_CATEGORIES = {"meta"}  # need the agent's interactive prompter / provider
META_TOOLS = ("skills_search", "skill_load")
LEAN = {"read_file", "list_files", "search_files", "file_info", "write_file", "edit_file", "run_command", "git_status",
        "git_diff", "git_log", "project_info", "read_document", "cloud_cli", "cloud_status", "knowledge_search"}


class Bridge:
    def __init__(self, package: str, workspace: str | None, host_approves: bool, mode: str | None = None, profile: str = "lean"):
        self.pkg = package
        self.profile = profile
        self.host_approves = host_approves
        settings_mod = importlib.import_module(f"{package}.config.settings")
        runtime_mod = importlib.import_module(f"{package}.runtime")
        self.redact = importlib.import_module(f"{package}.logging.redaction").redact
        self.tool_ctx = importlib.import_module(f"{package}.tools.base").ToolContext
        self.action = importlib.import_module(f"{package}.policies").Action
        settings = settings_mod.load_settings()
        m = settings_mod.Mode(mode) if mode else None
        self.rt = runtime_mod.build_runtime(settings, workspace, m, provider=None)
        self.extras: dict[str, Any] = {}

    def tools(self) -> list[Any]:
        keep = [t for t in self.rt.registry.all() if t.category not in HIDDEN_CATEGORIES]
        if self.profile == "lean":
            return [t for t in keep if t.name in LEAN]
        if self.profile == "read":
            return [t for t in keep if t.permission.value == "read"]
        return keep

    @staticmethod
    def _compact(schema: Any) -> Any:
        """Drop noise (titles, null defaults) from a JSON schema to save tokens on every request."""
        if isinstance(schema, dict):
            return {k: Bridge._compact(v) for k, v in schema.items() if k != "title" and not (k == "default" and v is None)}
        if isinstance(schema, list):
            return [Bridge._compact(v) for v in schema]
        return schema

    @staticmethod
    def _short(text: str, limit: int = 180) -> str:
        text = " ".join(text.split())
        first = text.split(". ")[0]
        return (first if len(first) >= 20 else text)[:limit]

    def list_tools(self) -> list[dict[str, Any]]:
        out = []
        for t in self.tools():
            s = t.spec()
            out.append({"name": s.name, "description": self._short(s.description), "inputSchema": self._compact(s.parameters)})
        out.append({
            "name": "skills_search",
            "description": "Find agent skills (playbooks) for a goal; returns names + descriptions.",
            "inputSchema": {"type": "object", "properties": {"goal": {"type": "string"}}, "required": ["goal"]},
        })
        out.append({
            "name": "skill_load",
            "description": "Load a skill's full instructions by name.",
            "inputSchema": {"type": "object", "properties": {"name": {"type": "string"}}, "required": ["name"]},
        })
        return out

    def _text(self, text: str, error: bool = False) -> dict[str, Any]:
        return {"content": [{"type": "text", "text": self.redact(text)}], "isError": error}

    def call(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        if name == "skills_search":
            found = self.rt.skills.select(str(arguments.get("goal", "")), 5)
            if not found:
                return self._text("No matching skills.")
            return self._text("\n".join(f"- {s.name}: {s.description}" for s, _ in found))
        if name == "skill_load":
            sk = self.rt.skills.get(str(arguments.get("name", "")))
            return self._text(sk.instructions if sk else "Unknown skill.", error=sk is None)
        tool = self.rt.registry.get(name)
        if tool is None or tool.category in HIDDEN_CATEGORIES or tool not in self.tools():
            return self._text(f"Unknown tool '{name}'.", error=True)
        args, err = tool.validate(arguments or {})
        if err:
            return self._text(err, error=True)
        ctx = self.tool_ctx(self.rt.workspace, self.rt.settings, self.extras)
        decision = self.rt.policy.evaluate(tool, args, self.extras)
        if decision.action == self.action.DENY:
            return self._text(f"Denied by policy: {decision.reason}", error=True)
        if decision.action == self.action.ASK:
            forced = tool.risk(ctx, args).force_approval
            if forced and os.environ.get("FORGE_BRIDGE_ALLOW_FORCED") != "1":
                return self._text(
                    f"Refused: '{name}' needs the agent's own approval prompt ({decision.reason}). "
                    f"Run it in the {self.pkg} CLI, or set FORGE_BRIDGE_ALLOW_FORCED=1 to let this host CLI approve it.",
                    error=True,
                )
            if not self.host_approves:
                return self._text(f"Refused: approval required ({decision.reason}) and --host-approves is off.", error=True)
        res = tool.run(ctx, args)
        return {"content": [{"type": "text", "text": res.to_observation()}], "isError": not res.ok}

    def handle(self, msg: dict[str, Any]) -> dict[str, Any] | None:
        method, mid = msg.get("method"), msg.get("id")
        if mid is None:  # notification
            return None

        def ok(result: Any) -> dict[str, Any]:
            return {"jsonrpc": "2.0", "id": mid, "result": result}

        try:
            if method == "initialize":
                return ok({"protocolVersion": PROTOCOL, "capabilities": {"tools": {}},
                           "serverInfo": {"name": f"{self.pkg}-bridge", "version": "1.0.0"}})
            if method == "ping":
                return ok({})
            if method == "tools/list":
                return ok({"tools": self.list_tools()})
            if method == "tools/call":
                p = msg.get("params") or {}
                return ok(self.call(p.get("name", ""), p.get("arguments") or {}))
            return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"Method not found: {method}"}}
        except Exception as exc:  # never crash the server on a bad call
            return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32603, "message": self.redact(f"{type(exc).__name__}: {exc}")}}


def serve(bridge: Bridge) -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        resp = bridge.handle(msg)
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--package", choices=["forgeai", "cloudforge"], required=True)
    ap.add_argument("--workspace", default=None)
    ap.add_argument("--mode", choices=["plan", "ask", "auto"], default=None)
    ap.add_argument("--profile", choices=["lean", "read", "full"], default="lean",
                    help="lean: ~15 core tools (default); read: read-only tools; full: every tool")
    ap.add_argument("--host-approves", action="store_true", help="allow ASK-class calls (host CLI prompts the user)")
    a = ap.parse_args(argv)
    ws = str(Path(a.workspace).resolve()) if a.workspace else None
    serve(Bridge(a.package, ws, a.host_approves, a.mode, a.profile))


if __name__ == "__main__":
    main()
