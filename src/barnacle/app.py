"""Main Barnacle application."""

from __future__ import annotations

from pathlib import Path

from collections.abc import Iterable

from textual.app import App, ComposeResult, SystemCommand
from textual.containers import Vertical
from textual.screen import Screen
from textual.widgets import Label, ListView
from textual.timer import Timer

from barnacle.api import TodoistClient
from barnacle.config import Config
from barnacle.models import AppState
from barnacle.themes import Theme, get_theme, available_themes

from barnacle.widgets.dialogs import (
    AddTaskDialog, MoveTaskDialog, TagTaskDialog,
    CreateLabelDialog, DeleteLabelDialog,
)
from barnacle.widgets.footer import BarnacleFooter
from barnacle.widgets.sidebar import ProjectSelected, Sidebar
from barnacle.widgets.task_list import TaskList

CSS_PATH = Path(__file__).parent / "css" / "app.tcss"

SIDEBAR_MIN_WIDTH = 12
SIDEBAR_MAX_WIDTH = 50
SIDEBAR_STEP = 2


from functools import partial  # noqa: E402
from textual.command import Provider, Hits, Hit, DiscoveryHit


class BarnacleCommandProvider(Provider):
    """Command palette provider with controlled ordering."""

    async def discover(self) -> Hits:
        # Yield in exact order — no sorting
        for name, help_text, callback, discover in self.app.get_system_commands(self.screen):
            if discover:
                yield DiscoveryHit(name, callback, help=help_text)

    async def search(self, query: str) -> Hits:
        matcher = self.matcher(query)
        for name, help_text, callback, *_ in self.app.get_system_commands(self.screen):
            if (match := matcher.match(name)) > 0:
                yield Hit(match, matcher.highlight(name), callback, help=help_text)


