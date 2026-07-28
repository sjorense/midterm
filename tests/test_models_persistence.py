from datetime import datetime
from decimal import Decimal

import pandas as pd
import pytest

from app.calculation import Calculation
from app.calculator_memento import CalculatorMemento
from app.exceptions import PersistenceError


def test_calculation_round_trip():
    calculation = Calculation("add", Decimal("1"), Decimal("2"))
    restored = Calculation.from_dict(calculation.to_dict())
    assert restored.to_dict() == calculation.to_dict()
    assert str(restored) == "add(1, 2) = 3"


def test_memento_copy():
    history = [Calculation("add", 1, 2)]
    restored = CalculatorMemento.capture(history).restore()
    history.clear()
    assert len(restored) == 1


def test_save_load(calculator):
    calculator.calculate("percent", 1, 4)
    calculator.save_history()
    calculator.history.clear()
    assert calculator.load_history() == 1
    assert calculator.history[0].result == Decimal("25")


def test_load_missing_file(calculator):
    assert calculator.load_history() == 0


def test_load_malformed_file(calculator):
    calculator.config.history_file.parent.mkdir(parents=True, exist_ok=True)
    calculator.config.history_file.write_text("wrong,column\n1,2\n", encoding="utf-8")
    with pytest.raises(PersistenceError, match="required columns"):
        calculator.load_history()


def test_load_malformed_values(calculator):
    calculator.config.history_file.parent.mkdir(parents=True, exist_ok=True)
    calculator.config.history_file.write_text(
        "operation,operand1,operand2,result,timestamp\n"
        "add,not-a-number,2,3,not-a-timestamp\n",
        encoding="utf-8",
    )
    with pytest.raises(PersistenceError, match="Could not load"):
        calculator.load_history()


def test_save_failure(calculator, monkeypatch):
    monkeypatch.setattr(pd.DataFrame, "to_csv", lambda *args, **kwargs: (_ for _ in ()).throw(OSError("disk")))
    with pytest.raises(PersistenceError, match="disk"):
        calculator.save_history()
