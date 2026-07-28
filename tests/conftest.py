from pathlib import Path

import pytest

from app.calculator import Calculator
from app.calculator_config import CalculatorConfig


@pytest.fixture
def calculator(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Calculator:
    monkeypatch.setenv("CALCULATOR_LOG_DIR", str(tmp_path / "logs"))
    monkeypatch.setenv("CALCULATOR_HISTORY_DIR", str(tmp_path / "history"))
    monkeypatch.setenv("CALCULATOR_LOG_FILE", str(tmp_path / "logs" / "calculator.log"))
    monkeypatch.setenv(
        "CALCULATOR_HISTORY_FILE", str(tmp_path / "history" / "history.csv")
    )
    monkeypatch.setenv("CALCULATOR_AUTO_SAVE", "false")
    return Calculator(CalculatorConfig(base_dir=tmp_path))
