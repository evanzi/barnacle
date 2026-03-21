"""GitHub Light Default color theme.

Based on GitHub's Primer design system light default tokens.
Sources: primer.style/primitives, github.com/primer/primitives
"""

from barnacle.themes import Theme, register_theme

theme = Theme(
    name="github-light",

    # Base - Primer Light Default
    background="#ffffff",
    foreground="#1f2328",
    dim="#59636e",
    border="#d0d7de",

    # Surfaces
    surface="#f6f8fa",
    surface_bright="#ffffff",
    surface_dim="#eaeef2",

    # Selection / highlight
    selection_bg="#0969da33",
    selection_fg="#1f2328",
    highlight_bg="#ddf4ff",
    highlight_fg="#1f2328",

    # Accent - Primer blue
    accent="#0969da",
    accent_dim="#0550ae",

    # Priority: p1=red, p2=orange, p3=yellow, p4=foreground
    priority_urgent="#cf222e",
    priority_high="#9a6700",
    priority_medium="#bf8700",
    priority_low="#1f2328",

    # Semantic
    success="#1a7f37",
    warning="#9a6700",
    error="#cf222e",
    muted="#8c959f",

    # Task-specific
    overdue="#cf222e",
    today="#1f2328",
    future="#1a7f37",
    completed="#8c959f",
    section_header="#0969da",
)

register_theme(theme)
