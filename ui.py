import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, List, Dict, Any, Callable
from datetime import datetime, timedelta
from calendar import monthrange
from models import Task, TaskTree, Quadrant, Category, TimeRecord, AppState
from data_manager import DataManager
from copy import deepcopy


class CalendarPopup(tk.Toplevel):
    def __init__(self, master, callback: Callable, initial_date: Optional[datetime] = None, **kwargs):
        super().__init__(master, **kwargs)
        self.callback = callback
        self.initial_date = initial_date if initial_date else datetime.now()
        self.current_year = self.initial_date.year
        self.current_month = self.initial_date.month
        self.selected_date: Optional[datetime] = None
        
        self._setup_window()
        self._create_calendar()
    
    def _setup_window(self):
        self.title("选择日期")
        self.resizable(False, False)
        self.configure(bg="#2A2A4A")
        self.transient(self.master)
        self.grab_set()
        
        self.geometry(f"+{self.master.winfo_rootx()}+{self.master.winfo_rooty() + self.master.winfo_height()}")
    
    def _create_calendar(self):
        self.header_frame = tk.Frame(self, bg="#2A2A4A")
        self.header_frame.pack(fill="x", padx=5, pady=5)
        
        self.prev_btn = tk.Button(
            self.header_frame,
            text="<",
            command=self._prev_month,
            bg="#3A5FCD",
            fg="#FFFFFF",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padx=10,
            cursor="hand2"
        )
        self.prev_btn.pack(side="left")
        
        self.month_year_label = tk.Label(
            self.header_frame,
            text="",
            bg="#2A2A4A",
            fg="#FFFFFF",
            font=("Segoe UI", 10, "bold")
        )
        self.month_year_label.pack(side="left", expand=True)
        
        self.next_btn = tk.Button(
            self.header_frame,
            text=">",
            command=self._next_month,
            bg="#3A5FCD",
            fg="#FFFFFF",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padx=10,
            cursor="hand2"
        )
        self.next_btn.pack(side="right")
        
        self.days_frame = tk.Frame(self, bg="#2A2A4A")
        self.days_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        days = ["日", "一", "二", "三", "四", "五", "六"]
        for i, day in enumerate(days):
            label = tk.Label(
                self.days_frame,
                text=day,
                bg="#3A3A5A",
                fg="#FFFFFF",
                font=("Segoe UI", 9),
                width=4
            )
            label.grid(row=0, column=i, padx=1, pady=1)
        
        self._update_calendar()
        
        self.button_frame = tk.Frame(self, bg="#2A2A4A")
        self.button_frame.pack(fill="x", padx=5, pady=10)
        
        self.clear_btn = tk.Button(
            self.button_frame,
            text="清除",
            command=self._clear_date,
            bg="#666666",
            fg="#FFFFFF",
            font=("Segoe UI", 9),
            relief="flat",
            padx=15,
            cursor="hand2"
        )
        self.clear_btn.pack(side="left", padx=5)
        
        self.cancel_btn = tk.Button(
            self.button_frame,
            text="取消",
            command=self.destroy,
            bg="#666666",
            fg="#FFFFFF",
            font=("Segoe UI", 9),
            relief="flat",
            padx=15,
            cursor="hand2"
        )
        self.cancel_btn.pack(side="right", padx=5)
    
    def _update_calendar(self):
        for widget in self.days_frame.winfo_children():
            if int(widget.grid_info()["row"]) > 0:
                widget.destroy()
        
        self.month_year_label.config(
            text=f"{self.current_year}年 {self.current_month}月"
        )
        
        first_day_weekday, num_days = monthrange(self.current_year, self.current_month)
        
        current_row = 1
        current_col = first_day_weekday
        
        for day in range(1, num_days + 1):
            date = datetime(self.current_year, self.current_month, day)
            is_today = (date.date() == datetime.now().date())
            is_selected = (self.selected_date and date.date() == self.selected_date.date())
            is_initial = (self.initial_date and date.date() == self.initial_date.date())
            
            bg_color = "#1A1A2E"
            fg_color = "#FFFFFF"
            
            if is_selected:
                bg_color = "#3A5FCD"
            elif is_today:
                bg_color = "#FF5722"
            elif is_initial:
                bg_color = "#4CAF50"
            
            btn = tk.Button(
                self.days_frame,
                text=str(day),
                bg=bg_color,
                fg=fg_color,
                font=("Segoe UI", 9),
                width=4,
                relief="flat",
                cursor="hand2",
                command=lambda d=date: self._select_date(d)
            )
            btn.grid(row=current_row, column=current_col, padx=1, pady=1)
            
            current_col += 1
            if current_col > 6:
                current_col = 0
                current_row += 1
    
    def _prev_month(self):
        self.current_month -= 1
        if self.current_month < 1:
            self.current_month = 12
            self.current_year -= 1
        self._update_calendar()
    
    def _next_month(self):
        self.current_month += 1
        if self.current_month > 12:
            self.current_month = 1
            self.current_year += 1
        self._update_calendar()
    
    def _select_date(self, date: datetime):
        self.selected_date = date
        self.callback(date)
        self.destroy()
    
    def _clear_date(self):
        self.callback(None)
        self.destroy()


class TagWidget(tk.Frame):
    def __init__(self, master, tag: str, on_remove: Optional[Callable] = None, **kwargs):
        super().__init__(master, **kwargs)
        self.tag = tag
        self.on_remove = on_remove
        
        self.configure(bg="#3A5FCD", cursor="hand2")
        
        self.tag_label = tk.Label(
            self,
            text=tag,
            bg="#3A5FCD",
            fg="#FFFFFF",
            font=("Segoe UI", 8),
            padx=6
        )
        self.tag_label.pack(side="left")
        
        self.remove_btn = tk.Label(
            self,
            text="×",
            bg="#3A5FCD",
            fg="#FFFFFF",
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
            padx=4
        )
        self.remove_btn.pack(side="left")
        
        self.remove_btn.bind("<Button-1>", self._on_remove)
        self.tag_label.bind("<Button-1>", self._on_remove)
        self.bind("<Button-1>", self._on_remove)
    
    def _on_remove(self, event):
        if self.on_remove:
            self.on_remove(self.tag)


