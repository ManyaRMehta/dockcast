"""Application configuration boundary.

The bootstrap keeps configuration intentionally small. Feature-specific settings will be
added only when the corresponding feature is implemented.
"""
import os
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Settings:
    """Settings read from environment variables with development-safe defaults."""

    environment: str = field(default_factory=lambda: os.getenv("DOCKCAST_ENV", "development"))
    database_url: str = field(
        default_factory=lambda: os.getenv(
            "DATABASE_URL",
            "postgresql://dockcast:dockcast@localhost:5432/dockcast",
        )
    )
    model_path: str = field(
        default_factory=lambda: os.getenv("MODEL_PATH", "models/dockcast_model.joblib")
    )
    forecast_horizon_minutes: int = field(
        default_factory=lambda: int(os.getenv("FORECAST_HORIZON_MINUTES", "30"))
    )
