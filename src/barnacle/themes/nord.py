"""Nord color theme."""

from barnacle.themes import Theme, register_theme

theme = Theme(
    name="nord",

    # Base - Nord Polar Night
    background="#2E3440",
    foreground="#D8DEE9",
    dim="#4C566A",
    border="#3B4252",

    # Surfaces
    surface="#3B4252",
    surface_bright="#434C5E",
    surface_dim="#2E3440",

    # Selection / highlight
    selection_bg="#434C5E",
    selection_fg="#ECEFF4",
    highlight_bg="#4C566A",
    highlight_fg="#ECEFF4",

    # Accent - Nord Frost
    accent="#81A1C1",
    accent_dim="#5E81AC",

    # Priority: p1=red, p2=orange, p3=yellow, p4=foreground
    priority_urgent="#BF616A",
    priority_high="#D08770",
    priority_medium="#EBCB8B",
    priority_low="#D8DEE9",

    # Semantic
    success="#A3BE8C",
    warning="#EBCB8B",
    error="#BF616A",
    muted="#4C566A",

    # Task-specific
    overdue="#BF616A",
    today="#D8DEE9",
    future="#A3BE8C",
    completed="#4C566A",
    section_header="#81A1C1",
)

register_theme(theme)
