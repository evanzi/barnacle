"""Task list widget."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import VerticalScroll
from textual.message import Message
from textual.widget import Widget
from textual.widgets import Label, ListItem, ListView

from barnacle.models import Priority, Section, Task
from barnacle.widgets.wrap_list import WrapListView


class TaskItem(ListItem):
    """A single task row in the task list."""

    def __init__(self, task_data: Task) -> None:
        super().__init__()
        self.task_data = task_data

    def compose(self) -> ComposeResult:
        row = self._build_row()
        label = Label(row, markup=False)
        label.add_class("task-label")

        if self.task_data.pending_complete:
            label.add_class("task-completed")
        elif self.task_data.pending_postpone:
            label.add_class("task-postponed")

        # Priority class
        pclass = {
            Priority.URGENT: "priority-urgent",
            Priority.HIGH: "priority-high",
            Priority.MEDIUM: "priority-medium",
            Priority.LOW: "priority-low",
            Priority.NONE: "priority-low",
        }.get(self.task_data.priority)
        if pclass:
            label.add_class(pclass)

        # Due date classes
        if not self.task_data.pending_complete and not self.task_data.pending_postpone:
            if self.task_data.due_date:
                from datetime import date

                try:
                    due = date.fromisoformat(self.task_data.due_date)
                    today = date.today()
                    if due < today:
                        label.add_class("task-overdue")
                    elif due == today:
                        label.add_class("task-today")
                    else:
                        label.add_class("task-future")
                except ValueError:
                    pass

        yield label

    def _build_row(self) -> str:
        parts = []

        # Priority indicator
        indicator = {
            Priority.URGENT: "!!!",
            Priority.HIGH: "!! ",
            Priority.MEDIUM: "!  ",
            Priority.LOW: "   ",
            Priority.NONE: "   ",
        }.get(self.task_data.priority, "   ")
        parts.append(indicator)

        # Checkbox
        if self.task_data.pending_complete:
            parts.append("[x] ")
        else:
            parts.append("[ ] ")

        # Content
        parts.append(self.task_data.content)

        # Due date (right-aligned later via CSS, appended here)
        if self.task_data.due_date and not self.task_data.pending_complete:
            parts.append(f"  ({self.task_data.due_date})")

        return "".join(parts)


class SectionHeader(ListItem):
    """A section header in the task list."""

    def __init__(self, section_name: str) -> None:
        super().__init__()
        self.section_name = section_name
        self.disabled = True

    def compose(self) -> ComposeResult:
        label = Label(f"  {self.section_name}", markup=False)
        label.add_class("section-header")
        yield label


class TaskCompleted(Message):
    """Emitted when a task is completed."""

    def __init__(self, task_id: str) -> None:
        super().__init__()
        self.task_data_id = task_id


class TaskPostponed(Message):
    """Emitted when a task is postponed."""

    def __init__(self, task_id: str) -> None:
        super().__init__()
        self.task_data_id = task_id


class TaskList(Widget):
    """Displays tasks for the selected project, grouped by section."""

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self._tasks: list[Task] = []
        self._sections: list[Section] = []
        self._header: str = "Today"

    def compose(self) -> ComposeResult:
        yield Label(self._header, id="task-header")
        yield WrapListView(id="task-list-view")

    def update_tasks(
        self,
        tasks: list[Task],
        sections: list[Section] | None = None,
        header: str = "Today",
    ) -> None:
        self._tasks = tasks
        self._sections = sections or []
        self._header = header

        header_label = self.query_one("#task-header", Label)
        header_label.update(f" {header}")

        list_view = self.query_one("#task-list-view", ListView)
        list_view.clear()

        # Sort: pending_postpone items go to bottom, then by section, then order
        active_tasks = []
        postponed_tasks = []
        for t in tasks:
            if t.pending_postpone:
                postponed_tasks.append(t)
            else:
                active_tasks.append(t)

        if self._sections:
            self._render_with_sections(list_view, active_tasks)
        else:
            for task in active_tasks:
                list_view.append(TaskItem(task))

        for task in postponed_tasks:
            list_view.append(TaskItem(task))

    def update_tasks_grouped(
        self,
        groups: list[tuple[str, list[Task]]],
        header: str = "Upcoming",
    ) -> None:
        """Update with tasks grouped by date (for Upcoming view)."""
        self._header = header
        # Flatten for get_selected_task
        self._tasks = []
        for _, tasks in groups:
            self._tasks.extend(tasks)
        self._sections = []

        header_label = self.query_one("#task-header", Label)
        header_label.update(f" {header}")

        list_view = self.query_one("#task-list-view", WrapListView)
        list_view.clear()

        for group_label, tasks in groups:
            list_view.append(SectionHeader(group_label))
            for task in tasks:
                list_view.append(TaskItem(task))

    def _render_with_sections(
        self, list_view: ListView, tasks: list[Task]
    ) -> None:
        no_section = [t for t in tasks if not t.section_id]
        by_section: dict[str, list[Task]] = {}
        for t in tasks:
            if t.section_id:
                by_section.setdefault(t.section_id, []).append(t)

        # Tasks without a section first
        for task in no_section:
            list_view.append(TaskItem(task))

        # Then each section
        for section in self._sections:
            section_tasks = by_section.get(section.id, [])
            if section_tasks:
                header = SectionHeader(section.name)
                list_view.append(header)
                for task in section_tasks:
                    list_view.append(TaskItem(task))

    def get_selected_task(self) -> Task | None:
        list_view = self.query_one("#task-list-view", ListView)
        if list_view.highlighted_child and isinstance(
            list_view.highlighted_child, TaskItem
        ):
            return list_view.highlighted_child.task_data
        return None
