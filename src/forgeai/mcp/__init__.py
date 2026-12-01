"""Model Context Protocol integration: a dependency-free client, a server catalog, and a lifecycle manager."""

from forgeai.mcp.client import HttpMcpClient, McpError, StdioMcpClient
from forgeai.mcp.manager import McpManager

__all__ = ["HttpMcpClient", "McpError", "McpManager", "StdioMcpClient"]
