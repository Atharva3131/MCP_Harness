from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .config import get_settings
from .mcp_gateway import McpGateway
from .sarvam_agent import SarvamAgent


class ChatRequest(BaseModel):
    message: str = Field(min_length=1)
    history: list[dict[str, Any]] = Field(default_factory=list)


settings = get_settings()
gateway = McpGateway(settings)
agent = SarvamAgent(settings, gateway)

app = FastAPI(title="Mamenta Sarvam MCP Harness", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501", "http://127.0.0.1:8501"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "UP"}


@app.get("/tools")
async def tools() -> dict[str, Any]:
    try:
        return {"tools": await gateway.list_tools()}
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@app.post("/chat")
async def chat(request: ChatRequest) -> dict[str, Any]:
    try:
        result = await agent.chat(request.message, request.history)
        return {"message": result.message, "tool_calls": result.tool_calls}
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
