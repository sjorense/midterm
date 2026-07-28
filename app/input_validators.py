"""Input validation helpers."""

from decimal import Decimal, InvalidOperation
from typing import Any

from app.calculator_config import CalculatorConfig
from app.exceptions import ValidationError


class InputValidator:
    """Convert user input to bounded, finite Decimal values."""

    @staticmethod
    def validate_number(value: Any, config: CalculatorConfig) -> Decimal:
        try:
            number = Decimal(str(value).strip())
        except (InvalidOperation, ValueError, AttributeError) as exc:
            raise ValidationError(f"Invalid number: {value!r}") from exc
        if not number.is_finite():
            raise ValidationError("Input must be a finite number")
        if abs(number) > config.max_input_value:
            raise ValidationError(
                f"Input exceeds maximum value {config.max_input_value}"
            )
        return number
