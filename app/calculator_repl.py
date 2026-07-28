"""User-friendly command-line REPL."""

from collections.abc import Callable
from functools import wraps

from colorama import Fore, Style, init

from app.calculator import Calculator
from app.commands import (
    CalculateCommand,
    ClearCommand,
    LoadCommand,
    RedoCommand,
    SaveCommand,
    UndoCommand,
)
from app.exceptions import CalculatorError
from app.operations import OperationFactory


def help_section(title: str, entries):
    """Decorator that appends command metadata to a help-producing function."""
    def decorate(function: Callable[[], list[str]]):
        @wraps(function)
        def wrapped() -> list[str]:
            lines = function()
            lines.append(f"\n{title}:")
            current_entries = entries() if callable(entries) else entries
            lines.extend(
                f"  {name:<12} {description}"
                for name, description in current_entries.items()
            )
            return lines
        return wrapped
    return decorate


@help_section("Operations", OperationFactory.available_operations)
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
    init()
    calc = calculator or Calculator()
    print(f"{Fore.CYAN}Advanced Calculator. Type 'help' for commands.{Style.RESET_ALL}")
    while True:
        try:
            command = input("calc> ").strip().lower()
            if command == "exit":
                SaveCommand(calc).execute()
                print(f"{Fore.CYAN}Goodbye!{Style.RESET_ALL}")
                return
            if command == "help":
                print("\n".join(build_help()))
            elif command == "history":
                print("\n".join(map(str, calc.show_history())) or "History is empty")
            elif command == "clear":
                ClearCommand(calc).execute()
                print(f"{Fore.GREEN}History cleared{Style.RESET_ALL}")
            elif command == "undo":
                changed = UndoCommand(calc).execute()
                print(
                    f"{Fore.GREEN}Undone{Style.RESET_ALL}"
                    if changed else f"{Fore.YELLOW}Nothing to undo{Style.RESET_ALL}"
                )
            elif command == "redo":
                changed = RedoCommand(calc).execute()
                print(
                    f"{Fore.GREEN}Redone{Style.RESET_ALL}"
                    if changed else f"{Fore.YELLOW}Nothing to redo{Style.RESET_ALL}"
                )
            elif command == "save":
                SaveCommand(calc).execute()
                print(f"{Fore.GREEN}History saved{Style.RESET_ALL}")
            elif command == "load":
                loaded = LoadCommand(calc).execute()
                print(f"{Fore.GREEN}Loaded {loaded} calculation(s){Style.RESET_ALL}")
            elif command in OperationFactory.available_operations():
                first = input("First number: ")
                second = input("Second number: ")
                result = CalculateCommand(calc, command, first, second).execute()
                print(f"{Fore.GREEN}Result: {result}{Style.RESET_ALL}")
            elif command:
                print(f"{Fore.YELLOW}Unknown command: {command}. Type 'help'.{Style.RESET_ALL}")
        except EOFError:
            print(f"\n{Fore.CYAN}Input closed. Goodbye!{Style.RESET_ALL}")
            return
        except CalculatorError as exc:
            print(f"{Fore.RED}Error: {exc}{Style.RESET_ALL}")
        except KeyboardInterrupt:
            print("\nOperation cancelled")
