"""Environment-backed calculator configuration."""

from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
import codecs
import os
from pathlib import Path

from dotenv import load_dotenv

from app.exceptions import ConfigurationError


def _as_bool(value: str) -> bool:
    normalized = value.strip().lower()
    if normalized not in {"1", "true", "yes", "on", "0", "false", "no", "off"}:
        raise ConfigurationError(f"Invalid boolean configuration value: {value}")
    return normalized in {"1", "true", "yes", "on"}


def _project_path(value: str | Path, base_dir: Path) -> Path:
    """Resolve relative environment paths from the project directory."""
    path = Path(value).expanduser()
    return path.resolve() if path.is_absolute() else (base_dir / path).resolve()


@dataclass
class CalculatorConfig:
    """Validated calculator settings with sensible defaults."""

    base_dir: Path = field(default_factory=lambda: Path(__file__).resolve().parent.parent)
    log_dir: Path = field(init=False)
    history_dir: Path = field(init=False)
    log_file: Path = field(init=False)
    history_file: Path = field(init=False)
    max_history_size: int = field(init=False)
    auto_save: bool = field(init=False)
    precision: int = field(init=False)
    max_input_value: Decimal = field(init=False)
    default_encoding: str = field(init=False)

    def __post_init__(self) -> None:
        self.base_dir = Path(self.base_dir).resolve()
        load_dotenv(self.base_dir / ".env", override=False)
        self.log_dir = _project_path(
            os.getenv("CALCULATOR_LOG_DIR", "logs"), self.base_dir
        )
        self.history_dir = _project_path(
            os.getenv("CALCULATOR_HISTORY_DIR", "history"), self.base_dir
        )
        self.log_file = _project_path(
            os.getenv("CALCULATOR_LOG_FILE", self.log_dir / "calculator.log"),
            self.base_dir,
        )
        self.history_file = _project_path(
            os.getenv("CALCULATOR_HISTORY_FILE", self.history_dir / "calculator_history.csv"),
            self.base_dir,
        )
        try:
            self.max_history_size = int(os.getenv("CALCULATOR_MAX_HISTORY_SIZE", "100"))
            self.precision = int(os.getenv("CALCULATOR_PRECISION", "10"))
            self.max_input_value = Decimal(os.getenv("CALCULATOR_MAX_INPUT_VALUE", "1e12"))
        except (ValueError, InvalidOperation) as exc:
            raise ConfigurationError("Numeric configuration values are invalid") from exc
        self.auto_save = _as_bool(os.getenv("CALCULATOR_AUTO_SAVE", "true"))
        self.default_encoding = os.getenv("CALCULATOR_DEFAULT_ENCODING", "utf-8")
        self.validate()

    def validate(self) -> None:
        if self.max_history_size <= 0:
            raise ConfigurationError("CALCULATOR_MAX_HISTORY_SIZE must be positive")
        if self.precision < 0:
            raise ConfigurationError("CALCULATOR_PRECISION cannot be negative")
        if self.max_input_value <= 0:
            raise ConfigurationError("CALCULATOR_MAX_INPUT_VALUE must be positive")
        if not self.default_encoding:
            raise ConfigurationError("CALCULATOR_DEFAULT_ENCODING cannot be empty")
        try:
            codecs.lookup(self.default_encoding)
        except LookupError as exc:
            raise ConfigurationError(
                f"Unknown encoding: {self.default_encoding}"
            ) from exc
