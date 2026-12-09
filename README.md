# Slack Status CLI

A Python command-line tool that sets your Slack presence, status text and emoji, and Do Not Disturb (DND) across several workspaces with one command.

## Features

- **Multi-workspace**: one command updates every workspace you have a token for.
- **Token loading**: tokens come from an environment variable, a JSON or YAML config file, or both.
- **Status control**: presence (auto or away), status text and emoji, status expiry, and DND.
- **Clock-time mode**: `--until 5pm` turns DND on until 5pm, expires the status at 5pm, and writes "until 5pm" into the status text.
- **Dry run**: preview the calls a command would make without contacting Slack.
- **Per-workspace error handling**: a failure in one workspace is logged and the others still run.

## Installation

The script runs through [uv](https://docs.astral.sh/uv/). It declares its own dependencies, and uv builds a separate environment for it on first use, so it works from any directory, whichever Python version or virtual environment is active there.

1. Install uv, for example with `brew install uv`.

2. Clone this repository:
   ```bash
   git clone <repository-url>
   cd slack-status-cli
   ```

3. Run it:
   ```bash
   ./slack-status --help
   ```

The first run downloads `slack_sdk` and `PyYAML` into uv's cache, at the versions pinned in `slack-status.lock`. Later runs reuse that environment.

Anything that runs the script outside your login shell, such as cron or launchd, needs `uv` on its `PATH`.

### Without uv

Install the dependencies into a Python of your choice and pass the script to that interpreter:

```bash
pip install -r requirements.txt
python3 slack-status --help
```

Run this way, the script works only where that same `python3` is the active one.

## Setup

### Getting Slack Tokens

You need a user OAuth token for each Slack workspace:

1. Go to [Slack API Apps](https://api.slack.com/apps).
2. Create a new app for each workspace.
3. Add these scopes under "User Token Scopes":
   - `users:write`: set your presence
   - `users.profile:write`: set your status
   - `dnd:write`: turn DND on and off
4. Install the app to your workspace.
5. Copy the "User OAuth Token" (it starts with `xoxp-`).

### Token Configuration

Tokens can come from an environment variable, a config file, or both. When both are present the tool combines them and drops duplicates.

#### Option 1: Environment Variable

```bash
export SLACK_TOKENS="xoxp-token1,xoxp-token2,xoxp-token3"
```

#### Option 2: Configuration File

Create a JSON or YAML file with a `tokens` list. `config.example.json` is a starting point.

**config.json:**
```json
{
  "tokens": [
    "xoxp-your-personal-workspace-token",
    "xoxp-your-work-workspace-token"
  ]
}
```

**config.yaml:**
```yaml
tokens:
  - xoxp-your-personal-workspace-token
  - xoxp-your-work-workspace-token
```

Pass the file with `--config PATH`. Without `--config`, the tool looks in the directory that holds the `slack-status` script for `config.json`, then `config.yml`, then `config.yaml`, and uses the first one that contains tokens. `config.json` is gitignored, so tokens kept there stay out of the repository.

Every run targets all configured tokens. There is no option to pick a subset of workspaces.

## Usage

### Basic Examples

```bash
# Deep Work for 3 hours: status, emoji, and DND for 180 minutes
./slack-status --status-text "Deep Work" --status-emoji ":brain:" --dnd-on 180

# Deep Work until 5pm: status reads "Deep Work until 5pm", and both the status and DND end at 5pm
./slack-status --status-text "Deep Work" --status-emoji ":brain:" --until 5pm

# Back to normal: presence auto, status cleared, DND off
./slack-status --dnd-off

# Set status text and emoji, leaving DND as it is
./slack-status --status-text "In a meeting" --status-emoji ":calendar:"

# Go away and enable DND for 1 hour (also clears the status, since none is given)
./slack-status --presence away --dnd-on 60

# Use a specific config file
./slack-status --config config.json --status-text "Working from home"

# Preview a command without contacting Slack
./slack-status --dry-run --status-text "Testing" --verbose
```

### Command Line Options

```
--status-text TEXT           Status message text (Slack allows up to 100 characters)
--status-emoji EMOJI         Status emoji (e.g., :coffee:)
--status-expiration MINUTES  Minutes from now until Slack clears the status (0 = never, default: 0)
--presence {auto,away}       Set presence (default: auto)
--dnd-on MINUTES             Enable DND for the given number of minutes
--dnd-off                    Disable DND
--until TIME                 Clock time such as 5pm, 5:30pm or 17:00. Enables DND until then,
                             expires the status then, and appends "until TIME" to the status text
--config PATH                Path to config file (JSON or YAML)
--dry-run                    Log the intended calls without contacting Slack
--verbose                    Enable debug logging
--help                       Show help message
```

`--dnd-on` and `--dnd-off` cannot be combined. `--until` cannot be combined with `--dnd-on` or `--status-expiration`.

### Until a Clock Time

`--until` takes a time of day in your computer's local timezone and does three things: turns DND on until that time, sets the status to expire at that time, and appends "until TIME" to `--status-text`.

- Accepted formats: `5pm`, `5:30pm`, `530pm`, `5p`, `17:00`, `1730`.
- A time with no am/pm, such as `5` or `5:30`, means whichever of the morning and evening readings comes next. A leading zero (`09:00`) or an hour above 12 is read as 24-hour time.
- A time that has already passed today means tomorrow, so `--until 9am` in the evening runs overnight. The first line of output shows the resolved day and time.
- Add `--dnd-off` to set the expiring status without DND.
- The "until 5pm" text is written in your local time. Teammates in other timezones read the same text, while the expiry Slack shows next to the status is converted to their timezone.

### Advanced Examples

```bash
# Status that Slack clears after 8 hours (480 minutes)
./slack-status --status-text "Working from home" --status-emoji ":house:" --status-expiration 480

# Go away with DND for the next 8 hours
./slack-status --presence away --dnd-on 480

# Use a YAML config with debug output
./slack-status --config ~/.slack-status.yaml --status-text "Deep work" --verbose

# Check that tokens load and see the planned calls, without contacting Slack
./slack-status --config config.json --dry-run --verbose
```

### Shell Shortcuts

Shell functions turn common modes into one word. This zsh example gives each mode a default duration and accepts an optional end time, so `slack_deep` runs for 180 minutes and `slack_deep 5pm` runs until 5pm. Replace the path with the location of your clone.

```zsh
_slack_mode() {  # text, emoji, default minutes, optional end time
  local cmd=/path/to/slack-status-cli/slack-status
  if [[ -n "$4" ]]; then
    "$cmd" --status-text "$1" --status-emoji "$2" --until "$4"
  else
    "$cmd" --status-text "$1" --status-emoji "$2" --dnd-on "$3"
  fi
}
slack_deep()    { _slack_mode "Deep Work" ":brain:" 180 "$1" }
slack_lunch()   { _slack_mode "Lunch Break" ":sandwich:" 45 "$1" }
slack_meeting() { _slack_mode "Meeting" ":calendar:" 60 "$1" }

alias slack_start="/path/to/slack-status-cli/slack-status --dnd-off"
alias slack_end="/path/to/slack-status-cli/slack-status --presence away --dnd-off"
```

## Default Behavior

Every run sets presence and status in each workspace, including when those options are left out:

- **Presence**: set to `auto` (active) unless `--presence away` is given.
- **Status**: cleared when neither `--status-text` nor `--status-emoji` is given.
- **Status expiry**: never, unless `--status-expiration` or `--until` is given.
- **DND**: left unchanged unless `--dnd-on`, `--dnd-off`, or `--until` is given.

## Error Handling

- A failed call is logged with Slack's error code, and the tool continues with the remaining calls and workspaces.
- The exit code is 1 if any workspace had a failure or no tokens were found, and 0 otherwise.

## Troubleshooting

### Common Issues

1. **"env: uv: No such file or directory"**
   - Install uv, or run the script as `python3 slack-status` after `pip install -r requirements.txt`.

2. **"ModuleNotFoundError: No module named 'slack_sdk'"**
   - This happens when the script is run as `python3 slack-status` with an interpreter that lacks the dependencies. Run `./slack-status` so uv supplies them, or install them into that interpreter.

3. **"No Slack tokens found"**
   - Set the `SLACK_TOKENS` environment variable, pass a config file with `--config`, or put a `config.json` beside the script.
   - Check that the config file has a `tokens` list.

4. **"missing_scope" errors**
   - Your Slack app needs the scopes listed in Setup.
   - Reinstall the app to the workspace after adding scopes.

5. **"invalid_auth" errors**
   - Check that your tokens are valid and have not been revoked.
   - Tokens must be user tokens, which start with `xoxp-`. Bot tokens do not work.

6. **"too_long" errors**
   - Slack limits status text to 100 characters, including the "until TIME" suffix that `--until` adds.

### Debug Mode

`--verbose` turns on debug logging, including the Slack SDK's request and response logs. Combine it with `--dry-run` to check token loading and the planned calls without changing anything. A dry run does not contact Slack, so it cannot tell you whether a token is valid.

```bash
./slack-status --config config.json --status-text "Test" --verbose --dry-run
```

## Development

The tests import the script with your development interpreter, so that interpreter needs the runtime dependencies too. Install the development tools, which also installs them:

```bash
pip install -r requirements-dev.txt
```

Run the tests and the linter:

```bash
python3 -m pytest tests
python3 -m ruff check slack-status tests
```

The linter needs `slack-status` named explicitly, because the script has no `.py` extension. The whole tool lives in that one script, and `docs/prd.md` holds the requirements.

Runtime dependencies are listed in two places: the `# /// script` block at the top of `slack-status`, which uv reads, and `requirements.txt`, which pip reads. A test checks that they match. After changing them, refresh the lock file:

```bash
uv lock --script slack-status            # after editing the dependency list
uv lock --script slack-status --upgrade  # to move to newer versions
```

## License

MIT License. See the `LICENSE` file for details.