class TagInput(tk.Frame):
    def __init__(self, master, on_change: Optional[Callable] = None, **kwargs):
        super().__init__(master, **kwargs)
        self.on_change = on_change
        self.tags: List[str] = []
        self.tag_widgets: List[TagWidget] = []
        
        self.configure(bg="#2A2A4A")
        
        self.tags_frame = tk.Frame(self, bg="#2A2A4A")
        self.tags_frame.pack(fill="x", pady=5)
        
        self.entry_var = tk.StringVar()
        self.entry = tk.Entry(
            self,
            textvariable=self.entry_var,
            bg="#1A1A2E",
            fg="#FFFFFF",
            insertbackground="#FFFFFF",
            font=("Segoe UI", 9),
            relief="flat",
            highlightthickness=1,
            highlightbackground="#3A3A5A",
            highlightcolor="#3A5FCD"
        )
        self.entry.pack(fill="x")
        self.entry.bind("<Return>", self._on_return)
        self.entry.bind("<BackSpace>", self._on_backspace)
    
    def _on_return(self, event):
        tag = self.entry_var.get().strip()
        if tag and tag not in self.tags:
            self.add_tag(tag)
        self.entry_var.set("")
        return "break"
    
    def _on_backspace(self, event):
        if not self.entry_var.get() and self.tags:
            self.remove_tag(self.tags[-1])
            return "break"
    
    def _on_tag_remove(self, tag: str):
        self.remove_tag(tag)
    
    def add_tag(self, tag: str):
        if tag and tag not in self.tags:
            self.tags.append(tag)
            tag_widget = TagWidget(
                self.tags_frame,
                tag,
                on_remove=self._on_tag_remove
            )
            tag_widget.pack(side="left", padx=2, pady=2)
            self.tag_widgets.append(tag_widget)
            if self.on_change:
                self.on_change(self.tags.copy())
    
    def remove_tag(self, tag: str):
        if tag in self.tags:
            self.tags.remove(tag)
            for widget in self.tag_widgets:
                if widget.tag == tag:
                    widget.destroy()
                    self.tag_widgets.remove(widget)
                    break
            if self.on_change:
                self.on_change(self.tags.copy())
    
    def set_tags(self, tags: List[str]):
        for widget in self.tag_widgets:
            widget.destroy()
        self.tag_widgets.clear()
        self.tags.clear()
        
        for tag in tags:
            self.add_tag(tag)
    
    def get_tags(self) -> List[str]:
        return self.tags.copy()


