"""Configuration module for Graphiti MCP Server."""

import os
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Gemini API Configuration
    gemini_api_key: str = Field(
        default="",
        description="Google Gemini API key",
        alias="GEMINI_API_KEY",
    )

    # FalkorDB Configuration
    falkordb_host: str = Field(
        default="localhost",
        description="FalkorDB host",
        alias="FALKORDB_HOST",
    )
    falkordb_port: int = Field(
        default=6379,
        description="FalkorDB port",
        alias="FALKORDB_PORT",
    )


    # MCP Server Configuration
    mcp_server_name: str = Field(
        default="graphiti-mcp",
        description="MCP server name",
        alias="MCP_SERVER_NAME",
    )
    mcp_log_level: str = Field(
        default="INFO",
        description="Logging level",
        alias="MCP_LOG_LEVEL",
    )


# Global settings instance
settings = Settings()
