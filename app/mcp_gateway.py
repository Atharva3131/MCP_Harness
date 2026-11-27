import base64
from contextlib import asynccontextmanager
from typing import Any, AsyncIterator

import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

from .config import ENABLED_TOOLS, Settings


def _json_value(value: Any) -> Any:
    """Convert MCP SDK models and content blocks into JSON-safe values."""
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, dict):
        return {str(key): _json_value(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_value(item) for item in value]
    if hasattr(value, "model_dump"):
        return _json_value(value.model_dump(mode="json"))
    if hasattr(value, "__dict__"):
        return _json_value(vars(value))
    return str(value)


class McpGateway:
    """Client for the explicitly enabled Mamenta Streamable HTTP MCP tools."""

    def __init__(self, settings: Settings):
        self.settings = settings

    def _headers(self) -> dict[str, str]:
        if self.settings.mcp_authorization:
            return {"Authorization": self.settings.mcp_authorization}
        if not self.settings.mcp_username:
            return {}
        raw_credentials = f"{self.settings.mcp_username}:{self.settings.mcp_password}"
        token = base64.b64encode(raw_credentials.encode("utf-8")).decode("ascii")
        return {"Authorization": f"Basic {token}"}

    @asynccontextmanager
    async def _session(self) -> AsyncIterator[ClientSession]:
        timeout = httpx.Timeout(300.0, connect=30.0)
        async with httpx.AsyncClient(
            headers=self._headers(),
            timeout=timeout,
        ) as http_client:
            async with streamable_http_client(
                self.settings.mcp_server_url,
                http_client=http_client,
            ) as (read_stream, write_stream, _):
                async with ClientSession(read_stream, write_stream) as session:
                    await session.initialize()
                    yield session

    async def list_tools(self) -> list[dict[str, Any]]:
        """Return only the explicitly enabled tools."""
        async with self._session() as session:
            response = await session.list_tools()
            result: list[dict[str, Any]] = []
            for tool in response.tools:
                name = getattr(tool, "name", "")
                if name not in ENABLED_TOOLS:
                    continue
                input_schema = getattr(tool, "inputSchema", None) or getattr(
                    tool, "input_schema", None
                ) or {"type": "object", "properties": {}}
                result.append(
                    {
                        "type": "function",
                        "function": {
                            "name": name,
                            "description": getattr(tool, "description", "") or "",
                            "parameters": _json_value(input_schema),
                        },
                    }
                )
            return result

    async def call_tool(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        """Call an enabled tool and return its full MCP result for inspection."""
        if name not in ENABLED_TOOLS:
            raise ValueError(f"Tool is not enabled by the harness policy: {name}")

        async with self._session() as session:
            result = await session.call_tool(name, arguments=arguments)
            payload: dict[str, Any] = {
                "isError": bool(getattr(result, "isError", False)),
                "content": _json_value(getattr(result, "content", [])),
            }
            structured_content = getattr(result, "structuredContent", None)
            if structured_content is not None:
                payload["structuredContent"] = _json_value(structured_content)
            return payload
