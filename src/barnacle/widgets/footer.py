"""Custom two-row footer for Barnacle."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Horizontal
from textual.widget import Widget
from textual.widgets import Label


class FooterKey(Widget):
    """A single key hint in the footer."""

    DEFAULT_CSS = """
    FooterKey {
        width: auto;
        height: 1;
        padding: 0 1;
    }
    """

    def __init__(self, key: str, description: str, **kwargs) -> None:
        super().__init__(**kwargs)
        self._key = key
        self._description = description

    def compose(self) -> ComposeResult:
        yield Label(f" {self._key} {self._description} ", markup=False)


class BarnacleFooter(Widget):
    """Two-row footer with task actions on top and navigation on bottom."""

    DEFAULT_CSS = """
    BarnacleFooter {
        dock: bottom;
        height: 3;
        width: 100%;
    }

    .footer-row {
        height: 1;
        width: 100%;
    }

    .footer-separator {
        height: 1;
        width: 100%;
    }
    """

    def compose(self) -> ComposeResult:
        # Row 1: Task actions
        with Horizontal(id="footer-row-1", classes="footer-row"):
            yield Label(
                " [a] Add  [m] Move  [c] Complete  [t] Today  [p] Postpone ",
                id="footer-actions",
                markup=False,
            )
        # Separator
        yield Label("", id="footer-sep", classes="footer-separator")
        # Row 2: Navigation + palette
        with Horizontal(id="footer-row-2", classes="footer-row"):
            yield Label(
                " [r] Refresh  [[] Sidebar  [</>] Resize  [q] Quit",
                id="footer-nav",
                markup=False,
            )
