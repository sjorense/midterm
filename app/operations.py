"""Arithmetic operations and their Factory."""

from abc import ABC, abstractmethod
from decimal import Decimal, InvalidOperation
from typing import ClassVar

from app.exceptions import OperationError


class Operation(ABC):
    """Strategy interface for two-operand calculations."""

    name: ClassVar[str]
    description: ClassVar[str]

    @abstractmethod
    def execute(self, a: Decimal, b: Decimal) -> Decimal:
        """Return the result for operands a and b."""


class Addition(Operation):
    name, description = "add", "Add two numbers"
    def execute(self, a, b): return a + b


class Subtraction(Operation):
    name, description = "subtract", "Subtract the second number"
    def execute(self, a, b): return a - b


class Multiplication(Operation):
    name, description = "multiply", "Multiply two numbers"
    def execute(self, a, b): return a * b


class Division(Operation):
    name, description = "divide", "Divide the first number by the second"
    def execute(self, a, b):
        if b == 0:
            raise OperationError("Division by zero is not allowed")
        return a / b


class Power(Operation):
    name, description = "power", "Raise the first number to the second"
    def execute(self, a, b):
        try:
            result = a.__pow__(b)
            if not result.is_finite():
                raise InvalidOperation
            return result
        except (InvalidOperation, ValueError, OverflowError) as exc:
            raise OperationError("Invalid power operation") from exc


class Root(Operation):
    name, description = "root", "Calculate the nth root (number, n)"
    def execute(self, a, b):
        if b == 0:
            raise OperationError("Zero root is undefined")
        if a < 0:
            if b != b.to_integral_value() or int(b) % 2 == 0:
                raise OperationError("Negative numbers require an odd integer root")
            return -((-a) ** (Decimal(1) / b))
        return a ** (Decimal(1) / b)


class Modulus(Operation):
    name, description = "modulus", "Return the division remainder"
    def execute(self, a, b):
        if b == 0:
            raise OperationError("Modulus by zero is not allowed")
        return a % b


class IntegerDivision(Operation):
    name, description = "int_divide", "Divide and discard the fractional part"
    def execute(self, a, b):
        if b == 0:
            raise OperationError("Integer division by zero is not allowed")
        return Decimal(int(a / b))


class Percentage(Operation):
    name, description = "percent", "Calculate (first / second) × 100"
    def execute(self, a, b):
        if b == 0:
            raise OperationError("Percentage denominator cannot be zero")
        return (a / b) * Decimal(100)


class AbsoluteDifference(Operation):
    name, description = "abs_diff", "Calculate the absolute difference"
    def execute(self, a, b): return abs(a - b)


class OperationFactory:
    """Factory registry for operation construction and discovery."""

    _operations = {
        cls.name: cls for cls in (
            Addition, Subtraction, Multiplication, Division, Power, Root,
            Modulus, IntegerDivision, Percentage, AbsoluteDifference,
        )
    }

    @classmethod
    def register_operation(cls, operation: type[Operation]) -> None:
        """Register an operation so the Factory and help menu discover it."""
        if not operation.name or not operation.description:
            raise OperationError("Registered operations require a name and description")
        cls._operations[operation.name] = operation

    @classmethod
    def create_operation(cls, name: str) -> Operation:
        try:
            return cls._operations[name.lower()]()
        except KeyError as exc:
            raise OperationError(f"Unknown operation: {name}") from exc

    @classmethod
    def available_operations(cls) -> dict[str, str]:
        return {name: operation.description for name, operation in cls._operations.items()}
