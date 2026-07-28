from decimal import Decimal

import pytest

from app.exceptions import OperationError
from app.operations import Operation, OperationFactory


@pytest.mark.parametrize(("name", "a", "b", "expected"), [
    ("add", "8", "2", "10"), ("subtract", "8", "2", "6"),
    ("multiply", "8", "2", "16"), ("divide", "8", "2", "4"),
    ("power", "2", "3", "8"), ("root", "81", "2", "9"),
    ("root", "-27", "3", "-3"), ("modulus", "8", "3", "2"),
    ("int_divide", "-7", "2", "-3"), ("percent", "1", "4", "25"),
    ("abs_diff", "2", "8", "6"),
])
def test_operations(name, a, b, expected):
    result = OperationFactory.create_operation(name).execute(Decimal(a), Decimal(b))
    assert result == Decimal(expected)


@pytest.mark.parametrize(("name", "a", "b"), [
    ("divide", "1", "0"), ("modulus", "1", "0"), ("int_divide", "1", "0"),
    ("percent", "1", "0"), ("root", "4", "0"), ("root", "-4", "2"),
    ("root", "-4", "2.5"),
])
def test_operation_errors(name, a, b):
    with pytest.raises(OperationError):
        OperationFactory.create_operation(name).execute(Decimal(a), Decimal(b))


def test_unknown_operation():
    with pytest.raises(OperationError, match="Unknown"):
        OperationFactory.create_operation("nope")


def test_invalid_power():
    with pytest.raises(OperationError, match="Invalid power"):
        OperationFactory.create_operation("power").execute(Decimal("0"), Decimal("-1"))


def test_rejects_incomplete_operation_registration():
    class IncompleteOperation(Operation):
        name = ""
        description = ""

        def execute(self, a, b):
            return a

    with pytest.raises(OperationError, match="require"):
        OperationFactory.register_operation(IncompleteOperation)


def test_operation_discovery():
    assert "abs_diff" in OperationFactory.available_operations()
