# Slack Status CLI - Development Guidelines

A single-file Python CLI. All application code lives in the executable script `slack-status`, which has no `.py` extension so it runs as a command. The script runs through uv: its first line is `#!/usr/bin/env -S uv run --script`, and the `# /// script` block below it declares the dependencies uv installs into an isolated environment.

## Build & Run Commands
- Run application: `./slack-status --help`. uv builds the environment on first use, so there is no install step.
- Install development tools: `pip install -r requirements-dev.txt`. This also installs the runtime dependencies, which the tests need because they import the script with the development interpreter.
- Refresh the lock after changing dependencies: `uv lock --script slack-status`
- Run all tests: `python3 -m pytest tests`
- Run single test: `python3 -m pytest tests/test_until_option.py::test_format_clock_time -v`
- Lint: `python3 -m ruff check slack-status tests`. Name the script explicitly, because ruff only finds `.py` files on its own and `ruff check .` skips it.

## Script Header
- Keep the uv shebang and the `# /// script` block at the top of `slack-status`. Users call the script by absolute path from other project directories, where `python3` resolves to an interpreter or virtual environment that lacks `slack_sdk`, so a `#!/usr/bin/env python3` shebang fails there with `ModuleNotFoundError`. `tests/test_script_header.py` guards this.
- When runtime dependencies change, update the `# /// script` block and `requirements.txt` together, then refresh `slack-status.lock`. uv reads the block, pip reads `requirements.txt`, and the test fails if they differ.

## Code Style Guidelines
- Use **type hints** everywhere (functions, classes, variables)
- **Imports**: Use isort order, with absolute imports
- **Naming**: snake_case for variables/functions, PascalCase for classes
- Use descriptive names with auxiliary verbs (is_active, has_permission)
- **I/O**: Slack calls are synchronous, through `slack_sdk.WebClient`. Keep new calls synchronous so the script stays a plain run-and-exit command.
- **Errors**: Handle errors at function start; use early returns and guard clauses
- Use **PEP 257 docstrings** for all functions and classes
- **String formatting**: Always use f-strings
- Line length: 120 characters maximum
- **Tests**: Write unique test filenames. The script cannot be imported by name, so each test file loads it with `importlib` (see `load_cli` in `tests/test_until_option.py`).

## Development Tools
- **uv** runs the script and pins its dependencies in `slack-status.lock`
- **pip** with `requirements.txt` (runtime) and `requirements-dev.txt` (development) for the test and lint environment. Versions there are minimums, not pins.
- **Ruff** for linting
- **pytest** for testing

## Best Practices
- Follow **single responsibility principle** for functions and classes
- Use **composition over inheritance** where appropriate
- Implement proper **error handling** with specific exception types
- Write **comprehensive tests** for all public interfaces
- Use **dependency injection** for better testability
- Follow **12-factor app principles** for configuration management

## Project Structure
```
slack-status-cli/
├── slack-status            # The CLI: all application code
├── slack-status.lock       # uv lock file pinning the script's dependencies
├── tests/                  # pytest tests
├── docs/prd.md             # Product requirements
├── requirements.txt        # Runtime dependencies
├── requirements-dev.txt    # Development tools
├── config.example.json     # Example token config; config.json is gitignored
├── LICENSE                 # MIT license
└── README.md               # User documentation
```
