"""Theme system for Barnacle.

Each theme defines a consistent color palette used across the UI.
Themes are registered by name and selected via config.toml.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Theme:
    """Complete color palette for the application."""

    name: str

    # Base colors
    background: str
    foreground: str
    dim: str
    border: str

    # Surface colors (panels, headers)
    surface: str
    surface_bright: str
    surface_dim: str

    # Selection / highlight
    selection_bg: str
    selection_fg: str
    highlight_bg: str
    highlight_fg: str

    # Accent colors
    accent: str
    accent_dim: str

    # Priority colors
    priority_urgent: str
    priority_high: str
    priority_medium: str
    priority_low: str

    # Semantic colors
    success: str
    warning: str
    error: str
    muted: str

    # Task-specific
    overdue: str
    today: str
    future: str
    completed: str
    section_header: str


# Theme registry
_THEMES: dict[str, Theme] = {}


def register_theme(theme: Theme) -> None:
    _THEMES[theme.name] = theme


def get_theme(name: str) -> Theme:
    if name not in _THEMES:
        raise ValueError(
            f"Unknown theme '{name}'. Available: {', '.join(_THEMES.keys())}"
        )
    return _THEMES[name]


def available_themes() -> list[str]:
    return list(_THEMES.keys())


# Import themes to trigger registration
from barnacle.themes import tomorrow_night, nord, monokai  # noqa: E402, F401
from barnacle.themes import github_dark, github_light  # noqa: E402, F401
from barnacle.themes import catppuccin_mocha, dracula  # noqa: E402, F401
from barnacle.themes import solarized_dark, tokyo_night, gruvbox_dark  # noqa: E402, F401
