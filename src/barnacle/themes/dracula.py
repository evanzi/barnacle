"""Dracula color theme.

Based on the official Dracula theme specification.
Source: draculatheme.com/spec, spec.draculatheme.com
"""

from barnacle.themes import Theme, register_theme

theme = Theme(
    name="dracula",

    # Base - Dracula
    background="#282a36",
    foreground="#f8f8f2",
    dim="#6272a4",             # Comment
    border="#44475a",          # Selection

    # Surfaces
    surface="#343746",
    surface_bright="#44475a",  # Selection
    surface_dim="#21222c",

    # Selection / highlight
    selection_bg="#44475a",    # Selection
    selection_fg="#f8f8f2",
    highlight_bg="#424450",
    highlight_fg="#f8f8f2",

    # Accent - Dracula Purple
    accent="#bd93f9",          # Purple
    accent_dim="#6272a4",      # Comment

    # Priority: p1=red, p2=orange, p3=yellow, p4=foreground
    priority_urgent="#ff5555", # Red
    priority_high="#ffb86c",   # Orange
    priority_medium="#f1fa8c", # Yellow
    priority_low="#f8f8f2",

    # Semantic
    success="#50fa7b",         # Green
    warning="#f1fa8c",         # Yellow
    error="#ff5555",           # Red
    muted="#6272a4",           # Comment

    # Task-specific
    overdue="#ff5555",         # Red
    today="#f8f8f2",
    future="#50fa7b",          # Green
    completed="#6272a4",       # Comment
    section_header="#bd93f9",  # Purple
)

register_theme(theme)
