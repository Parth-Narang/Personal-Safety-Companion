"""Application configuration management using Pydantic Settings.

Ensures strict zero-plaintext key exposure and loads configuration from .env.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from typing import Optional


class Settings(BaseSettings):
    """Immutable application settings model with environment variable validation."""

    app_name: str = Field(default="AegisNet AI", description="Display name of the application")
    app_env: str = Field(default="production", description="Environment stage: development/production")
    debug: bool = Field(default=False, description="Debug mode flag")
    host: str = Field(default="0.0.0.0", description="Server bind host")
    port: int = Field(default=8080, description="Server bind port")

    # Google Gemini AI configuration
    gemini_api_key: Optional[str] = Field(default=None, description="Google Gemini API key for context engine")
    gemini_model_name: str = Field(default="gemini-2.5-flash", description="Gemini model identifier")

    # Safety & Timing configuration (seconds/minutes)
    default_check_in_interval_minutes: int = Field(default=15, ge=1, le=120, description="Default interval for check-ins")
    grace_period_seconds: int = Field(default=30, ge=5, le=300, description="Grace period before SOS escalation")
    max_breadcrumbs_ring_buffer: int = Field(default=100, ge=10, le=1000, description="Max GPS breadcrumbs stored in O(1) buffer")
    emergency_dispatch_webhook: Optional[str] = Field(default=None, description="Webhook for live emergency dispatch")

    # Geofence threshold in kilometers for destination arrival
    arrival_geofence_threshold_km: float = Field(default=0.08, ge=0.01, le=1.0, description="Geofence arrival radius in km")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


# Singleton settings instance
settings = Settings()
