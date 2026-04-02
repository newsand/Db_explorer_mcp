from __future__ import annotations

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class AppConfig(BaseSettings):
    """Load DB Explorer MCP configuration from environment variables."""

    model_config = SettingsConfigDict(
        env_prefix="DB_EXPLORER_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    postgres_dsn: str = Field(validation_alias="POSTGRES_DSN")

    mcp_transport: str = "stdio"
    mcp_host: str = "0.0.0.0"
    mcp_port: int = 8000
    mcp_path: str = "/mcp"

    max_rows: int = 500
    max_timeout_ms: int = 10_000
    statement_timeout_ms: int = 5_000
    lock_timeout_ms: int = 1_000
    idle_in_transaction_session_timeout_ms: int = 5_000

