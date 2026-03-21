"""Tokyo Night color theme.

Based on the official Tokyo Night theme for VS Code / Neovim.
Sources: github.com/tokyo-night/tokyo-night-vscode-theme,
         github.com/folke/tokyonight.nvim
"""

from barnacle.themes import Theme, register_theme

theme = Theme(
    name="tokyo-night",

    # Base - Tokyo Night
    background="#1a1b26",
    foreground="#a9b1d6",
    dim="#565f89",             # Comments
    border="#1e202e",

    # Surfaces
    surface="#16161e",         # Sidebar bg
    surface_bright="#24283b",  # Storm variant / elevated
    surface_dim="#16161e",

    # Selection / highlight
    selection_bg="#515c7e",
    selection_fg="#c0caf5",    # Variables
    highlight_bg="#3d59a1",
    highlight_fg="#c0caf5",

    # Accent - Tokyo Night Blue
    accent="#7aa2f7",          # Blue / functions
    accent_dim="#3d59a1",

    # Priority: p1=red, p2=orange, p3=yellow, p4=foreground
    priority_urgent="#f7768e", # Red
    priority_high="#ff9e64",   # Orange (numbers/constants)
    priority_medium="#e0af68", # Yellow
    priority_low="#a9b1d6",

    # Semantic
    success="#9ece6a",         # Green
    warning="#e0af68",         # Yellow
    error="#f7768e",           # Red
    muted="#414868",           # Disabled text

    # Task-specific
    overdue="#f7768e",         # Red
    today="#a9b1d6",
    future="#9ece6a",          # Green
    completed="#414868",       # Disabled text
    section_header="#7aa2f7",  # Blue
)

register_theme(theme)
