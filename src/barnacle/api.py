"""Todoist API client wrapper for Barnacle."""

from __future__ import annotations

from todoist_api_python.api import TodoistAPI

from barnacle.models import Priority, Project, Section, Task, TodoistLabel


class TodoistClient:
    """Wraps the Todoist API with Barnacle's data models."""

    def __init__(self, api_token: str) -> None:
        self._api = TodoistAPI(api_token)

    @staticmethod
    def _collect_pages(paginator) -> list:
        """Collect all results from a paginator."""
        items = []
        for page in paginator:
            items.extend(page)
        return items

    def fetch_projects(self) -> list[Project]:
        raw = self._collect_pages(self._api.get_projects())
        projects = [Project.today(), Project.upcoming()]

        # Find the real inbox and use its actual ID
        inbox_id = None
        other_projects = []
        for p in raw:
            proj = Project(
                id=p.id,
                name=p.name,
                order=p.order,
                parent_id=p.parent_id,
                is_favorite=p.is_favorite,
                color=p.color,
            )
            if p.name == "Inbox":
                inbox_id = p.id
                proj.order = -1  # Keep Inbox near the top
                projects.append(proj)
            else:
                other_projects.append(proj)

        projects.extend(sorted(other_projects, key=lambda p: p.order))
        return projects

    def fetch_sections(self) -> list[Section]:
        raw = self._collect_pages(self._api.get_sections())
        return [
            Section(
                id=s.id,
                name=s.name,
                project_id=s.project_id,
                order=s.order,
            )
            for s in raw
        ]

    def fetch_labels(self) -> list[TodoistLabel]:
        raw = self._collect_pages(self._api.get_labels())
        return [
            TodoistLabel(
                id=l.id,
                name=l.name,
                order=l.order,
                is_favorite=l.is_favorite,
            )
            for l in raw
        ]

    def fetch_tasks(self) -> list[Task]:
        raw = self._collect_pages(self._api.get_tasks())
        return [self._convert_task(t) for t in raw]

    def complete_task(self, task_id: str) -> bool:
        try:
            self._api.complete_task(task_id)
            return True
        except Exception:
            return False

    def add_task(
        self,
        content: str,
        project_id: str | None = None,
        due_string: str | None = None,
        priority: int = 1,
    ) -> Task | None:
        kwargs: dict = {"content": content, "priority": priority}
        if project_id and project_id not in ("today", "inbox"):
            kwargs["project_id"] = project_id
        if due_string:
            kwargs["due_string"] = due_string
        try:
            t = self._api.add_task(**kwargs)
            return self._convert_task(t)
        except Exception:
            return None

    def set_task_labels(self, task_id: str, labels: list[str]) -> bool:
        try:
            self._api.update_task(task_id, labels=labels)
            return True
        except Exception:
            return False

    def move_task(self, task_id: str, project_id: str) -> bool:
        try:
            self._api.move_task(task_id, project_id=project_id)
            return True
        except Exception:
            return False

    def create_label(self, name: str) -> TodoistLabel | None:
        try:
            l = self._api.add_label(name=name)
            return TodoistLabel(id=l.id, name=l.name, order=l.order, is_favorite=l.is_favorite)
        except Exception:
            return None

    def delete_label(self, label_id: str) -> bool:
        try:
            self._api.delete_label(label_id)
            return True
        except Exception:
            return False

    def set_due_today(self, task_id: str) -> bool:
        try:
            self._api.update_task(task_id, due_string="today")
            return True
        except Exception:
            return False

    def postpone_task(self, task_id: str, due_string: str = "next week") -> bool:
        try:
            self._api.update_task(task_id, due_string=due_string)
            return True
        except Exception:
            return False

    @staticmethod
    def _convert_task(t) -> Task:
        due_date = None
        due_string = None
        if t.due:
            # due.date can be a datetime.date object or a string
            d = t.due.date
            due_date = d.isoformat() if hasattr(d, "isoformat") else str(d)
            due_string = t.due.string
        return Task(
            id=t.id,
            content=t.content,
            description=t.description or "",
            project_id=t.project_id,
            section_id=t.section_id if t.section_id else None,
            parent_id=t.parent_id if t.parent_id else None,
            priority=Priority.from_todoist(t.priority),
            due_date=due_date,
            due_string=due_string,
            order=t.order,
            created_at=str(t.created_at) if t.created_at else "",
            labels=list(t.labels) if t.labels else [],
        )
