from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


ENABLED_TOOLS = frozenset(
    {
        "get_prices",
        "evaluate_price_change",
        "search_products",
        "get_product_details",
        "get_catalog_errors",
        "get_marketplace_requirements",
        "validate_product",
        "sync_prices",
        "update_price",
        "propose_catalog_correction",
        "publish_product",
    }
)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    sarvam_api_key: str = Field(default="", alias="SARVAM_API_KEY")
    sarvam_model: str = Field(default="glm5.3-flash", alias="SARVAM_MODEL")
    sarvam_base_url: str = Field(default="https://api.sarvam.ai", alias="SARVAM_BASE_URL")

    mcp_server_url: str = Field(default="http://localhost:8080/mcp", alias="MCP_SERVER_URL")
    mcp_authorization: str = Field(default="", alias="MCP_AUTHORIZATION")
    mcp_username: str = Field(default="", alias="MCP_USERNAME")
    mcp_password: str = Field(default="", alias="MCP_PASSWORD")

    harness_api_url: str = Field(default="http://localhost:8000", alias="HARNESS_API_URL")
    tool_log_path: str = Field(default="logs/tool_calls.jsonl", alias="TOOL_LOG_PATH")
    max_agent_turns: int = Field(default=4, alias="MAX_AGENT_TURNS", ge=1, le=8)


@lru_cache
def get_settings() -> Settings:
    return Settings()
