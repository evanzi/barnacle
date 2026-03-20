"""Dialog widgets for Barnacle."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Vertical
from textual.message import Message
from textual.screen import ModalScreen
from textual.widgets import Input, Label


class AddTaskDialog(ModalScreen[str | None]):
    """Simple dialog for adding a new task."""

    BINDINGS = [
        ("escape", "cancel", "Cancel"),
    ]

    def __init__(self, project_name: str = "") -> None:
        super().__init__()
        self._project_name = project_name

    def compose(self) -> ComposeResult:
        with Vertical(id="add-task-dialog"):
            yield Label(f"Add task to {self._project_name}", id="dialog-title")
            yield Input(placeholder="Task content...", id="task-content-input")
            yield Input(placeholder="Due date (e.g. tomorrow, friday)...", id="task-due-input")
            yield Label("Enter to add, Escape to cancel", id="dialog-hint")

    def on_mount(self) -> None:
        self.query_one("#task-content-input", Input).focus()

    def on_input_submitted(self, event: Input.Submitted) -> None:
        if event.input.id == "task-content-input":
            # Move focus to due date input
            self.query_one("#task-due-input", Input).focus()
        elif event.input.id == "task-due-input":
            content = self.query_one("#task-content-input", Input).value.strip()
            if content:
                due = self.query_one("#task-due-input", Input).value.strip()
                self.dismiss(f"{content}|||{due}" if due else content)
            else:
                self.dismiss(None)

    def action_cancel(self) -> None:
        self.dismiss(None)
