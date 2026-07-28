"""Calculation value object."""

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from typing import Any

from app.operations import OperationFactory


@dataclass
class Calculation:
    """A serializable record of a completed calculation."""

    operation: str
    operand1: Decimal
    operand2: Decimal
    result: Decimal | None = None
    timestamp: datetime = field(default_factory=datetime.now)

    def __post_init__(self) -> None:
        self.operand1 = Decimal(str(self.operand1))
        self.operand2 = Decimal(str(self.operand2))
        if self.result is None:
            self.result = OperationFactory.create_operation(self.operation).execute(
                self.operand1, self.operand2
            )
        else:
            self.result = Decimal(str(self.result))

    def to_dict(self) -> dict[str, str]:
        return {
            "operation": self.operation,
            "operand1": str(self.operand1),
            "operand2": str(self.operand2),
            "result": str(self.result),
            "timestamp": self.timestamp.isoformat(),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Calculation":
        return cls(
            operation=str(data["operation"]),
            operand1=Decimal(str(data["operand1"])),
            operand2=Decimal(str(data["operand2"])),
            result=Decimal(str(data["result"])),
            timestamp=datetime.fromisoformat(str(data["timestamp"])),
        )

    def __str__(self) -> str:
        return f"{self.operation}({self.operand1}, {self.operand2}) = {self.result}"
