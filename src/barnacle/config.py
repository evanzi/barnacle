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

# Theme: ghostty (default), nord, monokai
theme = "ghostty"

[ui]
# Default view on launch: "today", "inbox", or a project name
default_view = "today"

# Sidebar width in columns (10-60)
sidebar_width = 28

# Show sidebar on launch
show_sidebar = true

[behavior]
# Postpone default: natural language string for Todoist
# Examples: "next week", "tomorrow", "next monday", "in 3 days"
postpone_default = "next week"

# Auto-poll interval in minutes (0 = disabled, manual refresh with 'r')
auto_poll_minutes = 0
"""


@dataclass
class UIConfig:
    default_view: str = "today"
    sidebar_width: int = 28
    show_sidebar: bool = True


@dataclass
class BehaviorConfig:
    postpone_default: str = "next week"
    auto_poll_minutes: int = 0


@dataclass
class Config:
    theme: str = "ghostty"
    ui: UIConfig = field(default_factory=UIConfig)
    behavior: BehaviorConfig = field(default_factory=BehaviorConfig)

    @classmethod
    def load(cls, path: Path | None = None) -> Config:
        path = path or DEFAULT_CONFIG_FILE

        if not path.exists():
            return cls._create_default(path)

        with open(path, "rb") as f:
            data = tomllib.load(f)

        ui_data = data.get("ui", {})
        behavior_data = data.get("behavior", {})

        return cls(
            theme=data.get("theme", "ghostty"),
            ui=UIConfig(
                default_view=ui_data.get("default_view", "today"),
                sidebar_width=max(10, min(60, ui_data.get("sidebar_width", 28))),
                show_sidebar=ui_data.get("show_sidebar", True),
            ),
            behavior=BehaviorConfig(
                postpone_default=behavior_data.get("postpone_default", "next week"),
                auto_poll_minutes=max(0, behavior_data.get("auto_poll_minutes", 0)),
            ),
        )

    @classmethod
    def _create_default(cls, path: Path) -> Config:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(DEFAULT_CONFIG)
        return cls()

    @staticmethod
    def get_api_token() -> str | None:
        return os.environ.get("TODOIST_API_TOKEN")
