"""Ghostty default theme (Tomorrow Night palette)."""

from barnacle.themes import Theme, register_theme

theme = Theme(
    name="ghostty",

    # Base - Tomorrow Night
    background="#282C34",
    foreground="#C5C8C6",
    dim="#666666",
    border="#4B5263",

    # Surfaces
    surface="#2C313A",
    surface_bright="#3E4452",
    surface_dim="#21252B",

    # Selection / highlight
    selection_bg="#3E4452",
    selection_fg="#EAEAEA",
    highlight_bg="#3D4350",
    highlight_fg="#FFFFFF",

    # Accent
    accent="#81A2BE",
    accent_dim="#5C7A99",

    # Priority: p1=red, p2=orange, p3=yellow, p4=foreground
    priority_urgent="#D54E53",
    priority_high="#D08770",
    priority_medium="#F0C674",
    priority_low="#C5C8C6",

    # Semantic
    success="#B5BD68",
    warning="#F0C674",
    error="#CC6666",
    muted="#666666",

    # Task-specific
    overdue="#D54E53",
    today="#C5C8C6",
    future="#B5BD68",
    completed="#666666",
    section_header="#81A2BE",
)

register_theme(theme)

# Register alias so users can find it by either name
from dataclasses import replace
tomorrow_night = replace(theme, name="tomorrow-night")
register_theme(tomorrow_night)
