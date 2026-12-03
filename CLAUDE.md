# Slack Status CLI - Development Guidelines

A single-file Python CLI. All application code lives in the executable script `slack-status`, which has no `.py` extension so it runs as a command.

## Build & Run Commands
- Install runtime dependencies: `pip install -r requirements.txt`
- Install development tools: `pip install -r requirements-dev.txt` (this also installs the runtime dependencies)
- Run application: `./slack-status --help`
- Run all tests: `python3 -m pytest tests`
- Run single test: `python3 -m pytest tests/test_until_option.py::test_format_clock_time -v`
- Lint: `python3 -m ruff check slack-status tests`. Name the script explicitly, because ruff only finds `.py` files on its own and `ruff check .` skips it.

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
- **pip** with `requirements.txt` (runtime) and `requirements-dev.txt` (development) for dependencies. Versions are minimums, not pins.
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
├── tests/                  # pytest tests
├── docs/prd.md             # Product requirements
├── requirements.txt        # Runtime dependencies
├── requirements-dev.txt    # Development tools
├── config.example.json     # Example token config; config.json is gitignored
├── LICENSE                 # MIT license
└── README.md               # User documentation
```
