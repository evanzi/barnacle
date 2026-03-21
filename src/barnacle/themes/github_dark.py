"""GitHub Dark Default color theme.

Based on GitHub's Primer design system dark default tokens.
Sources: primer.style/primitives, github.com/primer/primitives
"""

from barnacle.themes import Theme, register_theme

theme = Theme(
    name="github-dark",

    # Base - Primer Dark Default
    background="#0d1117",
    foreground="#e6edf3",
    dim="#8b949e",
    border="#30363d",

    # Surfaces
    surface="#161b22",
    surface_bright="#21262d",
    surface_dim="#010409",

    # Selection / highlight
    selection_bg="#264f78",
    selection_fg="#e6edf3",
    highlight_bg="#1f6feb33",
    highlight_fg="#e6edf3",

    # Accent - Primer blue
    accent="#2f81f7",
    accent_dim="#1f6feb",

    # Priority: p1=red, p2=orange, p3=yellow, p4=foreground
    priority_urgent="#f85149",
    priority_high="#d29922",
    priority_medium="#e3b341",
    priority_low="#e6edf3",

    # Semantic
    success="#3fb950",
    warning="#d29922",
    error="#f85149",
    muted="#484f58",

    # Task-specific
    overdue="#f85149",
    today="#e6edf3",
    future="#3fb950",
    completed="#484f58",
    section_header="#2f81f7",
)

register_theme(theme)
