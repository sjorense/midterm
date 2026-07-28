from pathlib import Path

import pytest

from app.calculator_config import CalculatorConfig
from app.calculator_repl import build_help, calculator_repl
from app.exceptions import ConfigurationError


def test_config_defaults(tmp_path, monkeypatch):
    for key in ("CALCULATOR_LOG_DIR", "CALCULATOR_HISTORY_DIR",
                "CALCULATOR_LOG_FILE", "CALCULATOR_HISTORY_FILE"):
        monkeypatch.delenv(key, raising=False)
    config = CalculatorConfig(tmp_path)
    assert config.max_history_size > 0
    assert config.log_dir == tmp_path / "logs"


@pytest.mark.parametrize(("key", "value"), [
    ("CALCULATOR_MAX_HISTORY_SIZE", "0"),
    ("CALCULATOR_PRECISION", "-1"),
    ("CALCULATOR_MAX_INPUT_VALUE", "0"),
    ("CALCULATOR_DEFAULT_ENCODING", ""),
])
def test_invalid_config(tmp_path, monkeypatch, key, value):
    monkeypatch.setenv(key, value)
    with pytest.raises(ConfigurationError):
        CalculatorConfig(tmp_path)


def test_non_numeric_config(tmp_path, monkeypatch):
    monkeypatch.setenv("CALCULATOR_PRECISION", "bad")
    with pytest.raises(ConfigurationError, match="Numeric"):
        CalculatorConfig(tmp_path)


def test_dynamic_help():
    help_text = "\n".join(build_help())
    assert "abs_diff" in help_text
    assert "History commands" in help_text


def test_repl_help_calculate_exit(calculator, monkeypatch, capsys):
    answers = iter(["help", "add", "2", "3", "history", "exit"])
    monkeypatch.setattr("builtins.input", lambda prompt="": next(answers))
    calculator_repl(calculator)
    output = capsys.readouterr().out
    assert "Result: 5" in output
    assert "add(2, 3) = 5" in output
    assert "Goodbye!" in output
