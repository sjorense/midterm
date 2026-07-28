"""Memento used by calculator undo and redo."""

from dataclasses import dataclass

from app.calculation import Calculation


@dataclass(frozen=True)
class CalculatorMemento:
    """Immutable snapshot wrapper around a copied history."""

    history: tuple[Calculation, ...]

    @classmethod
    def capture(cls, history: list[Calculation]) -> "CalculatorMemento":
        return cls(tuple(history))

    def restore(self) -> list[Calculation]:
        return list(self.history)
