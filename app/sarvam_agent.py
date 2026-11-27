import json
import time
from dataclasses import dataclass, field
from typing import Any

import httpx
#imports
from .config import Settings
from .mcp_gateway import McpGateway
from .tool_log import append_tool_event


SYSTEM_PROMPT = """
You are a Mamenta ecommerce assistant operating in a controlled MCP test harness.
Use the available MCP tools when the user asks about product prices or catalog data.
Never invent seller IDs, SKUs, marketplace IDs, prices, or tool results.
If a required value is missing, ask the user for it.
The enabled write tools can change prices, propose catalog corrections, sync prices,
or publish products. Before calling a write tool, clearly confirm the user's intent
and required arguments. Never perform a write based on an ambiguous request.
After a tool returns, explain the result clearly and distinguish an empty result
from an error.
""".strip()


@dataclass
class AgentResult:
    message: str
    tool_calls: list[dict[str, Any]] = field(default_factory=list)


class SarvamAgent:
    def __init__(self, settings: Settings, gateway: McpGateway):
        self.settings = settings
        self.gateway = gateway

    async def chat(
        self,
        user_message: str,
        history: list[dict[str, Any]] | None = None,
    ) -> AgentResult:
        if not self.settings.sarvam_api_key:
            raise ValueError("SARVAM_API_KEY is not configured")

        tools = await self.gateway.list_tools()
        messages: list[dict[str, Any]] = [{"role": "system", "content": SYSTEM_PROMPT}]
        messages.extend(history or [])
        messages.append({"role": "user", "content": user_message})

        traces: list[dict[str, Any]] = []
        async with httpx.AsyncClient(timeout=90.0) as client:
            for _ in range(self.settings.max_agent_turns):
                response = await client.post(
                    f"{self.settings.sarvam_base_url.rstrip('/')}/v2/chat/completions",
                    headers={"api-subscription-key": self.settings.sarvam_api_key},
                    json={
                        "model": self.settings.sarvam_model,
                        "messages": messages,
                        "tools": tools,
                        "tool_choice": "auto",
                        "parallel_tool_calls": False,
                        "max_tokens": 1200,
                        "temperature": 0.2,
                    },
                )
                response.raise_for_status()
                body = response.json()
                assistant_message = body["choices"][0]["message"]
                tool_calls = assistant_message.get("tool_calls") or []

                if not tool_calls:
                    return AgentResult(
                        message=assistant_message.get("content") or "The model returned no text.",
                        tool_calls=traces,
                    )

                messages.append(assistant_message)
                for tool_call in tool_calls:
                    function = tool_call["function"]
                    name = function["name"]
                    arguments = json.loads(function.get("arguments") or "{}")
                    started = time.perf_counter()
                    try:
                        result = await self.gateway.call_tool(name, arguments)
                    except Exception as exc:
                        append_tool_event(
                            self.settings.tool_log_path,
                            {
                                "tool": name,
                                "arguments": arguments,
                                "success": False,
                                "duration_ms": round((time.perf_counter() - started) * 1000, 2),
                                "error": str(exc),
                            },
                        )
                        raise
                    append_tool_event(
                        self.settings.tool_log_path,
                        {
                            "tool": name,
                            "arguments": arguments,
                            "success": not result.get("isError", False),
                            "duration_ms": round((time.perf_counter() - started) * 1000, 2),
                            "result": result,
                        },
                    )
                    traces.append(
                        {
                            "name": name,
                            "arguments": arguments,
                            "result": result,
                        }
                    )
                    messages.append(
                        {
                            "role": "tool",
                            "tool_call_id": tool_call.get("id", name),
                            "content": json.dumps(result, ensure_ascii=False, default=str),
                        }
                    )

        return AgentResult(
            message="The tool-call loop reached its safety limit before producing a final response.",
            tool_calls=traces,
        )
