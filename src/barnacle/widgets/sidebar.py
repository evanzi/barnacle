"""Project sidebar widget."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import VerticalScroll
from textual.message import Message
from textual.reactive import reactive
from textual.widget import Widget
from textual.widgets import Label, ListItem, ListView

from barnacle.models import Project, TodoistLabel
from barnacle.widgets.wrap_list import WrapListView

VIRTUAL_IDS = {"today", "upcoming"}


class ProjectItem(ListItem):
    """A single project entry in the sidebar."""

    def __init__(self, project: Project) -> None:
        super().__init__()
        self.project = project
        self._project_id = project.id
        self._display_name = project.name

    def compose(self) -> ComposeResult:
        label = Label(self._display_name)
        label.add_class("project-label")
        yield label


class SidebarSeparator(ListItem):
    """A thin visual separator line in the sidebar."""

    DEFAULT_CSS = """
    SidebarSeparator {
        height: 1;
        padding: 0;
    }
    """

    def __init__(self) -> None:
        super().__init__()
        self.disabled = True

    def compose(self) -> ComposeResult:
        yield Label("", classes="sidebar-sep-line")


class SidebarSectionLabel(ListItem):
    """A section header label (e.g. 'Favorites') in the sidebar."""

    DEFAULT_CSS = """
    SidebarSectionLabel {
        height: 1;
        padding: 0 1;
    }
    """

    def __init__(self, text: str) -> None:
        super().__init__()
        self.disabled = True

    def compose(self) -> ComposeResult:
        yield Label("")


class ProjectSelected(Message):
    """Emitted when a project is selected."""

    def __init__(self, project_id: str, project_name: str) -> None:
        super().__init__()
        self.project_id = project_id
        self.project_name = project_name


class Sidebar(Widget):
    """Project list sidebar."""

    selected_id: reactive[str] = reactive("today")

    def __init__(self, projects: list[Project] | None = None, **kwargs) -> None:
        super().__init__(**kwargs)
        self._projects = projects or []

    def compose(self) -> ComposeResult:
        with VerticalScroll(id="sidebar-scroll"):
            lv = WrapListView(id="project-list")
            yield lv

    def on_mount(self) -> None:
        self.update_projects(self._projects)

    def update_projects(
        self,
        projects: list[Project],
        favorite_labels: list[TodoistLabel] | None = None,
    ) -> None:
        self._projects = projects
        list_view = self.query_one("#project-list", ListView)
        list_view.clear()

        fav_labels = favorite_labels or []

        # Split into groups
        virtual = []
        fav_projects = []
        regular = []

        for p in projects:
            if p.id in VIRTUAL_IDS:
                virtual.append(p)
            elif p.is_favorite:
                fav_projects.append(p)
            else:
                regular.append(p)

        # Virtual views (Today, Upcoming)
        for p in virtual:
            item = ProjectItem(p)
            if p.id == self.selected_id:
                item.add_class("selected-project")
            list_view.append(item)

        # Separator + Favorites (projects then labels)
        if fav_projects or fav_labels:
            list_view.append(SidebarSeparator())
            for p in fav_projects:
                item = ProjectItem(p)
                if p.id == self.selected_id:
                    item.add_class("selected-project")
                list_view.append(item)
            for label in sorted(fav_labels, key=lambda l: l.order):
                label_project = Project(
                    id=f"label:{label.name}",
                    name=f"@{label.name}",
                    is_favorite=True,
                )
                item = ProjectItem(label_project)
                if label_project.id == self.selected_id:
                    item.add_class("selected-project")
                list_view.append(item)

        # Separator + Regular projects
        if regular:
            list_view.append(SidebarSeparator())
            for p in regular:
                item = ProjectItem(p)
                if p.id == self.selected_id:
                    item.add_class("selected-project")
                list_view.append(item)

    def on_list_view_selected(self, event: ListView.Selected) -> None:
        if isinstance(event.item, ProjectItem):
            self.selected_id = event.item._project_id
            self._highlight_selected()
            self.post_message(
                ProjectSelected(
                    event.item._project_id,
                    event.item._display_name,
                )
            )

    def _highlight_selected(self) -> None:
        for item in self.query(ProjectItem):
            if item._project_id == self.selected_id:
                item.add_class("selected-project")
            else:
                item.remove_class("selected-project")