class BarnacleApp(App):
    """Todoist TUI sidebar."""

    TITLE = "Barnacle"
    COMMANDS = {BarnacleCommandProvider}

    BINDINGS = [
        # Task actions (shown in footer row 1)
        ("a", "add_task"),
        ("m", "move_task"),
        ("l", "tag_task"),
        ("c", "complete_task"),
        ("t", "set_today"),
        ("p", "postpone_task"),
        # Navigation (shown in footer row 2)
        ("r", "refresh"),
        ("[", "toggle_sidebar"),
        ("less_than_sign", "shrink_sidebar"),
        ("greater_than_sign", "grow_sidebar"),
        ("left", "focus_sidebar"),
        ("right", "focus_tasks"),
        ("q", "quit"),
    ]

    def __init__(self, config: Config | None = None) -> None:
        self._config = config or Config.load()
        self._theme_colors = get_theme(self._config.theme)
        super().__init__(css_path=CSS_PATH)
        self._client: TodoistClient | None = None
        self._state = AppState()
        self._sidebar_visible = self._config.ui.show_sidebar
        self._sidebar_width = self._config.ui.sidebar_width
        self._poll_timer: Timer | None = None

    def compose(self) -> ComposeResult:
        sidebar = Sidebar(id="sidebar")
        if not self._sidebar_visible:
            sidebar.add_class("collapsed")
        yield sidebar
        with Vertical(id="task-area"):
            yield TaskList(id="task-list")
        yield BarnacleFooter()

    def on_mount(self) -> None:
        # Register a Textual-level theme that matches our Barnacle theme
        # so Textual's base layer doesn't fight our CSS
        self._register_textual_theme()
        self._apply_theme()
        token = Config.get_api_token()
        if not token:
            self.notify(
                "Set TODOIST_API_TOKEN environment variable",
                severity="error",
                timeout=10,
            )
            return
        self._client = TodoistClient(token)
        self.run_worker(self._initial_load(), exclusive=True)

        # Set up auto-poll if configured
        if self._config.behavior.auto_poll_minutes > 0:
            interval = self._config.behavior.auto_poll_minutes * 60
            self._poll_timer = self.set_interval(interval, self._auto_refresh)

    def get_system_commands(self, screen: Screen) -> Iterable[SystemCommand]:
        # 1. Label management
        yield SystemCommand(
            "Create Label",
            "Create a new Todoist label",
            self.action_create_label,
        )
        yield SystemCommand(
            "Delete Label",
            "Delete an existing Todoist label",
            self.action_delete_label,
        )
        # 2. Keys
        if screen.query("HelpPanel"):
            yield SystemCommand(
                "Keys",
                "Hide the keys and help panel",
                self.action_hide_help_panel,
            )
        else:
            yield SystemCommand(
                "Keys",
                "Show help for keys and focused widget",
                self.action_show_help_panel,
            )
        # 3. Themes
        for name in available_themes():
            yield SystemCommand(
                f"Theme: {name.title()}",
                f"Switch to the {name} theme",
                partial(self.switch_theme, name),
            )
        # 4. Quit (always last)
        yield SystemCommand(
            "Quit",
            "Quit Barnacle",
            self.action_quit,
        )

    def _build_theme_css(self, theme: Theme) -> str:
        t = theme
        return f"""
        Screen {{
            background: {t.background};
            color: {t.foreground};
        }}

        #sidebar {{
            background: {t.surface_dim};
            border-right: solid {t.border};
            width: {self._sidebar_width};
        }}

        #sidebar-scroll {{
            background: {t.surface_dim};
        }}

        #project-list {{
            background: {t.surface_dim};
        }}

        #project-list > ListItem {{
            background: {t.surface_dim};
            color: {t.foreground};
        }}

        #project-list > ListItem.selected-project {{
            color: {t.accent};
        }}

        #project-list > ListItem.-highlight {{
            background: {t.highlight_bg};
            color: {t.highlight_fg};
        }}

        .sidebar-sep-line {{
            width: 100%;
            border-bottom: solid {t.border};
            height: 1;
        }}

        SidebarSeparator {{
            height: 1;
            max-height: 1;
            background: {t.surface_dim};
        }}

        #task-header {{
            background: {t.surface};
            color: {t.accent};
        }}

        #task-area {{
            background: {t.background};
        }}

        #task-list-view {{
            background: {t.background};
        }}

        #task-list-view > ListItem {{
            background: {t.background};
            color: {t.foreground};
        }}

        #task-list-view > ListItem.-highlight {{
            background: {t.selection_bg};
            color: {t.selection_fg};
        }}

        .section-header {{
            color: {t.section_header};
            text-style: bold;
        }}

        .task-completed {{
            color: {t.completed};
            text-style: strike;
        }}

        .task-postponed {{
            color: {t.muted};
            text-style: italic;
        }}

        .task-overdue {{
            color: {t.overdue};
        }}

        .task-today {{
            color: {t.today};
        }}

        .task-future {{
            color: {t.future};
        }}

        .priority-urgent {{
            color: {t.priority_urgent};
        }}

        .priority-high {{
            color: {t.priority_high};
        }}

        .priority-medium {{
            color: {t.priority_medium};
        }}

        .priority-low {{
            color: {t.priority_low};
        }}

        BarnacleFooter {{
            background: {t.surface_dim};
        }}

        #footer-row-1 {{
            background: {t.surface_dim};
        }}

        #footer-row-2 {{
            background: {t.surface};
        }}

        #footer-actions {{
            color: {t.accent};
            width: 1fr;
        }}

        #footer-nav {{
            color: {t.foreground};
            width: 1fr;
        }}

        #add-task-dialog, #move-task-dialog {{
            background: {t.surface};
            border: solid {t.border};
        }}

        #dialog-title {{
            color: {t.accent};
        }}

        #dialog-hint {{
            color: {t.muted};
        }}

        Input {{
            background: {t.surface_dim};
            color: {t.foreground};
            border: solid {t.border};
        }}

        Input:focus {{
            border: solid {t.accent};
        }}

        #move-project-list {{
            height: auto;
            max-height: 12;
            background: {t.surface};
        }}

        #move-project-list > ListItem {{
            height: 1;
            background: {t.surface};
            color: {t.foreground};
        }}

        #move-project-list > ListItem.-highlight {{
            background: {t.selection_bg};
            color: {t.selection_fg};
        }}
        """

    def _register_textual_theme(self) -> None:
        """Register a Textual-level theme that aligns with our Barnacle colors."""
        from textual.theme import Theme as TextualTheme
        t = self._theme_colors
        self.register_theme(
            TextualTheme(
                name="barnacle",
                primary=t.accent,
                secondary=t.accent_dim,
                background=t.background,
                surface=t.surface,
                panel=t.surface_dim,
                foreground=t.foreground,
                boost=t.surface_bright,
                dark=True,
            )
        )
        self.theme = "barnacle"

    def _apply_theme(self) -> None:
        self.dark = True
        raw_css = self._build_theme_css(self._theme_colors)
        self.stylesheet.add_source(raw_css, read_from="barnacle-theme")

    def switch_theme(self, theme_name: str) -> None:
        """Switch to a different theme at runtime and persist to config."""
        self._theme_colors = get_theme(theme_name)
        self._register_textual_theme()
        raw_css = self._build_theme_css(self._theme_colors)
        self.stylesheet.add_source(raw_css, read_from="barnacle-theme")
        self.refresh_css(animate=False)
        self._config.save_theme(theme_name)
        self.notify(f"Theme: {theme_name}", timeout=2)

    async def _initial_load(self) -> None:
        await self._do_refresh()
        # Select the default view
        default = self._config.ui.default_view
        self._state.selected_project_id = default
        sidebar = self.query_one("#sidebar", Sidebar)
        sidebar.selected_id = default
        self._update_task_display()

    async def _do_refresh(self) -> None:
        if not self._client:
            return
        self._state.is_loading = True

        try:
            self._state.projects = self._client.fetch_projects()
            self._state.sections = self._client.fetch_sections()
            self._state.tasks = self._client.fetch_tasks()
            self._state.labels = self._client.fetch_labels()

            # Clear pending states on refresh
            for t in self._state.tasks:
                t.pending_complete = False
                t.pending_postpone = False

            sidebar = self.query_one("#sidebar", Sidebar)
            fav_labels = [l for l in self._state.labels if l.is_favorite]
            sidebar.update_projects(self._state.projects, fav_labels)
            self._update_task_display()

            from datetime import datetime
            self._state.last_sync = datetime.now().strftime("%H:%M:%S")
            self.notify(f"Synced at {self._state.last_sync}", timeout=2)
        except Exception as e:
            self.notify(f"Sync failed: {e}", severity="error", timeout=5)
        finally:
            self._state.is_loading = False

    def _auto_refresh(self) -> None:
        self.run_worker(self._do_refresh(), exclusive=True)

    def _update_task_display(self) -> None:
        pid = self._state.selected_project_id
        tasks = self._state.get_tasks_for_project(pid)

        # Determine sections and header
        header = "Today"
        sections = []
        date_groups = None

        if pid == "upcoming":
            date_groups = self._state.get_upcoming_date_groups()
        elif pid not in ("today",) and not pid.startswith("label:"):
            sections = self._state.get_sections_for_project(pid)

        if pid.startswith("label:"):
            header = f"@{pid[6:]}"
        else:
            for p in self._state.projects:
                if p.id == pid:
                    header = p.name
                    break

        task_list = self.query_one("#task-list", TaskList)
        if date_groups is not None:
            task_list.update_tasks_grouped(date_groups, header)
        else:
            task_list.update_tasks(tasks, sections, header)

    def on_project_selected(self, event: ProjectSelected) -> None:
        self._state.selected_project_id = event.project_id
        self._update_task_display()

    def action_refresh(self) -> None:
        self.run_worker(self._do_refresh(), exclusive=True)

    def action_toggle_sidebar(self) -> None:
        sidebar = self.query_one("#sidebar")
        self._sidebar_visible = not self._sidebar_visible
        if self._sidebar_visible:
            sidebar.remove_class("collapsed")
        else:
            sidebar.add_class("collapsed")

    def action_shrink_sidebar(self) -> None:
        new_width = max(SIDEBAR_MIN_WIDTH, self._sidebar_width - SIDEBAR_STEP)
        if new_width != self._sidebar_width:
            self._sidebar_width = new_width
            sidebar = self.query_one("#sidebar")
            sidebar.styles.width = new_width

    def action_grow_sidebar(self) -> None:
        new_width = min(SIDEBAR_MAX_WIDTH, self._sidebar_width + SIDEBAR_STEP)
        if new_width != self._sidebar_width:
            self._sidebar_width = new_width
            sidebar = self.query_one("#sidebar")
            sidebar.styles.width = new_width

    def action_focus_sidebar(self) -> None:
        # Only switch panes on the main screen, not in modals/palette
        if len(self.screen_stack) > 1:
            return
        if self._sidebar_visible:
            project_list = self.query_one("#project-list", ListView)
            project_list.focus()
            if project_list.index is None or project_list.index < 0:
                project_list.index = 0

    def action_focus_tasks(self) -> None:
        # Only switch panes on the main screen, not in modals/palette
        if len(self.screen_stack) > 1:
            return
        task_list_view = self.query_one("#task-list-view", ListView)
        task_list_view.focus()
        if task_list_view.children:
            task_list_view.index = 0

    def action_complete_task(self) -> None:
        task_list = self.query_one("#task-list", TaskList)
        task = task_list.get_selected_task()
        if not task or task.pending_complete:
            return
        task.pending_complete = True
        self._update_task_display()
        if self._client:
            self.run_worker(self._do_complete(task.id))

    async def _do_complete(self, task_id: str) -> None:
        if self._client:
            success = self._client.complete_task(task_id)
            if not success:
                self.notify("Failed to complete task", severity="error")

    def action_postpone_task(self) -> None:
        task_list = self.query_one("#task-list", TaskList)
        task = task_list.get_selected_task()
        if not task or task.pending_postpone or task.pending_complete:
            return
        task.pending_postpone = True
        # Update due date locally to approximate "next week" for display
        due_string = self._config.behavior.postpone_default
        task.due_string = due_string
        from datetime import date, timedelta
        task.due_date = (date.today() + timedelta(days=7)).isoformat()
        self._update_task_display()
        if self._client:
            self.run_worker(self._do_postpone(task.id, due_string))

    async def _do_postpone(self, task_id: str, due_string: str) -> None:
        if self._client:
            success = self._client.postpone_task(task_id, due_string)
            if not success:
                self.notify("Failed to postpone task", severity="error")

    def action_set_today(self) -> None:
        task_list = self.query_one("#task-list", TaskList)
        task = task_list.get_selected_task()
        if not task or task.pending_complete or task.pending_postpone:
            return
        from datetime import date
        task.due_date = date.today().isoformat()
        task.due_string = "today"
        self._update_task_display()
        if self._client:
            self.run_worker(self._do_set_today(task.id))

    async def _do_set_today(self, task_id: str) -> None:
        if self._client:
            success = self._client.set_due_today(task_id)
            if not success:
                self.notify("Failed to set task to today", severity="error")

    def action_move_task(self) -> None:
        task_list = self.query_one("#task-list", TaskList)
        task = task_list.get_selected_task()
        if not task or task.pending_complete:
            return

        # Build list of target projects (exclude Today virtual view and current project)
        targets = []
        for p in self._state.projects:
            if p.id in ("today", "upcoming") or p.id.startswith("label:"):
                continue
            if p.id == task.project_id:
                continue
            targets.append((p.id, p.name))

        if not targets:
            self.notify("No other projects to move to", timeout=2)
            return

        self.push_screen(
            MoveTaskDialog(task.content, targets),
            partial(self._on_task_moved, task.id),
        )

    def _on_task_moved(self, task_id: str, project_id: str | None) -> None:
        if not project_id or not self._client:
            return

        # Optimistic update: change the task's project_id locally
        for t in self._state.tasks:
            if t.id == task_id:
                t.project_id = project_id
                break

        self._update_task_display()

        # Find project name for notification
        pname = project_id
        for p in self._state.projects:
            if p.id == project_id:
                pname = p.name
                break

        self.notify(f"Moved to {pname}", timeout=2)
        self.run_worker(self._do_move_task(task_id, project_id))

    async def _do_move_task(self, task_id: str, project_id: str) -> None:
        if self._client:
            success = self._client.move_task(task_id, project_id)
            if not success:
                self.notify("Failed to move task", severity="error")

    def action_tag_task(self) -> None:
        task_list = self.query_one("#task-list", TaskList)
        task = task_list.get_selected_task()
        if not task or task.pending_complete:
            return

        all_labels = sorted([l.name for l in self._state.labels])
        if not all_labels:
            self.notify("No labels found", timeout=2)
            return

        self.push_screen(
            TagTaskDialog(task.content, all_labels, list(task.labels)),
            partial(self._on_labels_changed, task.id),
        )

    def _on_labels_changed(
        self, task_id: str, changes: list[tuple[str, str]] | None
    ) -> None:
        if not changes or not self._client:
            return

        # Apply changes to local task state
        for t in self._state.tasks:
            if t.id == task_id:
                for action, label_name in changes:
                    if action == "add" and label_name not in t.labels:
                        t.labels.append(label_name)
                    elif action == "remove" and label_name in t.labels:
                        t.labels.remove(label_name)

                # Send final label set to API
                final_labels = list(t.labels)
                self._update_task_display()
                self.notify(f"Labels updated", timeout=2)
                self.run_worker(self._do_set_labels(task_id, final_labels))
                break

    async def _do_set_labels(self, task_id: str, labels: list[str]) -> None:
        if self._client:
            success = self._client.set_task_labels(task_id, labels)
            if not success:
                self.notify("Failed to update labels", severity="error")

    def action_create_label(self) -> None:
        self.push_screen(CreateLabelDialog(), self._on_label_created)

    def _on_label_created(self, name: str | None) -> None:
        if not name or not self._client:
            return
        # Check for duplicates
        if any(l.name == name for l in self._state.labels):
            self.notify(f"Label @{name} already exists", timeout=3)
            return
        self.run_worker(self._do_create_label(name))

    async def _do_create_label(self, name: str) -> None:
        if not self._client:
            return
        label = self._client.create_label(name)
        if label:
            self._state.labels.append(label)
            # Update sidebar with new favorite labels
            sidebar = self.query_one("#sidebar", Sidebar)
            fav_labels = [l for l in self._state.labels if l.is_favorite]
            sidebar.update_projects(self._state.projects, fav_labels)
            self.notify(f"Created @{name}", timeout=2)
        else:
            self.notify("Failed to create label", severity="error")

    def action_delete_label(self) -> None:
        labels = sorted(
            [(l.id, l.name) for l in self._state.labels],
            key=lambda x: x[1],
        )
        if not labels:
            self.notify("No labels to delete", timeout=2)
            return
        self.push_screen(DeleteLabelDialog(labels), self._on_label_deleted)

    def _on_label_deleted(self, label_id: str | None) -> None:
        if not label_id or not self._client:
            return
        # Find label name for notification
        label_name = label_id
        for l in self._state.labels:
            if l.id == label_id:
                label_name = l.name
                break
        self.run_worker(self._do_delete_label(label_id, label_name))

    async def _do_delete_label(self, label_id: str, label_name: str) -> None:
        if not self._client:
            return
        success = self._client.delete_label(label_id)
        if success:
            self._state.labels = [l for l in self._state.labels if l.id != label_id]
            # Remove label from all tasks locally
            for t in self._state.tasks:
                if label_name in t.labels:
                    t.labels.remove(label_name)
            # Update sidebar
            sidebar = self.query_one("#sidebar", Sidebar)
            fav_labels = [l for l in self._state.labels if l.is_favorite]
            sidebar.update_projects(self._state.projects, fav_labels)
            self._update_task_display()
            self.notify(f"Deleted @{label_name}", timeout=2)
        else:
            self.notify("Failed to delete label", severity="error")

    def action_add_task(self) -> None:
        header = "Today"
        for p in self._state.projects:
            if p.id == self._state.selected_project_id:
                header = p.name
                break
        self.push_screen(AddTaskDialog(header), self._on_task_added)

    def _on_task_added(self, result: str | None) -> None:
        if not result or not self._client:
            return

        if "|||" in result:
            content, due = result.split("|||", 1)
        else:
            content = result
            due = None

        pid = self._state.selected_project_id
        project_id = pid if pid not in ("today", "upcoming", "inbox") and not pid.startswith("label:") else None

        self.run_worker(self._do_add_task(content, project_id, due))

    async def _do_add_task(
        self,
        content: str,
        project_id: str | None,
        due: str | None,
    ) -> None:
        if not self._client:
            return
        task = self._client.add_task(content, project_id, due)
        if task:
            self._state.tasks.append(task)
            self._update_task_display()
            self.notify("Task added", timeout=2)
        else:
            self.notify("Failed to add task", severity="error")
