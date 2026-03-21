"""Configuration management for Barnacle."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

try:
    import tomllib
except ImportError:
    import tomli as tomllib


DEFAULT_CONFIG_DIR = Path.home() / ".config" / "barnacle"
DEFAULT_CONFIG_FILE = DEFAULT_CONFIG_DIR / "config.toml"

DEFAULT_CONFIG = """\
# Barnacle Configuration
# https://github.com/evanzi/barnacle

# Built-in themes: tomorrow-night (default), nord, monokai, dracula,
#   catppuccin-mocha, github-dark, github-light, solarized-dark,
#   tokyo-night, gruvbox-dark
# Or define a custom theme below in [themes.yourname]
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

# Custom themes: define any number of [themes.<name>] sections.
# All 27 color fields are required. Use hex colors (e.g. "#282C34").
# Then set theme = "<name>" above to activate.
#
# [themes.example]
# background = "#282C34"
# foreground = "#C5C8C6"
# dim = "#666666"
# border = "#4B5263"
# surface = "#2C313A"
# surface_bright = "#3E4452"
# surface_dim = "#21252B"
# selection_bg = "#3E4452"
# selection_fg = "#EAEAEA"
# highlight_bg = "#3D4350"
# highlight_fg = "#FFFFFF"
# accent = "#81A2BE"
# accent_dim = "#5C7A99"
# priority_urgent = "#D54E53"
# priority_high = "#D08770"
# priority_medium = "#F0C674"
# priority_low = "#C5C8C6"
# success = "#B5BD68"
# warning = "#F0C674"
# error = "#CC6666"
# muted = "#666666"
# overdue = "#D54E53"
# today = "#C5C8C6"
# future = "#B5BD68"
# completed = "#666666"
# section_header = "#81A2BE"
"""


@dataclass
class UIConfig:
    default_view: str = "today"
    sidebar_width: int = 20
    show_sidebar: bool = True


@dataclass
class BehaviorConfig:
    postpone_default: str = "next week"
    auto_poll_minutes: int = 0


THEME_FIELDS = [
    "background", "foreground", "dim", "border",
    "surface", "surface_bright", "surface_dim",
    "selection_bg", "selection_fg", "highlight_bg", "highlight_fg",
    "accent", "accent_dim",
    "priority_urgent", "priority_high", "priority_medium", "priority_low",
    "success", "warning", "error", "muted",
    "overdue", "today", "future", "completed", "section_header",
]


@dataclass
class Config:
    theme: str = "tomorrow-night"
    ui: UIConfig = field(default_factory=UIConfig)
    behavior: BehaviorConfig = field(default_factory=BehaviorConfig)
    custom_themes: dict = field(default_factory=dict)

    @classmethod
    def load(cls, path: Path | None = None) -> Config:
        path = path or DEFAULT_CONFIG_FILE

        if not path.exists():
            return cls._create_default(path)

        with open(path, "rb") as f:
            data = tomllib.load(f)

        ui_data = data.get("ui", {})
        behavior_data = data.get("behavior", {})
        themes_data = data.get("themes", {})

        config = cls(
            theme=data.get("theme", "tomorrow-night"),
            ui=UIConfig(
                default_view=ui_data.get("default_view", "today"),
                sidebar_width=max(10, min(60, ui_data.get("sidebar_width", 20))),
                show_sidebar=ui_data.get("show_sidebar", True),
            ),
            behavior=BehaviorConfig(
                postpone_default=behavior_data.get("postpone_default", "next week"),
                auto_poll_minutes=max(0, behavior_data.get("auto_poll_minutes", 0)),
            ),
            custom_themes=themes_data,
        )

        config._register_custom_themes()
        return config

    def _register_custom_themes(self) -> None:
        from barnacle.themes import Theme, register_theme

        for name, colors in self.custom_themes.items():
            missing = [f for f in THEME_FIELDS if f not in colors]
            if missing:
                continue  # Skip incomplete themes silently
            theme = Theme(name=name, **{f: colors[f] for f in THEME_FIELDS})
            register_theme(theme)

    def save_theme(self, theme_name: str, path: Path | None = None) -> None:
        """Update the theme line in the config file, preserving all other content."""
        import re

        path = path or DEFAULT_CONFIG_FILE
        if not path.exists():
            return

        content = path.read_text()
        updated = re.sub(
            r'^theme\s*=\s*"[^"]*"',
            f'theme = "{theme_name}"',
            content,
            count=1,
            flags=re.MULTILINE,
        )
        path.write_text(updated)
        self.theme = theme_name

    @classmethod
    def _create_default(cls, path: Path) -> Config:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(DEFAULT_CONFIG)
        return cls()

    @staticmethod
    def get_api_token() -> str | None:
        return os.environ.get("TODOIST_API_TOKEN")