class QuadrantSelector(tk.Frame):
    def __init__(self, master, on_select: Optional[Callable] = None, **kwargs):
        super().__init__(master, **kwargs)
        self.on_select = on_select
        self.selected_quadrant: Optional[Quadrant] = None
        self.buttons: Dict[Quadrant, tk.Button] = {}
        
        self.configure(bg="#2A2A4A")
        
        self._create_selector()
    
    def _create_selector(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        quadrant_configs = [
            (Quadrant.IMPORTANT, 0, 0, "重要\n不紧急", "#4CAF50"),
            (Quadrant.CRITICAL, 0, 1, "紧急\n重要", "#FF5252"),
            (Quadrant.NORMAL, 1, 0, "不紧急\n不重要", "#9E9E9E"),
            (Quadrant.URGENT, 1, 1, "紧急\n不重要", "#FFC107"),
        ]
        
        for quadrant, row, col, text, color in quadrant_configs:
            btn = tk.Button(
                self,
                text=text,
                bg=color,
                fg="#FFFFFF",
                font=("Segoe UI", 9, "bold"),
                relief="flat",
                padx=20,
                pady=15,
                cursor="hand2",
                command=lambda q=quadrant: self._on_quadrant_select(q)
            )
            btn.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")
            self.buttons[quadrant] = btn
        
        self.header_label = tk.Label(
            self,
            text="          紧急程度          ",
            bg="#2A2A4A",
            fg="#FFFFFF",
            font=("Segoe UI", 8)
        )
        self.header_label.grid(row=0, column=0, columnspan=2, pady=(0, 5), sticky="s")
        
        self.urgent_label = tk.Label(
            self,
            text="紧急",
            bg="#2A2A4A",
            fg="#FFFFFF",
            font=("Segoe UI", 8)
        )
        self.urgent_label.grid(row=0, column=1, columnspan=1, pady=(0, 5), sticky="se")
        
        self.not_urgent_label = tk.Label(
            self,
            text="不紧急",
            bg="#2A2A4A",
            fg="#FFFFFF",
            font=("Segoe UI", 8)
        )
        self.not_urgent_label.grid(row=0, column=0, columnspan=1, pady=(0, 5), sticky="sw")
        
        self.important_label = tk.Label(
            self,
            text="重要",
            bg="#2A2A4A",
            fg="#FFFFFF",
            font=("Segoe UI", 8)
        )
        self.important_label.grid(row=0, column=0, rowspan=1, padx=(0, 5), sticky="w")
        
        self.not_important_label = tk.Label(
            self,
            text="不重要",
            bg="#2A2A4A",
            fg="#FFFFFF",
            font=("Segoe UI", 8)
        )
        self.not_important_label.grid(row=1, column=0, rowspan=1, padx=(0, 5), sticky="w")
    
    def _on_quadrant_select(self, quadrant: Quadrant):
        self.set_quadrant(quadrant)
    
    def set_quadrant(self, quadrant: Quadrant):
        self.selected_quadrant = quadrant
        
        for q, btn in self.buttons.items():
            if q == quadrant:
                btn.configure(
                    relief="solid",
                    highlightthickness=3,
                    highlightbackground="#FFFFFF"
                )
            else:
                btn.configure(
                    relief="flat",
                    highlightthickness=0
                )
        
        if self.on_select:
            self.on_select(quadrant)
    
    def get_quadrant(self) -> Optional[Quadrant]:
        return self.selected_quadrant


class TreeNode:
    def __init__(self, task: Task, parent_node: Optional['TreeNode'] = None):
        self.task = task
        self.parent_node = parent_node
        self.children: List['TreeNode'] = []
        self.is_expanded = False
        self.widget: Optional[tk.Frame] = None
        self._y: int = 0
        self._height: int = 0
    
    @property
    def depth(self) -> int:
        if self.parent_node is None:
            return 0
        return self.parent_node.depth + 1
    
    def add_child(self, child_node: 'TreeNode'):
        child_node.parent_node = self
        self.children.append(child_node)
    
    def remove_child(self, child_node: 'TreeNode'):
        if child_node in self.children:
            self.children.remove(child_node)
            child_node.parent_node = None


class TreeView(tk.Frame):
    def __init__(
        self,
        master,
        on_select: Optional[Callable] = None,
        on_drag_complete: Optional[Callable] = None,
        **kwargs
    ):
        super().__init__(master, **kwargs)
        self.on_select = on_select
        self.on_drag_complete = on_drag_complete
        
        self.nodes: Dict[int, TreeNode] = {}
        self.root_nodes: List[TreeNode] = []
        self.selected_node: Optional[TreeNode] = None
        self.expanded_node_ids: List[int] = []
        
        self._drag_source: Optional[TreeNode] = None
        self._drag_target: Optional[TreeNode] = None
        self._drag_indicator_widget: Optional[tk.Frame] = None
        self._is_ctrl_drag: bool = False
        
        self._setup_ui()
        self._bind_events()
    
    def _setup_ui(self):
        self.configure(bg="#1A1A2E")
        
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        self.canvas = tk.Canvas(
            self,
            bg="#1A1A2E",
            highlightthickness=0
        )
        self.canvas.grid(row=0, column=0, sticky="nsew")
        
        self.scrollbar = ttk.Scrollbar(
            self,
            orient="vertical",
            command=self.canvas.yview
        )
        self.scrollbar.grid(row=0, column=1, sticky="ns")
        
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        self.inner_frame = tk.Frame(self.canvas, bg="#1A1A2E")
        self.canvas_window = self.canvas.create_window(
            (0, 0),
            window=self.inner_frame,
            anchor="nw"
        )
        
        self.inner_frame.bind("<Configure>", self._on_inner_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)
    
    def _bind_events(self):
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)
    
    def _on_inner_configure(self, event):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
    
    def _on_canvas_configure(self, event):
        self.canvas.itemconfig(self.canvas_window, width=event.width)
    
    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")
    
    def clear(self):
        for widget in self.inner_frame.winfo_children():
            widget.destroy()
        self.nodes.clear()
        self.root_nodes.clear()
        self.selected_node = None
    
    def load_tasks(self, tasks: List[Task], expanded_ids: Optional[List[int]] = None):
        self.clear()
        if expanded_ids:
            self.expanded_node_ids = expanded_ids
        
        for task in tasks:
            self._add_task_to_tree(task)
        
        self._render()
    
    def _add_task_to_tree(self, task: Task, parent_node: Optional[TreeNode] = None) -> TreeNode:
        node = TreeNode(task, parent_node)
        self.nodes[task.id] = node
        
        if task.id in self.expanded_node_ids:
            node.is_expanded = True
        
        if parent_node:
            parent_node.add_child(node)
        else:
            self.root_nodes.append(node)
        
        for child_task in task.children:
            self._add_task_to_tree(child_task, node)
        
        return node
    
    def _render(self):
        for widget in self.inner_frame.winfo_children():
            widget.destroy()
        
        self._y_offset = 0
        
        for node in self.root_nodes:
            self._render_node(node)
        
        self.inner_frame.update_idletasks()
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
    
    def _render_node(self, node: TreeNode):
        widget = self._create_node_widget(node)
        widget.pack(fill="x", pady=(0, 1))
        node.widget = widget
        
        if node.is_expanded and node.children:
            for child in node.children:
                self._render_node(child)
    
    def _create_node_widget(self, node: TreeNode) -> tk.Frame:
        task = node.task
        depth = node.depth
        
        widget = tk.Frame(self.inner_frame, bg="#2A2A4A")
        widget._node = node
        
        padding_left = depth * 20 + 5
        
        widget.grid_columnconfigure(1, weight=1)
        
        expand_frame = tk.Frame(widget, bg="#2A2A4A", width=padding_left)
        expand_frame.grid(row=0, column=0, sticky="w")
        expand_frame.pack_propagate(False)
        
        if task.has_children:
            expand_icon = "▼" if node.is_expanded else "▶"
            expand_btn = tk.Label(
                expand_frame,
                text=expand_icon,
                bg="#2A2A4A",
                fg="#888888",
                font=("Segoe UI", 8),
                cursor="hand2"
            )
            expand_btn.pack(side="left", padx=(padding_left - 15, 0))
            expand_btn.bind("<Button-1>", lambda e, n=node: self._toggle_expand(n))
        else:
            spacer = tk.Frame(expand_frame, bg="#2A2A4A", width=padding_left - 15)
            spacer.pack(side="left")
        
        content_frame = tk.Frame(widget, bg="#2A2A4A")
        content_frame.grid(row=0, column=1, sticky="ew", padx=(0, 5), pady=5)
        
        checkbox_var = tk.BooleanVar(value=task.is_completed)
        checkbox = tk.Checkbutton(
            content_frame,
            variable=checkbox_var,
            bg="#2A2A4A",
            activebackground="#2A2A4A",
            selectcolor="#3A3A5A",
            command=lambda: self._on_checkbox_change(node)
        )
        checkbox.pack(side="left", padx=(0, 5))
        
        title_frame = tk.Frame(content_frame, bg="#2A2A4A")
        title_frame.pack(side="left", fill="x", expand=True)
        
        title_text = task.title
        if task.is_completed:
            title_text = f"✓ {title_text}"
        
        title_label = tk.Label(
            title_frame,
            text=title_text,
            bg="#2A2A4A",
            fg="#FFFFFF" if not task.is_completed else "#888888",
            font=("Segoe UI", 9),
            anchor="w"
        )
        title_label.pack(fill="x")
        
        if task.has_children:
            progress = task.completion_progress
            progress_bar = tk.Frame(title_frame, bg="#3A3A5A", height=3)
            progress_bar.pack(fill="x", pady=(2, 0))
            
            progress_fill = tk.Frame(
                progress_bar,
                bg="#4CAF50",
                height=3,
                width=int(progress * 100)
            )
            progress_fill.pack(side="left")
            
            progress_label = tk.Label(
                title_frame,
                text=f"进度: {task.completion_percent}",
                bg="#2A2A4A",
                fg="#888888",
                font=("Segoe UI", 7)
            )
            progress_label.pack(fill="x")
        
        meta_frame = tk.Frame(content_frame, bg="#2A2A4A")
        meta_frame.pack(side="right")
        
        quadrant_color = task.quadrant.color
        quadrant_label = tk.Label(
            meta_frame,
            text="●",
            bg="#2A2A4A",
            fg=quadrant_color,
            font=("Segoe UI", 8)
        )
        quadrant_label.pack(side="left", padx=2)
        
        category_label = tk.Label(
            meta_frame,
            text=f"【{task.category.value}】",
            bg="#2A2A4A",
            fg="#66A3FF",
            font=("Segoe UI", 7)
        )
        category_label.pack(side="left", padx=2)
        
        widgets_to_bind = [
            widget, content_frame, title_frame, title_label,
            meta_frame, quadrant_label, category_label
        ]
        
        for w in widgets_to_bind:
            w.bind("<Button-1>", lambda e, n=node: self._on_node_click(n))
            w.bind("<Button-3>", lambda e, n=node: self._on_node_right_click(n, e))
            w.bind("<B1-Motion>", lambda e, n=node: self._on_drag_start(n, e))
        
        widget.bind("<ButtonRelease-1>", self._on_drag_end)
        
        return widget
    
    def _toggle_expand(self, node: TreeNode):
        node.is_expanded = not node.is_expanded
        
        if node.is_expanded and node.task.id not in self.expanded_node_ids:
            self.expanded_node_ids.append(node.task.id)
        elif not node.is_expanded and node.task.id in self.expanded_node_ids:
            self.expanded_node_ids.remove(node.task.id)
        
        self._render()
    
    def _on_checkbox_change(self, node: TreeNode):
        task = node.task
        checkbox_var = tk.BooleanVar(value=not task.is_completed)
        
        if checkbox_var.get():
            task.mark_complete()
        else:
            task.mark_incomplete()
        
        self._render()
        
        if self.on_select:
            self.on_select(task)
    
    def _on_node_click(self, node: TreeNode):
        self._select_node(node)
    
    def _on_node_right_click(self, node: TreeNode, event):
        self._select_node(node)
        if hasattr(self, 'on_right_click'):
            self.on_right_click(node.task, event)
    
    def _select_node(self, node: TreeNode):
        if self.selected_node and self.selected_node.widget:
            self.selected_node.widget.configure(bg="#2A2A4A")
            for child in self.selected_node.widget.winfo_children():
                if hasattr(child, 'configure'):
                    child.configure(bg="#2A2A4A")
        
        self.selected_node = node
        
        if node.widget:
            node.widget.configure(bg="#3A5FCD")
            for child in node.widget.winfo_children():
                if hasattr(child, 'configure'):
                    child.configure(bg="#3A5FCD")
        
        if self.on_select:
            self.on_select(node.task)
    
    def _on_drag_start(self, node: TreeNode, event):
        self._drag_source = node
        self._is_ctrl_drag = (event.state & 0x4) != 0
        
        self.canvas.config(cursor="hand2")
    
    def _on_drag_end(self, event):
        if self._drag_source and self._drag_target:
            if self.on_drag_complete:
                self.on_drag_complete(
                    self._drag_source.task,
                    self._drag_target.task,
                    self._is_ctrl_drag
                )
        
        self._drag_source = None
        self._drag_target = None
        self._is_ctrl_drag = False
        self.canvas.config(cursor="")
    
    def get_selected_task(self) -> Optional[Task]:
        if self.selected_node:
            return self.selected_node.task
        return None
    
    def get_expanded_node_ids(self) -> List[int]:
        return self.expanded_node_ids.copy()
    
    def refresh(self):
        self._render()


