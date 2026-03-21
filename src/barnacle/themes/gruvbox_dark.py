"""Gruvbox Dark color theme.

Based on the official Gruvbox color scheme (medium contrast).
Source: github.com/morhetz/gruvbox
"""

from barnacle.themes import Theme, register_theme

theme = Theme(
    name="gruvbox-dark",

    # Base - Gruvbox Dark (medium)
    background="#282828",      # dark0
    foreground="#ebdbb2",      # light1
    dim="#928374",             # gray
    border="#3c3836",          # dark1

    # Surfaces
    surface="#3c3836",         # dark1
    surface_bright="#504945",  # dark2
    surface_dim="#1d2021",     # dark0_hard

    # Selection / highlight
    selection_bg="#504945",    # dark2
    selection_fg="#fbf1c7",    # light0
    highlight_bg="#665c54",    # dark3
    highlight_fg="#fbf1c7",    # light0

    # Accent - Gruvbox bright blue
    accent="#83a598",          # bright_blue
    accent_dim="#458588",      # neutral_blue

    # Priority: p1=red, p2=orange, p3=yellow, p4=foreground
    priority_urgent="#fb4934", # bright_red
    priority_high="#fe8019",   # bright_orange
    priority_medium="#fabd2f", # bright_yellow
    priority_low="#ebdbb2",    # light1

    # Semantic
    success="#b8bb26",         # bright_green
    warning="#fabd2f",         # bright_yellow
    error="#fb4934",           # bright_red
    muted="#665c54",           # dark3

    # Task-specific
    overdue="#fb4934",         # bright_red
    today="#ebdbb2",           # light1
    future="#b8bb26",          # bright_green
    completed="#665c54",       # dark3
    section_header="#83a598",  # bright_blue
)

register_theme(theme)
