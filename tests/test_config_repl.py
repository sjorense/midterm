from pathlib import Path

import pytest

from app.calculator_config import CalculatorConfig
from app.calculator_repl import build_help, calculator_repl
from app.exceptions import ConfigurationError
from app.operations import Operation, OperationFactory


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


def test_invalid_boolean_and_encoding(tmp_path, monkeypatch):
    monkeypatch.setenv("CALCULATOR_AUTO_SAVE", "perhaps")
    with pytest.raises(ConfigurationError, match="boolean"):
        CalculatorConfig(tmp_path)
    monkeypatch.setenv("CALCULATOR_AUTO_SAVE", "false")
    monkeypatch.setenv("CALCULATOR_DEFAULT_ENCODING", "not-an-encoding")
    with pytest.raises(ConfigurationError, match="encoding"):
        CalculatorConfig(tmp_path)


def test_relative_paths_resolve_from_project(tmp_path, monkeypatch):
    monkeypatch.setenv("CALCULATOR_LOG_DIR", "custom-logs")
    monkeypatch.setenv("CALCULATOR_HISTORY_DIR", "custom-history")
    monkeypatch.setenv("CALCULATOR_LOG_FILE", "custom-logs/app.log")
    monkeypatch.setenv("CALCULATOR_HISTORY_FILE", "custom-history/data.csv")
    config = CalculatorConfig(tmp_path)
    assert config.log_file == tmp_path / "custom-logs" / "app.log"
    assert config.history_file == tmp_path / "custom-history" / "data.csv"


def test_dynamic_help():
    help_text = "\n".join(build_help())
    assert "abs_diff" in help_text
    assert "History commands" in help_text


def test_dynamic_help_discovers_registered_operation():
    class DynamicOperation(Operation):
        name = "dynamic_test"
        description = "Discovered after REPL import"

        def execute(self, a, b):
            return a + b

    OperationFactory.register_operation(DynamicOperation)
    assert "dynamic_test" in "\n".join(build_help())
    OperationFactory._operations.pop("dynamic_test")


def test_repl_help_calculate_exit(calculator, monkeypatch, capsys):
    answers = iter(["help", "add", "2", "3", "history", "exit"])
    monkeypatch.setattr("builtins.input", lambda prompt="": next(answers))
    calculator_repl(calculator)
    output = capsys.readouterr().out
    assert "Result: 5" in output
    assert "add(2, 3) = 5" in output
    assert "Goodbye!" in output


def test_repl_history_commands_and_errors(calculator, monkeypatch, capsys):
    answers = iter([
        "undo", "redo", "clear", "save", "load", "unknown",
        "divide", "1", "0", "exit",
    ])
    monkeypatch.setattr("builtins.input", lambda prompt="": next(answers))
    calculator_repl(calculator)
    output = capsys.readouterr().out
    assert "Nothing to undo" in output
    assert "Nothing to redo" in output
    assert "Unknown command" in output
    assert "Division by zero" in output


def test_repl_eof_and_keyboard_interrupt(calculator, monkeypatch, capsys):
    monkeypatch.setattr(
        "builtins.input", lambda prompt="": (_ for _ in ()).throw(EOFError())
    )
    calculator_repl(calculator)
    assert "Input closed" in capsys.readouterr().out

    answers = iter([KeyboardInterrupt(), "exit"])
    def interrupt_once(prompt=""):
        value = next(answers)
        if isinstance(value, BaseException):
            raise value
        return value
    monkeypatch.setattr("builtins.input", interrupt_once)
    calculator_repl(calculator)
    assert "Operation cancelled" in capsys.readouterr().out
