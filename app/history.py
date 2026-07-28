"""Observer implementations for calculation events."""

from abc import ABC, abstractmethod
import logging
from typing import TYPE_CHECKING

from app.calculation import Calculation

if TYPE_CHECKING:
    from app.calculator import Calculator


class HistoryObserver(ABC):
    """Observer interface."""

    @abstractmethod
    def update(self, calculation: Calculation) -> None:
        """React to a new calculation."""


class LoggingObserver(HistoryObserver):
    """Log every completed calculation."""

    def update(self, calculation: Calculation) -> None:
        logging.getLogger("calculator").info("Calculation: %s", calculation)


class AutoSaveObserver(HistoryObserver):
    """Save the full history after each calculation when enabled."""

    def __init__(self, calculator: "Calculator") -> None:
        self.calculator = calculator

    def update(self, calculation: Calculation) -> None:
        if self.calculator.config.auto_save:
            self.calculator.save_history()
