# Advanced Calculator Midterm

This command-line calculator builds on IS601 modules 1–6. It demonstrates the
Factory, Strategy, Memento, Observer, Decorator, and Command design patterns;
validates bounded decimal inputs; provides undo/redo; logs calculations; and
persists history with pandas. Color-coded terminal output makes successful
results, warnings, and errors easy to distinguish.

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Relative file paths are resolved from the project directory, so the application
works consistently even when launched from another directory.

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `CALCULATOR_LOG_DIR` | `logs` | Directory containing application logs |
| `CALCULATOR_HISTORY_DIR` | `history` | Directory containing CSV history |
| `CALCULATOR_LOG_FILE` | `logs/calculator.log` | Detailed log destination |
| `CALCULATOR_HISTORY_FILE` | `history/calculator_history.csv` | CSV destination |
| `CALCULATOR_MAX_HISTORY_SIZE` | `100` | Maximum retained calculations |
| `CALCULATOR_AUTO_SAVE` | `true` | Save CSV after every calculation |
| `CALCULATOR_PRECISION` | `10` | Decimal places retained in results |
| `CALCULATOR_MAX_INPUT_VALUE` | `1e12` | Absolute operand limit |
| `CALCULATOR_DEFAULT_ENCODING` | `utf-8` | Log and CSV encoding |

Invalid numeric, Boolean, encoding, and range settings are rejected at startup
with a clear `ConfigurationError`.

## Usage

Run `python main.py`, then enter one of:

`add`, `subtract`, `multiply`, `divide`, `power`, `root`, `modulus`,
`int_divide`, `percent`, `abs_diff`, `history`, `clear`, `undo`, `redo`,
`save`, `load`, `help`, or `exit`.

The REPL prompts separately for each operand. For example:

```text
calc> root
First number: 81
Second number: 2
Result: 9

calc> percent
First number: 1
Second number: 4
Result: 25
```

Every arithmetic command accepts exactly two finite numbers within the configured
limit. Division, modulus, integer division, and percentage reject a zero second
operand. Roots reject zero degrees and invalid roots of negative numbers.

## Architecture and optional features

- **Factory/Strategy:** `OperationFactory` constructs interchangeable two-operand
  operation objects.
- **Memento:** immutable history snapshots support undo and redo.
- **Observer:** `LoggingObserver` records every calculation and
  `AutoSaveObserver` writes history after each calculation when enabled.
- **Decorator:** stacked help decorators query the live Factory registry, so a
  newly registered operation appears without editing the help menu.
- **Command:** calculate, clear, undo, redo, save, and load requests are
  encapsulated in reusable command objects.
- **Color output:** Colorama visually distinguishes success, warning, error, and
  informational terminal messages on all supported platforms.

These implement all three optional-feature choices in the assignment.

## Persistence and logging

History is stored with pandas using the columns `operation`, `operand1`,
`operand2`, `result`, and `timestamp`. Missing files return an empty history;
malformed files produce a readable `PersistenceError` and an ERROR log rather
than crashing with a pandas or Decimal exception.

The configured log file records application initialization, observer changes,
every calculation, saves, loads, history changes, and failed or unavailable
actions using INFO, WARNING, and ERROR levels.

## Tests and CI

Run:

```bash
pytest
```

The test suite includes parameterized operation tests, invalid input and
configuration cases, malformed CSV recovery, observer behavior, Memento
transitions, Command objects, dynamic decorated help, and REPL flows. The
configuration measures the entire `app` package and fails below 90% coverage.

`.github/workflows/python-app.yml` checks out the repository, installs Python
3.12 and all requirements, and runs the same coverage-gated suite for every push
and pull request targeting `main`.

## Git workflow

Development is organized into descriptive commits for configuration, application
patterns, the REPL, tests, documentation, and rubric-driven enhancements. Feature
work is performed on a branch and merged into `main` after verification.

## Troubleshooting

- Run commands from the activated virtual environment so pandas, dotenv, and
  Colorama are available.
- Check the ERROR entries in `logs/calculator.log` when CSV persistence fails.
- Delete or repair a malformed history CSV; the application will never silently
  accept missing columns or invalid values.
- Confirm `.env` paths are writable and the selected text encoding is installed.
