# Barnacle

A minimal Todoist TUI sidebar for your terminal, designed to run in a split pane alongside your editor, AI harness, or other CLI tools.

The Problem: For working with agents in the terminal, keeping the Todoist app running alongside is distracting and requires context switching. For tackling tasks with an agent, having the task list in terminal open and visible in-line helps to manage multiple agents or projects running concurrently. The app is not designed to allow task editing, but does allow for adding and postponing tasks. 

The Doist CLI allows querying tasks, listing them, managing them, but only through commands, rather than through a UI. Barnacle provides a minimal terminal UI for working on tasks in the terminal in a focused manner, and sits on the side of your other terminal panes allowing you to manage tasks as you work. 

Install using the instructions below, open a pane (left split is the intent), and leave it open while you work in your right pane or other splits. 

Requires your TODOIST API key, instructions can be found here: https://www.todoist.com/help/articles/find-your-api-token-Jpzx9IIlB 

Once installed, export your API key to your shell where it can be accessed by the app. 

## Features

- **Two-pane layout** with collapsible, resizable project sidebar
- **Smart views**: Today (with overdue), Upcoming (next 14 days grouped by date), per-project with sections, modeled on the Todoist app.
- **Favorite labels**: sidebar shows favorited Todoist labels as quick filters
- **Task actions**: add, complete, postpone, move between projects, toggle labels
- **Priority sorting**: tasks sorted by priority (p1 red on top, cascading to p4)
- **Built-in themes**: Tomorrow Night (default), Nord, Monokai, Dracula, Catppuccin Mocha, GitHub Dark, GitHub Light, Solarized Dark, Tokyo Night, Gruvbox Dark
- **Custom themes**: define your own color palette in config using the existing themes as a model to add your favorite.
- **Command palette**: switch themes at runtime via Ctrl+P, and add Labels. 
- **Mouse and keyboard navigation** with wrap-around on lists. Tasks descriptions are truncated to keep the list managable. 

## Install

### Homebrew (macOS)

```bash
brew tap evanzi/barnacle
brew install barnacle
```

### pipx (any platform)

```bash
pipx install git+https://github.com/evanzi/barnacle.git
```

### pip

```bash
pip install git+https://github.com/evanzi/barnacle.git
```

## Setup

1. Get your Todoist API token from [Todoist Integrations](https://todoist.com/prefs/integrations)
2. Add it to your shell profile (e.g. `~/.zshrc` or `~/.bashrc`):
   ```bash
   export TODOIST_API_TOKEN=your_token_here
   ```
3. Run:
   ```bash
   barnacle
   ```

The API token is read from your environment and never stored or transmitted anywhere except to the Todoist API. It is not written to the config file or any logs.

## Keybindings

### Task Actions

| Key | Action |
|-----|--------|
| `a` | Add new task (content + optional due date) |
| `m` | Move task to a different project |
| `l` | Toggle labels on a task |
| `c` | Complete selected task (strikethrough until refresh) |
| `t` | Set task due date to today |
| `p` | Postpone task (default: "next week", configurable) |

### Navigation

| Key | Action |
|-----|--------|
| `Left` / `Right` | Switch focus between sidebar and task list |
| `Up` / `Down` | Navigate items (wraps around at ends) |
| `Enter` | Select project/item |
| `r` | Refresh data from Todoist |
| `[` | Toggle sidebar visibility |
| `<` / `>` | Shrink / grow sidebar width |
| `Ctrl+P` | Open command palette (theme switching) |
| `q` | Quit |

## Configuration

Config file: `~/.config/barnacle/config.toml` (created on first run)

```toml
# Built-in themes: tomorrow-night (default), nord, monokai, dracula,
#   catppuccin-mocha, github-dark, github-light, solarized-dark,
#   tokyo-night, gruvbox-dark
# Or use a custom theme name defined below
theme = "tomorrow-night"

[ui]
# Default view on launch: "today", "inbox", or a project name
default_view = "today"

# Sidebar width in columns (10-60)
sidebar_width = 20

# Show sidebar on launch
show_sidebar = true

[behavior]
# Postpone default: natural language string for Todoist
# Examples: "next week", "tomorrow", "next monday", "in 3 days"
postpone_default = "next week"

# Auto-poll interval in minutes (0 = disabled, manual refresh with 'r')
auto_poll_minutes = 0
```

## Custom Themes

Define custom themes in your config file using `[themes.<name>]` sections. All 27 color fields are required, using hex values. Then set `theme = "<name>"` to activate.

Custom themes also appear in the command palette for runtime switching.

```toml
theme = "dracula"

[themes.dracula]
# Base
background = "#282A36"
foreground = "#F8F8F2"
dim = "#6272A4"
border = "#44475A"

# Surfaces (panels, headers, sidebar)
surface = "#2D303D"
surface_bright = "#44475A"
surface_dim = "#21222C"

# Selection and highlight
selection_bg = "#44475A"
selection_fg = "#F8F8F2"
highlight_bg = "#3D4050"
highlight_fg = "#F8F8F2"

# Accent (used for headers, active project, footer actions)
accent = "#BD93F9"
accent_dim = "#9B6FD7"

# Priority colors: p1 urgent (top) through p4 low
priority_urgent = "#FF5555"
priority_high = "#FFB86C"
priority_medium = "#F1FA8C"
priority_low = "#F8F8F2"

# Semantic
success = "#50FA7B"
warning = "#F1FA8C"
error = "#FF5555"
muted = "#6272A4"

# Task-specific
overdue = "#FF5555"
today = "#F8F8F2"
future = "#50FA7B"
completed = "#6272A4"
section_header = "#BD93F9"
```

### Color field reference

| Field | Used for |
|-------|----------|
| `background` | Main task pane background |
| `foreground` | Default text color |
| `dim` | Muted text, navigation footer |
| `border` | Pane dividers, separators |
| `surface` | Panel backgrounds (task header, footer row 2) |
| `surface_bright` | Brighter surface variant |
| `surface_dim` | Sidebar background, footer row 1 |
| `selection_bg/fg` | Highlighted task row |
| `highlight_bg/fg` | Highlighted sidebar row |
| `accent/accent_dim` | Section headers, active project, footer actions |
| `priority_urgent` | p1 tasks (red) |
| `priority_high` | p2 tasks (orange) |
| `priority_medium` | p3 tasks (yellow) |
| `priority_low` | p4/no priority tasks |
| `success/warning/error` | Notification colors |
| `muted` | Postponed tasks, dimmed text |
| `overdue` | Overdue task text |
| `today` | Today's task text |
| `future` | Future task text |
| `completed` | Completed (strikethrough) task text |
| `section_header` | Section divider text in task list |

## Sidebar Layout

```
Today
Upcoming
Inbox
Work          <- projects
Home
Projects
-----------   <- separator
@ai           <- favorite labels
@code
@1:1
```

- **Top section**: Virtual views (Today, Upcoming) followed by all Todoist projects
- **Below separator**: Favorited labels from Todoist, shown as @name

Selecting a label shows all tasks with that label across all projects, sorted by priority.

## License

MIT