class TimelineWidget(tk.Frame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.configure(bg="#2A2A4A")
        
        self._setup_ui()
    
    def _setup_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        self.header_frame = tk.Frame(self, bg="#3A3A5A", padx=10, pady=10)
        self.header_frame.grid(row=0, column=0, sticky="ew")
        
        self.title_label = tk.Label(
            self.header_frame,
            text="今日时间轴",
            bg="#3A3A5A",
            fg="#FFFFFF",
            font=("Segoe UI", 11, "bold")
        )
        self.title_label.pack(side="left")
        
        today = datetime.now().strftime("%Y年%m月%d日")
        self.date_label = tk.Label(
            self.header_frame,
            text=today,
            bg="#3A3A5A",
            fg="#888888",
            font=("Segoe UI", 9)
        )
        self.date_label.pack(side="right")
        
        self.content_frame = tk.Frame(self, bg="#2A2A4A")
        self.content_frame.grid(row=1, column=0, sticky="nsew")
        
        self._show_empty_state()
    
    def _show_empty_state(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        empty_label = tk.Label(
            self.content_frame,
            text="今日暂无时间记录",
            bg="#2A2A4A",
            fg="#888888",
            font=("Segoe UI", 10)
        )
        empty_label.pack(expand=True)
    
    def load_time_records(self, tasks: List[Task]):
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        today_records = []
        
        for task in tasks:
            for record in task.get_today_time_records():
                today_records.append({
                    "task": task,
                    "record": record
                })
        
        if not today_records:
            self._show_empty_state()
            return
        
        today_records.sort(key=lambda x: x["record"].start_time)
        
        canvas = tk.Canvas(
            self.content_frame,
            bg="#2A2A4A",
            highlightthickness=0
        )
        scrollbar = ttk.Scrollbar(
            self.content_frame,
            orient="vertical",
            command=canvas.yview
        )
        scrollable_frame = tk.Frame(canvas, bg="#2A2A4A")
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        total_seconds = 0
        
        for item in today_records:
            task = item["task"]
            record = item["record"]
            total_seconds += record.duration
            
            record_frame = tk.Frame(scrollable_frame, bg="#1A1A2E", padx=10, pady=10)
            record_frame.pack(fill="x", pady=2, padx=5)
            
            title_label = tk.Label(
                record_frame,
                text=task.title,
                bg="#1A1A2E",
                fg="#FFFFFF",
                font=("Segoe UI", 9, "bold")
            )
            title_label.pack(anchor="w")
            
            time_str = ""
            if record.start_time:
                time_str += record.start_time.strftime("%H:%M")
            if record.end_time:
                time_str += " - " + record.end_time.strftime("%H:%M")
            
            time_label = tk.Label(
                record_frame,
                text=time_str,
                bg="#1A1A2E",
                fg="#888888",
                font=("Segoe UI", 8)
            )
            time_label.pack(anchor="w")
            
            duration_label = tk.Label(
                record_frame,
                text=f"持续: {record.duration_str}",
                bg="#1A1A2E",
                fg="#4CAF50",
                font=("Segoe UI", 8)
            )
            duration_label.pack(anchor="w")
        
        total_frame = tk.Frame(self, bg="#3A3A5A", padx=10, pady=10)
        total_frame.grid(row=2, column=0, sticky="ew")
        
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        total_time_str = f"{hours}小时{minutes}分钟" if hours > 0 else f"{minutes}分钟"
        
        total_label = tk.Label(
            total_frame,
            text=f"今日总计: {total_time_str}",
            bg="#3A3A5A",
            fg="#4CAF50",
            font=("Segoe UI", 10, "bold")
        )
        total_label.pack(side="right")


class TaskManagerApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.data_manager = DataManager()
        
        self.selected_task: Optional[Task] = None
        self.copied_task: Optional[Task] = None
        
        self._context_menu: Optional[tk.Menu] = None
        self._calendar_popup: Optional[CalendarPopup] = None
        
        self._setup_window()
        self._create_ui()
        self._restore_state()
        self._setup_callbacks()
        
        self.data_manager.start_auto_save(interval=30)
        self.data_manager.start_file_watcher(self._on_external_file_change)
        
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
    
    def _setup_window(self):
        self.root.title("高级任务管理器")
        self.root.configure(bg="#1A1A2E")
        
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_rowconfigure(0, weight=1)
    
    def _restore_state(self):
        state = self.data_manager.app_state
        
        self.root.geometry(
            f"{state.window_width}x{state.window_height}+{state.window_x}+{state.window_y}"
        )
    
    def _save_state(self):
        state = self.data_manager.app_state
        
        try:
            state.window_width = self.root.winfo_width()
            state.window_height = self.root.winfo_height()
            state.window_x = self.root.winfo_x()
            state.window_y = self.root.winfo_y()
            
            if self.selected_task:
                state.selected_task_id = self.selected_task.id
            
            if hasattr(self, 'tree_view'):
                state.expanded_nodes = self.tree_view.get_expanded_node_ids()
        except:
            pass
    
    def _create_ui(self):
        self.main_frame = tk.Frame(self.root, bg="#1A1A2E")
        self.main_frame.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        
        self.main_frame.grid_columnconfigure(0, weight=3)
        self.main_frame.grid_columnconfigure(1, weight=4)
        self.main_frame.grid_columnconfigure(2, weight=3)
        self.main_frame.grid_rowconfigure(1, weight=1)
        
        self._create_task_tree_panel()
        self._create_task_detail_panel()
        self._create_timeline_panel()
        
        self._refresh_tree_view()
    
    def _create_task_tree_panel(self):
        self.tree_header = tk.Frame(self.main_frame, bg="#2A2A4A", padx=10, pady=10)
        self.tree_header.grid(row=0, column=0, sticky="ew", padx=(0, 5), pady=(0, 5))
        
        self.tree_title = tk.Label(
            self.tree_header,
            text="任务树",
            bg="#2A2A4A",
            fg="#FFFFFF",
            font=("Segoe UI", 11, "bold")
        )
        self.tree_title.pack(side="left")
        
        self.toolbar_frame = tk.Frame(self.tree_header, bg="#2A2A4A")
        self.toolbar_frame.pack(side="right")
        
        self.add_root_btn = tk.Button(
            self.toolbar_frame,
            text="+ 新建",
            command=self._add_root_task,
            bg="#3A5FCD",
            fg="#FFFFFF",
            font=("Segoe UI", 9),
            relief="flat",
            padx=10,
            cursor="hand2"
        )
        self.add_root_btn.pack(side="left", padx=2)
        
        self.tree_container = tk.Frame(self.main_frame, bg="#1A1A2E")
        self.tree_container.grid(row=1, column=0, sticky="nsew", padx=(0, 5))
        
        self.tree_view = TreeView(
            self.tree_container,
            on_select=self._on_task_select
        )
        self.tree_view.pack(fill="both", expand=True)
        self.tree_view.on_right_click = self._on_tree_right_click
    
    def _create_task_detail_panel(self):
        self.detail_header = tk.Frame(self.main_frame, bg="#2A2A4A", padx=10, pady=10)
        self.detail_header.grid(row=0, column=1, sticky="ew", padx=(0, 5), pady=(0, 5))
        
        self.detail_title = tk.Label(
            self.detail_header,
            text="任务详情",
            bg="#2A2A4A",
            fg="#FFFFFF",
            font=("Segoe UI", 11, "bold")
        )
        self.detail_title.pack(side="left")
        
        self.detail_container = tk.Frame(self.main_frame, bg="#2A2A4A")
        self.detail_container.grid(row=1, column=1, sticky="nsew", padx=(0, 5))
        
        self._create_detail_form()
        self._show_detail_empty_state()
    
    def _create_detail_form(self):
        self.detail_form = tk.Frame(self.detail_container, bg="#2A2A4A", padx=20, pady=20)
        
        self.detail_form.grid_columnconfigure(1, weight=1)
        
        row = 0
        
        self.title_label = tk.Label(
            self.detail_form,
            text="标题 *",
            bg="#2A2A4A",
            fg="#FFFFFF",
            font=("Segoe UI", 9)
        )
        self.title_label.grid(row=row, column=0, sticky="w", pady=(0, 5))
        
        self.title_var = tk.StringVar()
        self.title_entry = tk.Entry(
            self.detail_form,
            textvariable=self.title_var,
            bg="#1A1A2E",
            fg="#FFFFFF",
            insertbackground="#FFFFFF",
            font=("Segoe UI", 10),
            relief="flat",
            highlightthickness=1,
            highlightbackground="#3A3A5A",
            highlightcolor="#3A5FCD"
        )
        self.title_entry.grid(row=row, column=1, sticky="ew", pady=(0, 5))
        row += 1
        
        self.desc_label = tk.Label(
            self.detail_form,
            text="描述",
            bg="#2A2A4A",
            fg="#FFFFFF",
            font=("Segoe UI", 9)
        )
        self.desc_label.grid(row=row, column=0, sticky="nw", pady=(15, 5))
        
        self.desc_text = tk.Text(
            self.detail_form,
            bg="#1A1A2E",
            fg="#FFFFFF",
            insertbackground="#FFFFFF",
            font=("Segoe UI", 9),
            relief="flat",
            highlightthickness=1,
            highlightbackground="#3A3A5A",
            highlightcolor="#3A5FCD",
            height=5,
            wrap="word"
        )
        self.desc_text.grid(row=row, column=1, sticky="ew", pady=(15, 5))
        row += 1
        
        self.quadrant_label = tk.Label(
            self.detail_form,
            text="四象限",
            bg="#2A2A4A",
            fg="#FFFFFF",
            font=("Segoe UI", 9)
        )
        self.quadrant_label.grid(row=row, column=0, sticky="nw", pady=(15, 5))
        
        self.quadrant_selector = QuadrantSelector(
            self.detail_form,
            on_select=self._on_quadrant_change
        )
        self.quadrant_selector.grid(row=row, column=1, sticky="w", pady=(15, 5))
        row += 1
        
        self.category_label = tk.Label(
            self.detail_form,
            text="分类",
            bg="#2A2A4A",
            fg="#FFFFFF",
            font=("Segoe UI", 9)
        )
        self.category_label.grid(row=row, column=0, sticky="w", pady=(15, 5))
        
        self.category_var = tk.StringVar()
        self.category_combo = ttk.Combobox(
            self.detail_form,
            textvariable=self.category_var,
            values=[c.value for c in Category],
            state="readonly",
            width=15
        )
        self.category_combo.grid(row=row, column=1, sticky="w", pady=(15, 5))
        self.category_combo.bind("<<ComboboxSelected>>", self._on_category_change)
        row += 1
        
        self.due_date_label = tk.Label(
            self.detail_form,
            text="截止日期",
            bg="#2A2A4A",
            fg="#FFFFFF",
            font=("Segoe UI", 9)
        )
        self.due_date_label.grid(row=row, column=0, sticky="w", pady=(15, 5))
        
        self.due_date_frame = tk.Frame(self.detail_form, bg="#2A2A4A")
        self.due_date_frame.grid(row=row, column=1, sticky="w", pady=(15, 5))
        
        self.due_date_var = tk.StringVar(value="未设置")
        self.due_date_entry = tk.Entry(
            self.due_date_frame,
            textvariable=self.due_date_var,
            bg="#1A1A2E",
            fg="#FFFFFF",
            font=("Segoe UI", 9),
            relief="flat",
            highlightthickness=1,
            highlightbackground="#3A3A5A",
            highlightcolor="#3A5FCD",
            width=15,
            state="readonly"
        )
        self.due_date_entry.pack(side="left")
        
        self.due_date_btn = tk.Button(
            self.due_date_frame,
            text="📅",
            command=self._show_calendar,
            bg="#3A5FCD",
            fg="#FFFFFF",
            font=("Segoe UI", 9),
            relief="flat",
            padx=8,
            cursor="hand2"
        )
        self.due_date_btn.pack(side="left", padx=(5, 0))
        row += 1
        
        self.tags_label = tk.Label(
            self.detail_form,
            text="标签",
            bg="#2A2A4A",
            fg="#FFFFFF",
            font=("Segoe UI", 9)
        )
        self.tags_label.grid(row=row, column=0, sticky="nw", pady=(15, 5))
        
        self.tag_input = TagInput(
            self.detail_form,
            on_change=self._on_tags_change
        )
        self.tag_input.grid(row=row, column=1, sticky="ew", pady=(15, 5))
        row += 1
        
        self.status_label = tk.Label(
            self.detail_form,
            text="状态",
            bg="#2A2A4A",
            fg="#FFFFFF",
            font=("Segoe UI", 9)
        )
        self.status_label.grid(row=row, column=0, sticky="w", pady=(15, 5))
        
        self.status_var = tk.StringVar(value="未完成")
        self.status_display = tk.Label(
            self.detail_form,
            textvariable=self.status_var,
            bg="#2A2A4A",
            fg="#FFFFFF",
            font=("Segoe UI", 9)
        )
        self.status_display.grid(row=row, column=1, sticky="w", pady=(15, 5))
        row += 1
        
        self.button_frame = tk.Frame(self.detail_form, bg="#2A2A4A")
        self.button_frame.grid(row=row, column=0, columnspan=2, sticky="ew", pady=(30, 0))
        
        self.save_btn = tk.Button(
            self.button_frame,
            text="保存",
            command=self._save_task,
            bg="#3A5FCD",
            fg="#FFFFFF",
            font=("Segoe UI", 9),
            relief="flat",
            padx=20,
            cursor="hand2"
        )
        self.save_btn.pack(side="left", padx=(0, 10))
        
        self.delete_btn = tk.Button(
            self.button_frame,
            text="删除",
            command=self._delete_task,
            bg="#DC3545",
            fg="#FFFFFF",
            font=("Segoe UI", 9),
            relief="flat",
            padx=20,
            cursor="hand2"
        )
        self.delete_btn.pack(side="left")
    
    def _show_detail_empty_state(self):
        self.detail_form.pack_forget()
        
        if not hasattr(self, 'detail_empty_state'):
            self.detail_empty_state = tk.Frame(self.detail_container, bg="#2A2A4A")
            
            empty_label = tk.Label(
                self.detail_empty_state,
                text="选择一个任务查看详情\n或点击左侧「新建」",
                bg="#2A2A4A",
                fg="#888888",
                font=("Segoe UI", 11),
                justify="center"
            )
            empty_label.pack(expand=True)
        
        self.detail_empty_state.pack(fill="both", expand=True)
    
    def _hide_detail_empty_state(self):
        if hasattr(self, 'detail_empty_state'):
            self.detail_empty_state.pack_forget()
        self.detail_form.pack(fill="both", expand=True)
    
    def _create_timeline_panel(self):
        self.timeline_container = tk.Frame(self.main_frame, bg="#2A2A4A")
        self.timeline_container.grid(row=0, column=2, rowspan=2, sticky="nsew")
        
        self.timeline_widget = TimelineWidget(self.timeline_container)
        self.timeline_widget.pack(fill="both", expand=True)
    
    def _setup_callbacks(self):
        self._bind_keyboard_shortcuts()
        
        self.root.bind("<Configure>", lambda e: self._save_state())
    
    def _bind_keyboard_shortcuts(self):
        self.root.bind("<Delete>", lambda e: self._delete_selected_task())
        self.root.bind("<F2>", lambda e: self._start_rename())
        self.root.bind("<Control-c>", lambda e: self._copy_task())
        self.root.bind("<Control-v>", lambda e: self._paste_task())
        self.root.bind("<Control-s>", lambda e: self._save_immediately())
    
    def _refresh_tree_view(self):
        root_tasks = self.data_manager.get_root_tasks()
        expanded_ids = self.data_manager.app_state.expanded_nodes
        
        self.tree_view.load_tasks(root_tasks, expanded_ids)
        
        if self.data_manager.app_state.selected_task_id:
            task = self.data_manager.get_task(self.data_manager.app_state.selected_task_id)
            if task:
                self._on_task_select(task)
        
        self._refresh_timeline()
    
    def _refresh_timeline(self):
        all_tasks = self.data_manager.get_all_tasks()
        self.timeline_widget.load_time_records(all_tasks)
    
    def _on_task_select(self, task: Task):
        self.selected_task = task
        self._load_task_to_form(task)
        self._hide_detail_empty_state()
        
        self.data_manager.update_app_state(selected_task_id=task.id)
    
    def _load_task_to_form(self, task: Task):
        self.title_var.set(task.title)
        self.desc_text.delete(1.0, tk.END)
        self.desc_text.insert(tk.END, task.description)
        self.quadrant_selector.set_quadrant(task.quadrant)
        self.category_var.set(task.category.value)
        self.tag_input.set_tags(task.tags)
        
        if task.due_date:
            self.due_date_var.set(task.due_date.strftime("%Y-%m-%d"))
        else:
            self.due_date_var.set("未设置")
        
        self.status_var.set("已完成" if task.is_completed else "未完成")
    
    def _on_tree_right_click(self, task: Task, event):
        self._show_context_menu(task, event)
    
    def _show_context_menu(self, task: Task, event):
        if self._context_menu:
            self._context_menu.destroy()
        
        self._context_menu = tk.Menu(self.root, tearoff=0, bg="#2A2A4A", fg="#FFFFFF")
        
        self._context_menu.add_command(
            label="新建同级任务",
            command=lambda: self._add_sibling_task(task)
        )
        self._context_menu.add_command(
            label="新建子任务",
            command=lambda: self._add_child_task(task)
        )
        self._context_menu.add_separator()
        self._context_menu.add_command(
            label="重命名",
            command=lambda: self._start_rename()
        )
        self._context_menu.add_command(
            label="删除",
            command=lambda: self._delete_task_by_id(task.id)
        )
        self._context_menu.add_separator()
        self._context_menu.add_command(
            label="复制",
            command=lambda: self._copy_task()
        )
        self._context_menu.add_command(
            label="粘贴",
            command=lambda: self._paste_task()
        )
        
        try:
            self._context_menu.tk_popup(event.x_root, event.y_root)
        finally:
            self._context_menu.grab_release()
    
    def _add_root_task(self):
        new_task = Task(title="新任务")
        self.data_manager.add_task(new_task)
        self._refresh_tree_view()
        self._on_task_select(new_task)
    
    def _add_sibling_task(self, task: Task):
        parent = None
        if task.parent_id:
            parent = self.data_manager.get_task(task.parent_id)
        
        new_task = Task(title="新任务")
        self.data_manager.add_task(new_task, parent)
        self._refresh_tree_view()
        self._on_task_select(new_task)
    
    def _add_child_task(self, task: Task):
        new_task = Task(title="新子任务")
        self.data_manager.add_task(new_task, task)
        self._refresh_tree_view()
        self._on_task_select(new_task)
    
    def _save_task(self):
        if not self.selected_task:
            return
        
        title = self.title_var.get().strip()
        if not title:
            messagebox.showwarning("提示", "标题不能为空！")
            self.title_entry.focus_set()
            return
        
        description = self.desc_text.get(1.0, tk.END).strip()
        quadrant = self.quadrant_selector.get_quadrant() or Quadrant.NORMAL
        category = Category(self.category_var.get())
        tags = self.tag_input.get_tags()
        
        due_date = None
        due_date_str = self.due_date_var.get()
        if due_date_str and due_date_str != "未设置":
            try:
                due_date = datetime.strptime(due_date_str, "%Y-%m-%d")
            except:
                pass
        
        self.selected_task.title = title
        self.selected_task.description = description
        self.selected_task.quadrant = quadrant
        self.selected_task.category = category
        self.selected_task.tags = tags
        self.selected_task.due_date = due_date
        
        self._refresh_tree_view()
        self.data_manager.save_immediately()
        
        messagebox.showinfo("成功", "任务已保存！")
    
    def _delete_task(self):
        if not self.selected_task:
            messagebox.showwarning("提示", "请先选择一个任务！")
            return
        
        self._delete_task_by_id(self.selected_task.id)
    
    def _delete_task_by_id(self, task_id: int):
        task = self.data_manager.get_task(task_id)
        if not task:
            return
        
        if messagebox.askyesno("确认", f"确定要删除任务「{task.title}」吗？\n（所有子任务也将被删除）"):
            self.data_manager.remove_task(task)
            self.selected_task = None
            self._show_detail_empty_state()
            self._refresh_tree_view()
            self.data_manager.save_immediately()
    
    def _delete_selected_task(self):
        if self.selected_task:
            self._delete_task_by_id(self.selected_task.id)
    
    def _start_rename(self):
        if self.selected_task:
            self.title_entry.focus_set()
            self.title_entry.select_range(0, tk.END)
    
    def _copy_task(self):
        if self.selected_task:
            self.copied_task = self.selected_task.deep_copy()
            messagebox.showinfo("复制", f"已复制任务：{self.copied_task.title}")
    
    def _paste_task(self):
        if not self.copied_task:
            messagebox.showwarning("提示", "没有可粘贴的任务！")
            return
        
        new_task = self.copied_task.deep_copy()
        
        if self.selected_task:
            parent = self.data_manager.get_task(self.selected_task.id)
            if parent:
                self.data_manager.add_task(new_task, parent)
        else:
            self.data_manager.add_task(new_task)
        
        self._refresh_tree_view()
        self._on_task_select(new_task)
    
    def _save_immediately(self):
        self.data_manager.save_immediately()
        messagebox.showinfo("保存", "数据已保存！")
    
    def _show_calendar(self):
        if self._calendar_popup:
            self._calendar_popup.destroy()
        
        initial_date = None
        due_date_str = self.due_date_var.get()
        if due_date_str and due_date_str != "未设置":
            try:
                initial_date = datetime.strptime(due_date_str, "%Y-%m-%d")
            except:
                pass
        
        self._calendar_popup = CalendarPopup(
            self.due_date_btn,
            callback=self._on_date_selected,
            initial_date=initial_date
        )
    
    def _on_date_selected(self, date: Optional[datetime]):
        if date:
            self.due_date_var.set(date.strftime("%Y-%m-%d"))
            if self.selected_task:
                self.selected_task.due_date = date
        else:
            self.due_date_var.set("未设置")
            if self.selected_task:
                self.selected_task.due_date = None
    
    def _on_quadrant_change(self, quadrant: Quadrant):
        if self.selected_task:
            self.selected_task.quadrant = quadrant
    
    def _on_category_change(self, event):
        if self.selected_task:
            self.selected_task.category = Category(self.category_var.get())
    
    def _on_tags_change(self, tags: List[str]):
        if self.selected_task:
            self.selected_task.tags = tags
    
    def _on_external_file_change(self):
        self.root.after(0, self._show_external_change_dialog)
    
    def _show_external_change_dialog(self):
        result = messagebox.askyesno(
            "数据变化",
            "检测到数据文件被外部程序修改！\n\n是否刷新数据？（当前未保存的修改将丢失）"
        )
        
        if result:
            self.data_manager.reload_data()
            self._refresh_tree_view()
            self.selected_task = None
            self._show_detail_empty_state()
            messagebox.showinfo("刷新", "数据已刷新！")
    
    def _on_close(self):
        self._save_state()
        self.data_manager.shutdown()
        self.root.destroy()
    
    def run(self):
        self.root.mainloop()
