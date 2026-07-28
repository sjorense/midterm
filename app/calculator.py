"""Calculator facade with history, persistence, and design patterns."""

from decimal import Decimal, InvalidOperation, localcontext

import pandas as pd

from app.calculation import Calculation
from app.calculator_config import CalculatorConfig
from app.calculator_memento import CalculatorMemento
from app.exceptions import OperationError, PersistenceError
from app.history import AutoSaveObserver, HistoryObserver, LoggingObserver
from app.input_validators import InputValidator
from app.logger import Logger
from app.operations import Operation, OperationFactory


class Calculator:
    """Coordinate operations, history, observers, undo/redo, and CSV storage."""

    def __init__(self, config: CalculatorConfig | None = None) -> None:
        self.config = config or CalculatorConfig()
        self.config.log_dir.mkdir(parents=True, exist_ok=True)
        self.config.history_dir.mkdir(parents=True, exist_ok=True)
        self.logger = Logger.configure(self.config.log_file, self.config.default_encoding)
        self.history: list[Calculation] = []
        self._undo: list[CalculatorMemento] = []
        self._redo: list[CalculatorMemento] = []
        self._operation: Operation | None = None
        self.observers: list[HistoryObserver] = []
        self.add_observer(LoggingObserver())
        self.add_observer(AutoSaveObserver(self))
        self.logger.info(
            "Calculator initialized: precision=%s, max_history=%s, auto_save=%s",
            self.config.precision,
            self.config.max_history_size,
            self.config.auto_save,
        )

    def add_observer(self, observer: HistoryObserver) -> None:
        if observer not in self.observers:
            self.observers.append(observer)
            self.logger.info("Observer registered: %s", observer.__class__.__name__)

    def remove_observer(self, observer: HistoryObserver) -> None:
        if observer in self.observers:
            self.observers.remove(observer)
            self.logger.info("Observer removed: %s", observer.__class__.__name__)

    def set_operation(self, operation: Operation) -> None:
        self._operation = operation

    def calculate(self, operation: str, operand1, operand2) -> Decimal:
        self.set_operation(OperationFactory.create_operation(operation))
        return self.perform_operation(operand1, operand2)

    def perform_operation(self, operand1, operand2) -> Decimal:
        if self._operation is None:
            raise OperationError("No operation has been selected")
        a = InputValidator.validate_number(operand1, self.config)
        b = InputValidator.validate_number(operand2, self.config)
        try:
            with localcontext() as context:
                context.prec = max(self.config.precision + 8, 18)
                raw_result = self._operation.execute(a, b)
                quantum = Decimal(1).scaleb(-self.config.precision)
                result = raw_result.quantize(quantum).normalize()
        except (InvalidOperation, ArithmeticError) as exc:
            raise OperationError(f"Calculation failed: {exc}") from exc
        self._undo.append(CalculatorMemento.capture(self.history))
        self._redo.clear()
        calculation = Calculation(self._operation.name, a, b, result)
        self.history.append(calculation)
        self.history = self.history[-self.config.max_history_size:]
        for observer in tuple(self.observers):
            observer.update(calculation)
        return result

    def undo(self) -> bool:
        if not self._undo:
            self.logger.warning("Undo requested with an empty undo stack")
            return False
        self._redo.append(CalculatorMemento.capture(self.history))
        self.history = self._undo.pop().restore()
        self.logger.info("Undo completed; history size=%s", len(self.history))
        return True

    def redo(self) -> bool:
        if not self._redo:
            self.logger.warning("Redo requested with an empty redo stack")
            return False
        self._undo.append(CalculatorMemento.capture(self.history))
        self.history = self._redo.pop().restore()
        self.logger.info("Redo completed; history size=%s", len(self.history))
        return True

    def clear_history(self) -> None:
        self._undo.append(CalculatorMemento.capture(self.history))
        self._redo.clear()
        self.history.clear()
        self.logger.info("Calculation history cleared")

    def show_history(self) -> list[Calculation]:
        return list(self.history)

    def save_history(self) -> None:
        try:
            self.config.history_file.parent.mkdir(parents=True, exist_ok=True)
            columns = ["operation", "operand1", "operand2", "result", "timestamp"]
            frame = pd.DataFrame([item.to_dict() for item in self.history], columns=columns)
            frame.to_csv(
                self.config.history_file,
                index=False,
                encoding=self.config.default_encoding,
            )
            self.logger.info(
                "Saved %s calculation(s) to %s", len(self.history), self.config.history_file
            )
        except (OSError, ValueError, pd.errors.ParserError) as exc:
            self.logger.error("Could not save history: %s", exc)
            raise PersistenceError(f"Could not save history: {exc}") from exc

    def load_history(self) -> int:
        if not self.config.history_file.exists():
            self.logger.warning("History file does not exist: %s", self.config.history_file)
            return 0
        try:
            frame = pd.read_csv(
                self.config.history_file, encoding=self.config.default_encoding
            )
            required = {"operation", "operand1", "operand2", "result", "timestamp"}
            if not required.issubset(frame.columns):
                raise ValueError("CSV is missing required columns")
            loaded = [Calculation.from_dict(row) for row in frame.to_dict("records")]
            self.history = loaded[-self.config.max_history_size:]
            self._undo.clear()
            self._redo.clear()
            self.logger.info(
                "Loaded %s calculation(s) from %s",
                len(self.history),
                self.config.history_file,
            )
            return len(self.history)
        except (
            OSError,
            ValueError,
            TypeError,
            KeyError,
            InvalidOperation,
            pd.errors.ParserError,
        ) as exc:
            self.logger.error("Could not load history: %s", exc)
            raise PersistenceError(f"Could not load history: {exc}") from exc
