"""Data models for Barnacle."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import IntEnum


class Priority(IntEnum):
    """Todoist priority levels. Note: Todoist API uses inverted values
    (4 = urgent in API, but we normalize to 1 = lowest, 4 = highest)."""

    NONE = 0
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    URGENT = 4

    @classmethod
    def from_todoist(cls, value: int) -> Priority:
        """Convert Todoist API priority (1=lowest, 4=urgent) to our model."""
        return cls(value)


@dataclass
class Project:
    id: str
    name: str
    order: int = 0
    parent_id: str | None = None
    is_favorite: bool = False
    color: str = ""

    @classmethod
    def today(cls) -> Project:
        return cls(id="today", name="Today", order=-2)

    @classmethod
    def upcoming(cls) -> Project:
        return cls(id="upcoming", name="Upcoming", order=-1)


@dataclass
class Section:
    id: str
    name: str
    project_id: str
    order: int = 0


@dataclass
class TodoistLabel:
    id: str
    name: str
    order: int = 0
    is_favorite: bool = False


@dataclass
class Task:
    id: str
    content: str
    description: str = ""
    project_id: str = ""
    section_id: str | None = None
    parent_id: str | None = None
    priority: Priority = Priority.NONE
    due_date: str | None = None
    due_string: str | None = None
    is_completed: bool = False
    order: int = 0
    created_at: str = ""
    labels: list[str] = field(default_factory=list)

    # Local UI state (not persisted to API)
    pending_complete: bool = False
    pending_postpone: bool = False


@dataclass
class AppState:
    """Holds the current application state."""

    projects: list[Project] = field(default_factory=list)
    sections: list[Section] = field(default_factory=list)
    tasks: list[Task] = field(default_factory=list)
    labels: list[TodoistLabel] = field(default_factory=list)
    selected_project_id: str = "today"
    is_loading: bool = False
    last_sync: str = ""

    def get_sections_for_project(self, project_id: str) -> list[Section]:
        return sorted(
            [s for s in self.sections if s.project_id == project_id],
            key=lambda s: s.order,
        )

    def get_tasks_for_project(self, project_id: str) -> list[Task]:
        if project_id == "today":
            return self._get_today_tasks()
        if project_id == "upcoming":
            return self._get_upcoming_tasks()
        if project_id.startswith("label:"):
            return self._get_tasks_by_label(project_id[6:])
        return sorted(
            [t for t in self.tasks if t.project_id == project_id and not t.is_completed],
            key=lambda t: (-t.priority, t.section_id or "", t.order),
        )

    def _get_tasks_by_label(self, label_name: str) -> list[Task]:
        result = []
        for t in self.tasks:
            if t.is_completed:
                continue
            if label_name in t.labels:
                result.append(t)
        return sorted(result, key=lambda t: (-t.priority, t.due_date or "9999", t.order))

    def _get_today_tasks(self) -> list[Task]:
        from datetime import date

        today = date.today().isoformat()
        result = []
        for t in self.tasks:
            if t.is_completed:
                continue
            if t.due_date and t.due_date <= today:
                result.append(t)
        return sorted(result, key=lambda t: (-t.priority, t.due_date or "", t.order))

    def _get_upcoming_tasks(self) -> list[Task]:
        from datetime import date, timedelta

        today_str = date.today().isoformat()
        cutoff = (date.today() + timedelta(days=14)).isoformat()
        result = []
        for t in self.tasks:
            if t.is_completed:
                continue
            if t.due_date:
                # Normalize datetime to date for comparison
                due_day = t.due_date.split("T")[0] if "T" in t.due_date else t.due_date
                if today_str < due_day <= cutoff:
                    result.append(t)
        return sorted(result, key=lambda t: (t.due_date or "", -t.priority, t.order))

    def get_upcoming_date_groups(self) -> list[tuple[str, list[Task]]]:
        """Return upcoming tasks grouped by date for section headers."""
        from datetime import date

        tasks = self._get_upcoming_tasks()
        groups: dict[str, list[Task]] = {}
        for t in tasks:
            # Normalize datetime strings to date-only for grouping
            day = t.due_date or "No date"
            if "T" in day:
                day = day.split("T")[0]
            groups.setdefault(day, []).append(t)

        # Format date headers nicely, sort tasks within each group by priority
        result = []
        for day_str in sorted(groups.keys()):
            day_tasks = sorted(groups[day_str], key=lambda t: (-t.priority, t.order))
            try:
                d = date.fromisoformat(day_str)
                label = d.strftime("%A, %b %d")
            except ValueError:
                label = day_str
            result.append((label, day_tasks))
        return result
