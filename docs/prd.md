# Slack Status CLI: Product Requirements

## Goal

A Python script that updates Slack presence, status text and emoji, and Do Not Disturb (DND) across multiple workspaces in one command, documented in `README.md`.

## Environment and constraints

1. Use the official Slack Python SDK (`slack_sdk`), which wraps the Web API methods.
2. User OAuth tokens are never hard-coded. The script loads them from:
   - the `SLACK_TOKENS` environment variable, as a comma-separated list
   - a JSON or YAML config file of the form `{"tokens": ["xoxp-...", "xoxp-..."]}`

   When both sources are present, their tokens are combined and duplicates are dropped. Without `--config`, the script looks beside itself for `config.json`, then `config.yml`, then `config.yaml`.
3. Every run targets every configured token. Tokens carry no workspace names, and there is no option to select a subset of workspaces.
4. With no options, the script sets presence to `auto`, clears the status, and leaves DND unchanged.
5. The script must run from any working directory, whichever Python version or virtual environment is active there. It runs through uv (`#!/usr/bin/env -S uv run --script`), declares its dependencies in an inline `# /// script` block, and pins them in `slack-status.lock`. It can also be run as `python3 slack-status` with an interpreter that has `requirements.txt` installed.

## Slack API usage

- **Presence**: `users.setPresence` with `presence="auto"` for online or `presence="away"` for away.
- **DND**: `dnd.setSnooze` with `num_minutes`, counted from now, to turn DND on, and `dnd.endDnd` to turn it off.
- **Status**: `users.profile.set` with a profile payload of `status_text`, `status_emoji`, and `status_expiration`. `status_expiration` is the Unix timestamp at which Slack clears the status, and `0` means it never expires. `status_text` holds up to 100 characters. Empty strings for both text and emoji clear the status.

Each call uses a `slack_sdk.WebClient` built with that workspace's user token (`xoxp-`). The required user token scopes are `users:write`, `users.profile:write`, and `dnd:write`.

## Script behaviour

Command-line options:

- `--status-text` (string): optional status message.
- `--status-emoji` (string): optional emoji, such as `:coffee:`.
- `--status-expiration` (integer): minutes from now until the status expires. `0`, the default, means never. The script converts this to the timestamp Slack expects.
- `--presence` (`auto` or `away`): presence to set. Defaults to `auto`.
- `--dnd-on` (integer): enable DND for that many minutes.
- `--dnd-off` (flag): disable DND. Cannot be combined with `--dnd-on`.
- `--until` (clock time such as `5pm`, `5:30pm`, or `17:00`): enable DND until that time, expire the status at that time, and append "until TIME" to the status text. The time is read in the local timezone and resolves to its next occurrence, so a time already passed today means tomorrow. A time with no am/pm and an hour of 1 to 12 uses whichever of its two readings comes first. Cannot be combined with `--dnd-on` or `--status-expiration`. Combined with `--dnd-off`, it sets the expiring status and turns DND off.
- `--config` (file path): JSON or YAML config file with tokens.
- `--dry-run` (flag): log what would be done without calling the API.
- `--verbose` (flag): debug logging.

Processing:

- The script iterates through all tokens, builds a `WebClient` for each, and sets presence, then status, then DND.
- If an API call returns an error such as `missing_scope` or `invalid_auth`, the script logs it and continues with the remaining calls and workspaces. The exit code is 1 if any workspace had a failure or no tokens were found.

## Defaults

- If `--status-text` and `--status-emoji` are not provided, clear any existing status.
- If `--presence` is not provided, set presence to `auto` (active).
- If none of `--dnd-on`, `--dnd-off`, and `--until` is provided, leave DND unchanged.
- If neither `--status-expiration` nor `--until` is provided, the status never expires.

## Deliverables

- One self-contained executable file named `slack-status`, with no `.py` extension so it can be called by name. It has separate functions for each concern (`set_presence()`, `set_status()`, `set_dnd()`) and a usage message under `--help`.
- `slack-status.lock`, the uv lock file that pins the script's dependencies.
- A `README.md` covering setup and use.
- pytest tests under `tests/` for the time parsing and the script header.

## Resources

1. Slack method reference for status: https://docs.slack.dev/reference/methods/users.profile.set
2. Slack method reference for DND snooze: https://docs.slack.dev/reference/methods/dnd.setSnooze
3. Slack guide to presence and status: https://api.slack.com/apis/presence-and-status
4. Educative "Manipulate Presence" lesson, on calling `users.setPresence` with a user token: https://www.educative.io/courses/automations-with-the-slack-api-in-javascript/manipulate-presence
5. Owen Rumney's Home Assistant article, an example of `dnd.setSnooze`, `dnd.endDnd`, and `users.setPresence`: https://www.owenrumney.co.uk/home-assistant-status-setter/
6. SlackStatusChanger, an example of `users_profile_set` in the Slack SDK: https://raw.githubusercontent.com/doitintl/SlackStatusChanger/main/main.py
7. slack-status by greenstatic, a multi-workspace config pattern: https://raw.githubusercontent.com/greenstatic/slack-status/master/README.md
8. slack-status-cli by yankeexe, an alternative CLI that lists required scopes: https://raw.githubusercontent.com/yankeexe/slack-status-cli/master/README.md
