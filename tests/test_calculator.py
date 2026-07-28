from decimal import Decimal

import pytest

from app.exceptions import OperationError, ValidationError
from app.history import AutoSaveObserver, LoggingObserver
from app.operations import Addition, Operation


def test_calculate_history_undo_redo(calculator):
    assert calculator.calculate("add", "1", "2") == Decimal("3")
    assert len(calculator.show_history()) == 1
    assert calculator.undo() is True
    assert calculator.show_history() == []
    assert calculator.undo() is False
    assert calculator.redo() is True
    assert len(calculator.history) == 1
    assert calculator.redo() is False


def test_new_calculation_clears_redo(calculator):
    calculator.calculate("add", 1, 1)
    calculator.undo()
    calculator.calculate("multiply", 2, 3)
    assert calculator.redo() is False


def test_strategy_and_clear(calculator):
    with pytest.raises(OperationError, match="No operation"):
        calculator.perform_operation(1, 2)
    calculator.set_operation(Addition())
    assert calculator.perform_operation(2, 3) == 5
    calculator.clear_history()
    assert not calculator.history
    assert calculator.undo()


def test_arithmetic_failure_is_wrapped(calculator):
    class FailingOperation(Operation):
        name = "failing"
        description = "Always fails"

        def execute(self, a, b):
            raise ArithmeticError("numeric failure")

    calculator.set_operation(FailingOperation())
    with pytest.raises(OperationError, match="Calculation failed"):
        calculator.perform_operation(1, 2)


@pytest.mark.parametrize("value", ["abc", "NaN", "Infinity", "1000000000001"])
def test_invalid_inputs(calculator, value):
    with pytest.raises(ValidationError):
        calculator.calculate("add", value, 1)


def test_observer_management(calculator):
    observer = LoggingObserver()
    calculator.add_observer(observer)
    calculator.add_observer(observer)
    assert calculator.observers.count(observer) == 1
    calculator.remove_observer(observer)
    calculator.remove_observer(observer)


def test_auto_save_observer(calculator, monkeypatch):
    called = []
    monkeypatch.setattr(calculator, "save_history", lambda: called.append(True))
    calculator.config.auto_save = True
    AutoSaveObserver(calculator).update(None)
    assert called == [True]
