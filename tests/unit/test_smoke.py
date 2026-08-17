from dockcast import __version__
from dockcast.config import Settings


def test_package_imports() -> None:
    assert __version__ == "0.1.0"


def test_default_forecast_horizon_is_30_minutes(monkeypatch) -> None:
    monkeypatch.delenv("FORECAST_HORIZON_MINUTES", raising=False)
    assert Settings().forecast_horizon_minutes == 30


def test_forecast_horizon_can_be_overridden(monkeypatch) -> None:
    monkeypatch.setenv("FORECAST_HORIZON_MINUTES", "15")
    assert Settings().forecast_horizon_minutes == 15
