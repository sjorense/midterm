"""Tests for the optional Command design pattern."""

from decimal import Decimal

from app.commands import (
    CalculateCommand,
    ClearCommand,
    LoadCommand,
    RedoCommand,
    SaveCommand,
    UndoCommand,
)


def test_calculate_undo_redo_and_clear_commands(calculator):
    command = CalculateCommand(calculator, "multiply", "3", "4")
    assert command.execute() == Decimal("12")
    assert UndoCommand(calculator).execute() is True
    assert RedoCommand(calculator).execute() is True
    assert ClearCommand(calculator).execute() is None
    assert calculator.history == []


def test_save_and_load_commands(calculator):
    CalculateCommand(calculator, "add", "2", "3").execute()
    assert SaveCommand(calculator).execute() is None
    calculator.history.clear()
    assert LoadCommand(calculator).execute() == 1
