"""Catppuccin Mocha color theme.

Based on the official Catppuccin Mocha palette.
Source: catppuccin.com/palette, github.com/catppuccin/catppuccin
"""

from barnacle.themes import Theme, register_theme

theme = Theme(
    name="catppuccin-mocha",

    # Base - Catppuccin Mocha
    background="#1e1e2e",      # Base
    foreground="#cdd6f4",      # Text
    dim="#6c7086",             # Overlay 0
    border="#313244",          # Surface 0

    # Surfaces
    surface="#313244",         # Surface 0
    surface_bright="#45475a",  # Surface 1
    surface_dim="#181825",     # Mantle

    # Selection / highlight
    selection_bg="#45475a",    # Surface 1
    selection_fg="#cdd6f4",    # Text
    highlight_bg="#585b70",    # Surface 2
    highlight_fg="#cdd6f4",    # Text

    # Accent - Catppuccin Blue
    accent="#89b4fa",          # Blue
    accent_dim="#74c7ec",      # Sapphire

    # Priority: p1=red, p2=peach, p3=yellow, p4=foreground
    priority_urgent="#f38ba8", # Red
    priority_high="#fab387",   # Peach (orange)
    priority_medium="#f9e2af", # Yellow
    priority_low="#cdd6f4",    # Text

    # Semantic
    success="#a6e3a1",         # Green
    warning="#f9e2af",         # Yellow
    error="#f38ba8",           # Red
    muted="#6c7086",           # Overlay 0

    # Task-specific
    overdue="#f38ba8",         # Red
    today="#cdd6f4",           # Text
    future="#a6e3a1",          # Green
    completed="#6c7086",       # Overlay 0
    section_header="#89b4fa",  # Blue
)

register_theme(theme)
