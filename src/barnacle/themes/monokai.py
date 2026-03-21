"""Monokai color theme."""

from barnacle.themes import Theme, register_theme

theme = Theme(
    name="monokai",

    # Base - Monokai
    background="#272822",
    foreground="#F8F8F2",
    dim="#75715E",
    border="#3E3D32",

    # Surfaces
    surface="#2D2E27",
    surface_bright="#3E3D32",
    surface_dim="#1E1F1C",

    # Selection / highlight
    selection_bg="#49483E",
    selection_fg="#F8F8F2",
    highlight_bg="#3E3D32",
    highlight_fg="#F8F8F2",

    # Accent
    accent="#66D9EF",
    accent_dim="#4EADC5",

    # Priority: p1=red, p2=orange, p3=yellow, p4=foreground
    priority_urgent="#F92672",
    priority_high="#FD971F",
    priority_medium="#E6DB74",
    priority_low="#F8F8F2",

    # Semantic
    success="#A6E22E",
    warning="#E6DB74",
    error="#F92672",
    muted="#75715E",

    # Task-specific
    overdue="#F92672",
    today="#F8F8F2",
    future="#A6E22E",
    completed="#75715E",
    section_header="#66D9EF",
)

register_theme(theme)
