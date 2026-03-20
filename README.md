# Barnacle

A minimal Todoist TUI sidebar for your terminal. Designed to run in a split pane alongside your editor or CLI tools.

## Features

- Two-pane layout: collapsible project sidebar + task list
- Tasks grouped by section, one line per task
- Add, complete, and postpone tasks
- Built-in themes: Ghostty (default), Nord, Monokai
- Mouse and keyboard navigation
- Manual refresh with `r`, optional auto-polling

## Install

```bash
pipx install git+https://github.com/evanzi/barnacle.git
```

## Setup

1. Get your Todoist API token from [Todoist Integrations](https://todoist.com/prefs/integrations)
2. Export it:
   ```bash
   export TODOIST_API_TOKEN=your_token_here
   ```
3. Run:
   ```bash
   barnacle
   ```

## Keybindings

| Key | Action |
|-----|--------|
| `r` | Refresh from Todoist |
| `a` | Add new task |
| `c` | Complete selected task |
| `p` | Postpone selected task |
| `[` | Toggle sidebar |
| `q` | Quit |

## Configuration

Config file: `~/.config/barnacle/config.toml` (created on first run)

```toml
# Theme: ghostty (default), nord, monokai
theme = "ghostty"

[ui]
default_view = "today"
sidebar_width = 28
show_sidebar = true

[behavior]
postpone_default = "next week"
auto_poll_minutes = 0
```

## License

MIT
