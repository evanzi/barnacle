"""Solarized Dark color theme.

Based on the official Solarized color scheme by Ethan Schoonover.
Source: ethanschoonover.com/solarized
"""

from barnacle.themes import Theme, register_theme

theme = Theme(
    name="solarized-dark",

    # Base - Solarized Dark
    background="#002b36",      # base03
    foreground="#839496",      # base0
    dim="#586e75",             # base01
    border="#073642",          # base02

    # Surfaces
    surface="#073642",         # base02
    surface_bright="#073642",  # base02
    surface_dim="#002b36",     # base03

    # Selection / highlight
    selection_bg="#073642",    # base02
    selection_fg="#93a1a1",    # base1
    highlight_bg="#073642",    # base02
    highlight_fg="#eee8d5",    # base2

    # Accent - Solarized Blue
    accent="#268bd2",          # blue
    accent_dim="#2aa198",      # cyan

    # Priority: p1=red, p2=orange, p3=yellow, p4=foreground
    priority_urgent="#dc322f", # red
    priority_high="#cb4b16",   # orange
    priority_medium="#b58900", # yellow
    priority_low="#839496",    # base0

    # Semantic
    success="#859900",         # green
    warning="#b58900",         # yellow
    error="#dc322f",           # red
    muted="#586e75",           # base01

    # Task-specific
    overdue="#dc322f",         # red
    today="#839496",           # base0
    future="#859900",          # green
    completed="#586e75",       # base01
    section_header="#268bd2",  # blue
)

register_theme(theme)
