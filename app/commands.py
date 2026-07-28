"""Command-pattern objects for calculator requests."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal
from typing import Any

from app.calculator import Calculator


class Command(ABC):
    """Encapsulate a user request as an executable object."""

    @abstractmethod
    def execute(self) -> Any:
        """Execute the request."""


@dataclass
class CalculateCommand(Command):
    calculator: Calculator
    operation: str
    operand1: Any
    operand2: Any

    def execute(self) -> Decimal:
        return self.calculator.calculate(self.operation, self.operand1, self.operand2)


@dataclass
class UndoCommand(Command):
    calculator: Calculator

    def execute(self) -> bool:
        return self.calculator.undo()


@dataclass
class RedoCommand(Command):
    calculator: Calculator

    def execute(self) -> bool:
        return self.calculator.redo()


@dataclass
class ClearCommand(Command):
    calculator: Calculator

    def execute(self) -> None:
        self.calculator.clear_history()


@dataclass
class SaveCommand(Command):
    calculator: Calculator

    def execute(self) -> None:
        self.calculator.save_history()


@dataclass
class LoadCommand(Command):
    calculator: Calculator

    def execute(self) -> int:
        return self.calculator.load_history()
