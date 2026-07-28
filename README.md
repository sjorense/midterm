# Advanced Calculator Midterm

This command-line calculator builds on IS601 modules 1–6. It demonstrates the
Factory, Strategy, Memento, Observer, and Decorator design patterns; validates
bounded decimal inputs; provides undo/redo; logs calculations; and persists
history with pandas.

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` if different log/history locations, precision, input bounds, encoding,
history limits, or auto-save behavior are needed.

## Usage

Run `python main.py`, then enter one of:

`add`, `subtract`, `multiply`, `divide`, `power`, `root`, `modulus`,
`int_divide`, `percent`, `abs_diff`, `history`, `clear`, `undo`, `redo`,
`save`, `load`, `help`, or `exit`.

Each arithmetic command accepts exactly two numbers. `root 81 2` conceptually
means the second root of 81; `percent 1 4` produces 25.

The help menu is generated from the operation Factory registry through stacked
decorators. Adding a registered operation therefore updates help without a
separate hard-coded operation list. This fulfills the required advanced feature.

## Tests and CI

Run `pytest`. The configuration measures the `app` package and fails below 90%
coverage. `.github/workflows/python-app.yml` performs the same check for pushes
and pull requests to `main`.

## Git workflow

The repository should be initialized with `git init`, committed in logical stages,
and connected to the student's own GitHub repository. Do not copy another
project's `.git` directory. Example stages are scaffold/configuration, operations,
history/persistence, REPL, tests, and documentation.
