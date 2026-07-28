"""User-friendly command-line REPL."""

from collections.abc import Callable
from functools import wraps

from app.calculator import Calculator
from app.exceptions import CalculatorError
from app.operations import OperationFactory


def help_section(title: str, entries: dict[str, str]):
    """Decorator that appends command metadata to a help-producing function."""
    def decorate(function: Callable[[], list[str]]):
        @wraps(function)
        def wrapped() -> list[str]:
            lines = function()
            lines.append(f"\n{title}:")
            lines.extend(f"  {name:<12} {description}" for name, description in entries.items())
            return lines
        return wrapped
    return decorate


@help_section("Operations", OperationFactory.available_operations())
@help_section("History commands", {
    "history": "Display calculation history", "clear": "Clear history",
    "undo": "Undo the latest change", "redo": "Redo an undone change",
    "save": "Save history to CSV", "load": "Load history from CSV",
})
@help_section("General commands", {"help": "Display this menu", "exit": "Exit gracefully"})
def build_help() -> list[str]:
    """Build help dynamically through stacked decorators."""
    return ["Available commands"]


def calculator_repl(calculator: Calculator | None = None) -> None:
    calc = calculator or Calculator()
    print("Advanced Calculator. Type 'help' for commands.")
    while True:
        try:
            command = input("calc> ").strip().lower()
            if command == "exit":
                calc.save_history()
                print("Goodbye!")
                return
            if command == "help":
                print("\n".join(build_help()))
            elif command == "history":
                print("\n".join(map(str, calc.show_history())) or "History is empty")
            elif command == "clear":
                calc.clear_history()
                print("History cleared")
            elif command == "undo":
                print("Undone" if calc.undo() else "Nothing to undo")
            elif command == "redo":
                print("Redone" if calc.redo() else "Nothing to redo")
            elif command == "save":
                calc.save_history()
                print("History saved")
            elif command == "load":
                print(f"Loaded {calc.load_history()} calculation(s)")
            elif command in OperationFactory.available_operations():
                first = input("First number: ")
                second = input("Second number: ")
                print(f"Result: {calc.calculate(command, first, second)}")
            elif command:
                print(f"Unknown command: {command}. Type 'help'.")
        except (CalculatorError, EOFError) as exc:
            print(f"Error: {exc}")
        except KeyboardInterrupt:
            print("\nOperation cancelled")
