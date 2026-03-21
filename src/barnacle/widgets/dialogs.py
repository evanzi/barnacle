"""Dialog widgets for Barnacle."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Vertical
from textual.message import Message
from textual.screen import ModalScreen
from textual.widgets import Input, Label, ListView, ListItem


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


class ProjectChoice(ListItem):
    """A project option in the move dialog."""

    def __init__(self, project_id: str, project_name: str) -> None:
        super().__init__()
        self.project_id = project_id
        self.project_name = project_name

    def compose(self) -> ComposeResult:
        yield Label(f"  {self.project_name}", markup=False)


class MoveTaskDialog(ModalScreen[str | None]):
    """Dialog for moving a task to a different project."""

    BINDINGS = [
        ("escape", "cancel", "Cancel"),
    ]

    def __init__(
        self,
        task_name: str,
        projects: list[tuple[str, str]],
    ) -> None:
        super().__init__()
        self._task_name = task_name
        self._projects = projects

    def compose(self) -> ComposeResult:
        with Vertical(id="move-task-dialog"):
            truncated = self._task_name[:50] + ("..." if len(self._task_name) > 50 else "")
            yield Label(f"Move: {truncated}", id="dialog-title")
            yield Label("Select destination project:", id="dialog-hint")
            lv = ListView(id="move-project-list")
            yield lv

    def on_mount(self) -> None:
        lv = self.query_one("#move-project-list", ListView)
        for pid, pname in self._projects:
            lv.append(ProjectChoice(pid, pname))
        lv.index = 0
        lv.focus()

    def on_list_view_selected(self, event: ListView.Selected) -> None:
        if isinstance(event.item, ProjectChoice):
            self.dismiss(event.item.project_id)

    def action_cancel(self) -> None:
        self.dismiss(None)


class LabelChoice(ListItem):
    """A label option in the tag dialog."""

    def __init__(self, label_name: str, is_applied: bool = False) -> None:
        super().__init__()
        self.label_name = label_name
        self.is_applied = is_applied

    def compose(self) -> ComposeResult:
        prefix = "* " if self.is_applied else "  "
        label = Label(f"  {prefix}@{self.label_name}", markup=False)
        label.add_class("label-choice-text")
        yield label

    def toggle(self) -> None:
        self.is_applied = not self.is_applied
        prefix = "* " if self.is_applied else "  "
        text_label = self.query_one(".label-choice-text", Label)
        text_label.update(f"  {prefix}@{self.label_name}")


class TagTaskDialog(ModalScreen[list | None]):
    """Dialog for toggling labels on a task. Stay open until Escape."""

    BINDINGS = [
        ("escape", "cancel", "Cancel"),
    ]

    def __init__(
        self,
        task_name: str,
        labels: list[str],
        current_labels: list[str],
    ) -> None:
        super().__init__()
        self._task_name = task_name
        self._labels = labels
        self._original_labels = set(current_labels)
        self._changes: list[tuple[str, str]] = []  # ("add"|"remove", name)

    def compose(self) -> ComposeResult:
        with Vertical(id="move-task-dialog"):
            truncated = self._task_name[:50] + ("..." if len(self._task_name) > 50 else "")
            yield Label(f"Label: {truncated}", id="dialog-title")
            yield Label("Enter to toggle, Escape to close", id="dialog-hint")
            lv = ListView(id="move-project-list")
            yield lv

    def on_mount(self) -> None:
        lv = self.query_one("#move-project-list", ListView)
        for name in self._labels:
            already = name in self._original_labels
            lv.append(LabelChoice(name, already))
        lv.index = 0
        lv.focus()

    def on_list_view_selected(self, event: ListView.Selected) -> None:
        if isinstance(event.item, LabelChoice):
            item = event.item
            item.toggle()
            if item.is_applied:
                self._changes.append(("add", item.label_name))
            else:
                self._changes.append(("remove", item.label_name))

    def action_cancel(self) -> None:
        self.dismiss(self._changes if self._changes else None)


class CreateLabelDialog(ModalScreen[str | None]):
    """Dialog for creating a new label."""

    BINDINGS = [
        ("escape", "cancel", "Cancel"),
    ]

    def compose(self) -> ComposeResult:
        with Vertical(id="add-task-dialog"):
            yield Label("Create Label", id="dialog-title")
            yield Input(placeholder="Label name...", id="label-name-input")
            yield Label("Enter to create, Escape to cancel", id="dialog-hint")

    def on_mount(self) -> None:
        self.query_one("#label-name-input", Input).focus()

    def on_input_submitted(self, event: Input.Submitted) -> None:
        name = self.query_one("#label-name-input", Input).value.strip()
        self.dismiss(name if name else None)

    def action_cancel(self) -> None:
        self.dismiss(None)


class DeleteLabelChoice(ListItem):
    """A label option in the delete dialog."""

    def __init__(self, label_id: str, label_name: str) -> None:
        super().__init__()
        self.label_id = label_id
        self.label_name = label_name

    def compose(self) -> ComposeResult:
        yield Label(f"  @{self.label_name}", markup=False)


class DeleteLabelDialog(ModalScreen[str | None]):
    """Dialog for deleting a label."""

    BINDINGS = [
        ("escape", "cancel", "Cancel"),
    ]

    def __init__(self, labels: list[tuple[str, str]]) -> None:
        super().__init__()
        self._labels = labels  # list of (id, name)

    def compose(self) -> ComposeResult:
        with Vertical(id="move-task-dialog"):
            yield Label("Delete Label", id="dialog-title")
            yield Label("Select label to delete:", id="dialog-hint")
            lv = ListView(id="move-project-list")
            yield lv

    def on_mount(self) -> None:
        lv = self.query_one("#move-project-list", ListView)
        for lid, lname in self._labels:
            lv.append(DeleteLabelChoice(lid, lname))
        lv.index = 0
        lv.focus()

    def on_list_view_selected(self, event: ListView.Selected) -> None:
        if isinstance(event.item, DeleteLabelChoice):
            self.dismiss(event.item.label_id)

    def action_cancel(self) -> None:
        self.dismiss(None)
