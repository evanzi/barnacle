"""Custom two-row footer for Barnacle."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Horizontal
from textual.widget import Widget
from textual.widgets import Label


class BarnacleFooter(Widget):
    """Two-row footer with task actions on top and navigation on bottom."""

    DEFAULT_CSS = """
    BarnacleFooter {
        dock: bottom;
        height: 2;
        width: 100%;
    }

    .footer-row {
        height: 1;
        width: 100%;
    }
    """

    def compose(self) -> ComposeResult:
        # Row 1: Task actions
        with Horizontal(id="footer-row-1", classes="footer-row"):
            yield Label(
                " [a] Add  [m] Move  [l] Label  [c] Complete  [t] Today  [p] Postpone ",
                id="footer-actions",
                markup=False,
            )
        # Row 2: Navigation (border-top provides the visual separator)
        with Horizontal(id="footer-row-2", classes="footer-row"):
            yield Label(
                " [r] Refresh  [[] Sidebar  [</>] Resize  [q] Quit",
                id="footer-nav",
                markup=False,
            )
