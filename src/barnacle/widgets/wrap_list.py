"""ListView with wrap-around navigation."""

from __future__ import annotations

from textual.widgets import ListView


class WrapListView(ListView):
    """ListView that wraps around when navigating past the ends."""

    def action_cursor_down(self) -> None:
        if self.index is not None and self.index >= len(self.children) - 1:
            self.index = 0
        else:
            super().action_cursor_down()

    def action_cursor_up(self) -> None:
        if self.index is not None and self.index <= 0:
            self.index = len(self.children) - 1
        else:
            super().action_cursor_up()
