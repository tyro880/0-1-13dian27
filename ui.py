import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, List, Dict, Any, Callable
from datetime import datetime, timedelta
from calendar import monthrange
from models import Task, TaskTree, Quadrant, Category, TaskStatus, TimeRecord, AppState
from data_manager import DataManager
from copy import deepcopy


COLOR_BG_MAIN = "#1e1e1e"
COLOR_BG_PANEL = "#252526"
COLOR_BG_INPUT = "#3c3c3c"
COLOR_BG_HOVER = "#2a2d2e"
COLOR_BG_SELECTED = "#094771"
COLOR_BORDER = "#555555"
COLOR_TEXT_PRIMARY = "#cccccc"
COLOR_TEXT_SECONDARY = "#858585"
COLOR_BLUE_PRIMARY = "#0e639c"
COLOR_BLUE_HOVER = "#1177bb"
COLOR_RED_PRIMARY = "#c75450"
COLOR_RED_HOVER = "#d16965"
COLOR_YELLOW = "#cca700"
COLOR_GRAY = "#6e6e6e"
COLOR_GREEN = "#4a8f4a"
COLOR_ORANGE = "#ce9178"
COLOR_DRAG_INDICATOR = "#007acc"


def get_category_color(category: Category) -> str:
    colors = {
        Category.WORK: COLOR_BLUE_PRIMARY,
        Category.STUDY: COLOR_GREEN,
        Category.LIFE: COLOR_ORANGE
    }
    return colors.get(category, COLOR_BLUE_PRIMARY)


class ModernButton(tk.Frame):
    def __init__(self, master, text: str = "", command: Optional[Callable] = None, 
                 bg_color: str = COLOR_BLUE_PRIMARY, 
                 hover_color: str = COLOR_BLUE_HOVER,
                 text_color: str = "#ffffff",
                 **kwargs):
        super().__init__(master, **kwargs)
        
        self.command = command
        self.bg_color = bg_color
        self.hover_color = hover_color
        self.text_color = text_color
        self._is_hovered = False
        
        self.configure(bg=bg_color, cursor="hand2")
        
        self.label = tk.Label(
            self,
            text=text,
            bg=bg_color,
            fg=text_color,
            font=("Segoe UI", 9),
            cursor="hand2"
        )
        self.label.pack(padx=12, pady=6)
        
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_click)
        self.label.bind("<Enter>", self._on_enter)
        self.label.bind("<Leave>", self._on_leave)
        self.label.bind("<Button-1>", self._on_click)
    
    def _on_enter(self, event):
        self._is_hovered = True
        self.configure(bg=self.hover_color)
        self.label.configure(bg=self.hover_color)
    
    def _on_leave(self, event):
        self._is_hovered = False
        self.configure(bg=self.bg_color)
        self.label.configure(bg=self.bg_color)
    
    def _on_click(self, event):
        if self.command:
            self.command()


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
        self.configure(bg=COLOR_BG_PANEL)
        self.transient(self.master)
        self.grab_set()
        
        self.geometry(f"+{self.master.winfo_rootx()}+{self.master.winfo_rooty() + self.master.winfo_height()}")
        
        self.overrideredirect(False)
        self.attributes("-topmost", True)
    
    def _create_calendar(self):
        self.header_frame = tk.Frame(self, bg=COLOR_BG_PANEL)
        self.header_frame.pack(fill="x", padx=10, pady=10)
        
        self.prev_btn = tk.Button(
            self.header_frame,
            text="◀",
            command=self._prev_month,
            bg=COLOR_BG_INPUT,
            fg=COLOR_TEXT_PRIMARY,
            font=("Segoe UI", 10),
            relief="flat",
            padx=10,
            cursor="hand2"
        )
        self.prev_btn.pack(side="left")
        
        self.month_year_label = tk.Label(
            self.header_frame,
            text="",
            bg=COLOR_BG_PANEL,
            fg=COLOR_TEXT_PRIMARY,
            font=("Segoe UI", 11, "bold")
        )
        self.month_year_label.pack(side="left", expand=True, padx=20)
        
        self.next_btn = tk.Button(
            self.header_frame,
            text="▶",
            command=self._next_month,
            bg=COLOR_BG_INPUT,
            fg=COLOR_TEXT_PRIMARY,
            font=("Segoe UI", 10),
            relief="flat",
            padx=10,
            cursor="hand2"
        )
        self.next_btn.pack(side="right")
        
        self.days_frame = tk.Frame(self, bg=COLOR_BG_PANEL)
        self.days_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        days = ["日", "一", "二", "三", "四", "五", "六"]
        for i, day in enumerate(days):
            label = tk.Label(
                self.days_frame,
                text=day,
                bg=COLOR_BG_PANEL,
                fg=COLOR_TEXT_SECONDARY,
                font=("Segoe UI", 9),
                width=4,
                pady=5
            )
            label.grid(row=0, column=i, padx=1)
        
        self._update_calendar()
        
        self.button_frame = tk.Frame(self, bg=COLOR_BG_PANEL)
        self.button_frame.pack(fill="x", padx=10, pady=(0, 15))
        
        self.clear_btn = tk.Button(
            self.button_frame,
            text="清除",
            command=self._clear_date,
            bg=COLOR_BG_INPUT,
            fg=COLOR_TEXT_PRIMARY,
            font=("Segoe UI", 9),
            relief="flat",
            padx=15,
            cursor="hand2"
        )
        self.clear_btn.pack(side="left", padx=5)
        
        self.today_btn = tk.Button(
            self.button_frame,
            text="今天",
            command=self._select_today,
            bg=COLOR_BLUE_PRIMARY,
            fg="#ffffff",
            font=("Segoe UI", 9),
            relief="flat",
            padx=15,
            cursor="hand2"
        )
        self.today_btn.pack(side="left", padx=5)
        
        self.cancel_btn = tk.Button(
            self.button_frame,
            text="取消",
            command=self.destroy,
            bg=COLOR_BG_INPUT,
            fg=COLOR_TEXT_PRIMARY,
            font=("Segoe UI", 9),
            relief="flat",
            padx=15,
            cursor="hand2"
        )
        self.cancel_btn.pack(side="right", padx=5)
    
    def _update_calendar(self):
        for widget in self.days_frame.winfo_children():
            grid_info = widget.grid_info()
            if int(grid_info["row"]) > 0:
                widget.destroy()
        
        self.month_year_label.config(
            text=f"{self.current_year}年 {self.current_month}月"
        )
        
        first_day_weekday, num_days = monthrange(self.current_year, self.current_month)
        
        current_row = 1
        current_col = first_day_weekday
        
        today = datetime.now()
        
        for day in range(1, num_days + 1):
            date = datetime(self.current_year, self.current_month, day)
            is_today = (date.date() == today.date())
            is_selected = (self.selected_date and date.date() == self.selected_date.date())
            
            day_frame = tk.Frame(self.days_frame, bg=COLOR_BG_PANEL, width=36, height=36)
            day_frame.grid(row=current_row, column=current_col, padx=2, pady=2)
            day_frame.pack_propagate(False)
            
            if is_selected:
                day_frame.configure(bg=COLOR_BLUE_PRIMARY)
                day_label = tk.Label(
                    day_frame,
                    text=str(day),
                    bg=COLOR_BLUE_PRIMARY,
                    fg="#ffffff",
                    font=("Segoe UI", 9),
                    cursor="hand2"
                )
            elif is_today:
                day_frame.configure(bg=COLOR_RED_PRIMARY)
                day_label = tk.Label(
                    day_frame,
                    text=str(day),
                    bg=COLOR_RED_PRIMARY,
                    fg="#ffffff",
                    font=("Segoe UI", 9, "bold"),
                    cursor="hand2"
                )
            else:
                day_label = tk.Label(
                    day_frame,
                    text=str(day),
                    bg=COLOR_BG_PANEL,
                    fg=COLOR_TEXT_PRIMARY,
                    font=("Segoe UI", 9),
                    cursor="hand2"
                )
            
            day_label.pack(expand=True, fill="both")
            
            day_label.bind("<Button-1>", lambda e, d=date: self._select_date(d))
            day_frame.bind("<Button-1>", lambda e, d=date: self._select_date(d))
            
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
    
    def _select_today(self):
        today = datetime.now()
        self.selected_date = today
        self.callback(today)
        self.destroy()
    
    def _clear_date(self):
        self.callback(None)
        self.destroy()


class TagPill(tk.Frame):
    def __init__(self, master, tag: str, on_remove: Optional[Callable] = None, **kwargs):
        super().__init__(master, **kwargs)
        self.tag = tag
        self.on_remove = on_remove
        
        self.bg_color = "#4a4a4a"
        
        self.configure(bg=self.bg_color)
        
        inner_frame = tk.Frame(self, bg=self.bg_color)
        inner_frame.pack(fill="both", expand=True, padx=8, pady=3)
        
        self.tag_label = tk.Label(
            inner_frame,
            text=tag,
            bg=self.bg_color,
            fg="#ffffff",
            font=("Segoe UI", 9)
        )
        self.tag_label.pack(side="left")
        
        self.remove_btn = tk.Label(
            inner_frame,
            text="×",
            bg=self.bg_color,
            fg="#cccccc",
            font=("Segoe UI", 10, "bold"),
            cursor="hand2"
        )
        self.remove_btn.pack(side="left", padx=(4, 0))
        
        self.remove_btn.bind("<Button-1>", self._on_remove)
        self.tag_label.bind("<Button-1>", self._on_remove)
        self.bind("<Button-1>", self._on_remove)
        
        self.remove_btn.bind("<Enter>", self._on_remove_enter)
        self.remove_btn.bind("<Leave>", self._on_remove_leave)
    
    def _on_remove_enter(self, event):
        self.remove_btn.configure(fg="#ffffff")
    
    def _on_remove_leave(self, event):
        self.remove_btn.configure(fg="#cccccc")
    
    def _on_remove(self, event):
        if self.on_remove:
            self.on_remove(self.tag)


class TagInput(tk.Frame):
    def __init__(self, master, on_change: Optional[Callable] = None, **kwargs):
        super().__init__(master, **kwargs)
        self.on_change = on_change
        self.tags: List[str] = []
        self.tag_widgets: List[TagPill] = []
        self._current_category: Category = Category.WORK
        
        self.configure(bg=COLOR_BG_MAIN)
        
        self.entry_var = tk.StringVar()
        self.entry = tk.Entry(
            self,
            textvariable=self.entry_var,
            bg=COLOR_BG_INPUT,
            fg=COLOR_TEXT_PRIMARY,
            insertbackground=COLOR_TEXT_PRIMARY,
            font=("Segoe UI", 9),
            relief="flat",
            highlightthickness=1,
            highlightbackground=COLOR_BORDER,
            highlightcolor=COLOR_BLUE_PRIMARY
        )
        self.entry.pack(fill="x", pady=(0, 8))
        self.entry.bind("<Return>", self._on_return)
        self.entry.bind("<BackSpace>", self._on_backspace)
        self.entry.bind("<KeyRelease-comma>", self._on_comma)
        self.entry.bind("<FocusIn>", self._on_focus_in)
        self.entry.bind("<FocusOut>", self._on_focus_out)
        
        self._placeholder = "输入标签按回车添加"
        self._show_placeholder = True
        self.entry.insert(0, self._placeholder)
        self.entry.config(fg=COLOR_TEXT_SECONDARY)
        
        self.tags_container = tk.Frame(self, bg=COLOR_BG_MAIN)
        self.tags_container.pack(fill="x")
    
    def _on_focus_in(self, event):
        if self._show_placeholder:
            self.entry.delete(0, tk.END)
            self.entry.config(fg=COLOR_TEXT_PRIMARY)
            self._show_placeholder = False
    
    def _on_focus_out(self, event):
        if not self.entry_var.get().strip():
            self.entry.delete(0, tk.END)
            self.entry.insert(0, self._placeholder)
            self.entry.config(fg=COLOR_TEXT_SECONDARY)
            self._show_placeholder = True
    
    def _on_return(self, event):
        self._add_current_tag()
        return "break"
    
    def _on_comma(self, event):
        self._add_current_tag()
        return "break"
    
    def _add_current_tag(self):
        tag = self.entry_var.get().strip()
        if tag:
            tag = tag.rstrip(",")
            if tag and tag not in self.tags:
                self.add_tag(tag)
        self.entry_var.set("")
        self._show_placeholder = False
    
    def _on_backspace(self, event):
        if not self.entry_var.get() and self.tags:
            self.remove_tag(self.tags[-1])
            return "break"
    
    def _on_tag_remove(self, tag: str):
        self.remove_tag(tag)
    
    def set_current_category(self, category: Category):
        self._current_category = category
    
    def add_tag(self, tag: str):
        if tag and tag not in self.tags:
            self.tags.append(tag)
            tag_widget = TagPill(
                self.tags_container,
                tag,
                on_remove=self._on_tag_remove
            )
            tag_widget.pack(side="left", padx=(0, 6), pady=3)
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


class QuadrantCard(tk.Frame):
    def __init__(self, master, quadrant: Quadrant, name: str, color: str, 
                 on_select: Optional[Callable] = None, **kwargs):
        super().__init__(master, **kwargs)
        
        self.quadrant = quadrant
        self.color = color
        self.on_select = on_select
        self._is_selected = False
        self._is_hovered = False
        
        self.configure(bg=color, cursor="hand2")
        
        self.name_label = tk.Label(
            self,
            text=name,
            bg=color,
            fg="#ffffff",
            font=("Segoe UI", 10, "bold"),
            cursor="hand2"
        )
        self.name_label.pack(expand=True, pady=15, padx=10)
        
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_click)
        self.name_label.bind("<Enter>", self._on_enter)
        self.name_label.bind("<Leave>", self._on_leave)
        self.name_label.bind("<Button-1>", self._on_click)
    
    def _on_enter(self, event):
        self._is_hovered = True
        self._update_appearance()
    
    def _on_leave(self, event):
        self._is_hovered = False
        self._update_appearance()
    
    def _on_click(self, event):
        if self.on_select:
            self.on_select(self.quadrant)
    
    def set_selected(self, selected: bool):
        self._is_selected = selected
        self._update_appearance()
    
    def _update_appearance(self):
        if self._is_selected:
            self.configure(
                bg=self.color,
                highlightbackground="#ffffff",
                highlightthickness=2
            )
            self.name_label.configure(bg=self.color)
        elif self._is_hovered:
            self.configure(
                bg=self.color,
                highlightbackground=COLOR_TEXT_SECONDARY,
                highlightthickness=1
            )
            self.name_label.configure(bg=self.color)
        else:
            self.configure(
                bg=self.color,
                highlightbackground=COLOR_BORDER,
                highlightthickness=0
            )
            self.name_label.configure(bg=self.color)


class QuadrantSelector(tk.Frame):
    def __init__(self, master, on_select: Optional[Callable] = None, **kwargs):
        super().__init__(master, **kwargs)
        self.on_select = on_select
        self.selected_quadrant: Optional[Quadrant] = None
        self.cards: Dict[Quadrant, QuadrantCard] = {}
        
        self.configure(bg=COLOR_BG_MAIN)
        
        self._create_selector()
    
    def _create_selector(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_columnconfigure(2, weight=1)
        self.grid_columnconfigure(3, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        quadrant_configs = [
            (Quadrant.CRITICAL, "重要且紧急", COLOR_RED_PRIMARY),
            (Quadrant.IMPORTANT, "重要不紧急", COLOR_BLUE_PRIMARY),
            (Quadrant.URGENT, "紧急不重要", COLOR_YELLOW),
            (Quadrant.NORMAL, "不紧急不重要", COLOR_GRAY),
        ]
        
        for i, (quadrant, name, color) in enumerate(quadrant_configs):
            card = QuadrantCard(
                self,
                quadrant=quadrant,
                name=name,
                color=color,
                on_select=self._on_card_select
            )
            card.grid(row=0, column=i, padx=4, pady=0, sticky="nsew")
            self.cards[quadrant] = card
    
    def _on_card_select(self, quadrant: Quadrant):
        self.set_quadrant(quadrant)
    
    def set_quadrant(self, quadrant: Quadrant):
        self.selected_quadrant = quadrant
        
        for q, card in self.cards.items():
            card.set_selected(q == quadrant)
        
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
        on_focus_start: Optional[Callable] = None,
        **kwargs
    ):
        super().__init__(master, **kwargs)
        self.on_select = on_select
        self.on_drag_complete = on_drag_complete
        self.on_focus_start = on_focus_start
        
        self.nodes: Dict[int, TreeNode] = {}
        self.root_nodes: List[TreeNode] = []
        self.selected_node: Optional[TreeNode] = None
        self.expanded_node_ids: List[int] = []
        
        self._drag_source: Optional[TreeNode] = None
        self._drag_target: Optional[TreeNode] = None
        self._is_ctrl_drag: bool = False
        self._drag_indicator: Optional[tk.Frame] = None
        self._is_dragging: bool = False
        self._drag_start_x: int = 0
        self._drag_start_y: int = 0
        
        self._setup_ui()
        self._bind_events()
    
    def _setup_ui(self):
        self.configure(bg=COLOR_BG_MAIN)
        
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        self.canvas = tk.Canvas(
            self,
            bg=COLOR_BG_MAIN,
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
        
        self.inner_frame = tk.Frame(self.canvas, bg=COLOR_BG_MAIN)
        self.canvas_window = self.canvas.create_window(
            (0, 0),
            window=self.inner_frame,
            anchor="nw"
        )
        
        self.inner_frame.bind("<Configure>", self._on_inner_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)
        
        self._drag_indicator = tk.Frame(
            self.inner_frame,
            bg=COLOR_DRAG_INDICATOR,
            height=2
        )
    
    def _bind_events(self):
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        self.canvas.bind("<Motion>", self._on_mouse_motion)
        self.canvas.bind("<ButtonRelease-1>", self._on_drag_end)
        
        self.inner_frame.bind("<Button-1>", self._on_background_click)
    
    def _on_background_click(self, event):
        if self.selected_node and self.selected_node.widget:
            self._set_widget_bg(self.selected_node.widget, COLOR_BG_MAIN)
        self.selected_node = None
        if self.on_select:
            self.on_select(None)
    
    def _on_inner_configure(self, event):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
    
    def _on_canvas_configure(self, event):
        self.canvas.itemconfig(self.canvas_window, width=event.width)
    
    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")
    
    def _on_mouse_motion(self, event):
        if not self._is_dragging or not self._drag_source:
            return
        
        x = self.canvas.canvasx(event.x)
        y = self.canvas.canvasy(event.y)
        
        target_node = self._get_node_at_position(y)
        if target_node and target_node != self._drag_source:
            self._drag_target = target_node
            self._update_drag_indicator(target_node)
    
    def _get_node_at_position(self, y: int) -> Optional[TreeNode]:
        all_nodes = self._get_flat_node_list()
        for node in all_nodes:
            if node.widget and node.widget.winfo_ismapped():
                widget_y = node.widget.winfo_y()
                widget_height = node.widget.winfo_height()
                if widget_y <= y <= widget_y + widget_height:
                    return node
        return None
    
    def _get_flat_node_list(self) -> List[TreeNode]:
        nodes = []
        def traverse(node_list: List[TreeNode]):
            for node in node_list:
                nodes.append(node)
                if node.is_expanded:
                    traverse(node.children)
        traverse(self.root_nodes)
        return nodes
    
    def _update_drag_indicator(self, target_node: TreeNode):
        if not target_node.widget:
            return
        
        self._drag_indicator.pack_forget()
        
        for widget in self.inner_frame.winfo_children():
            if hasattr(widget, 'configure') and widget != self._drag_indicator:
                widget.configure(highlightbackground=COLOR_BG_MAIN, highlightthickness=0)
        
        target_widget = target_node.widget
        
        if self._is_ctrl_drag:
            self._drag_indicator.configure(bg=COLOR_BLUE_PRIMARY)
            target_widget.configure(highlightbackground=COLOR_BLUE_PRIMARY, highlightthickness=2)
        else:
            self._drag_indicator.configure(bg=COLOR_DRAG_INDICATOR)
            self._drag_indicator.pack(
                in_=target_widget.master,
                before=target_widget,
                fill="x",
                pady=0
            )
    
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
            if widget != self._drag_indicator:
                widget.destroy()
        
        for node in self.root_nodes:
            self._render_node(node)
        
        self.inner_frame.update_idletasks()
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
    
    def _render_node(self, node: TreeNode):
        widget = self._create_node_widget(node)
        widget.pack(fill="x")
        node.widget = widget
        
        if node.is_expanded and node.children:
            for child in node.children:
                self._render_node(child)
    
    def _create_node_widget(self, node: TreeNode) -> tk.Frame:
        task = node.task
        depth = node.depth
        is_parent = task.has_children
        
        widget = tk.Frame(self.inner_frame, bg=COLOR_BG_MAIN)
        widget._node = node
        widget._is_hovered = False
        widget._is_selected = False
        
        widget.grid_columnconfigure(1, weight=1)
        
        indent = depth * 20 + 10
        
        left_frame = tk.Frame(widget, bg=COLOR_BG_MAIN, width=indent)
        left_frame.grid(row=0, column=0, sticky="w")
        left_frame.pack_propagate(False)
        
        if is_parent:
            expand_icon = "▼" if node.is_expanded else "▶"
            expand_btn = tk.Label(
                left_frame,
                text=expand_icon,
                bg=COLOR_BG_MAIN,
                fg=COLOR_TEXT_SECONDARY,
                font=("Segoe UI", 8),
                cursor="hand2"
            )
            expand_btn.pack(side="left", padx=(indent - 18, 0))
            expand_btn.bind("<Button-1>", lambda e, n=node: self._toggle_expand(n))
        else:
            spacer = tk.Frame(left_frame, bg=COLOR_BG_MAIN, width=indent - 10)
            spacer.pack(side="left")
        
        content_frame = tk.Frame(widget, bg=COLOR_BG_MAIN)
        content_frame.grid(row=0, column=1, sticky="ew", padx=(0, 5), pady=6)
        
        checkbox_var = tk.BooleanVar(value=task.is_completed)
        checkbox = tk.Checkbutton(
            content_frame,
            variable=checkbox_var,
            bg=COLOR_BG_MAIN,
            activebackground=COLOR_BG_MAIN,
            selectcolor=COLOR_BG_INPUT,
            fg=COLOR_TEXT_PRIMARY,
            command=lambda: self._on_checkbox_change(node)
        )
        checkbox.pack(side="left", padx=(0, 8))
        
        title_frame = tk.Frame(content_frame, bg=COLOR_BG_MAIN)
        title_frame.pack(side="left", fill="x", expand=True)
        
        font_weight = "bold" if is_parent else "normal"
        
        is_completed = task.status == TaskStatus.COMPLETED
        is_in_progress = task.status == TaskStatus.IN_PROGRESS
        
        if is_completed:
            text_color = COLOR_TEXT_SECONDARY
        elif is_in_progress:
            text_color = COLOR_BLUE_PRIMARY
        else:
            text_color = COLOR_TEXT_PRIMARY
        
        title_text = task.title
        if is_completed:
            title_text = f"✓ {task.title}"
        elif is_in_progress:
            title_text = f"● {task.title}"
        
        title_label = tk.Label(
            title_frame,
            text=title_text,
            bg=COLOR_BG_MAIN,
            fg=text_color,
            font=("Segoe UI", 10, font_weight),
            anchor="w"
        )
        title_label.pack(fill="x")
        
        if is_completed:
            title_label.configure(fg=COLOR_TEXT_SECONDARY)
        
        if is_parent:
            progress = task.completion_progress
            progress_container = tk.Frame(title_frame, bg=COLOR_BG_INPUT, height=3)
            progress_container.pack(fill="x", pady=(3, 0))
            
            progress_width = int(progress * 100)
            progress_fill = tk.Frame(
                progress_container,
                bg=COLOR_BLUE_PRIMARY,
                height=3,
                width=progress_width
            )
            progress_fill.pack(side="left")
            
            progress_label = tk.Label(
                title_frame,
                text=f"{task.completion_percent}",
                bg=COLOR_BG_MAIN,
                fg=COLOR_TEXT_SECONDARY,
                font=("Segoe UI", 8)
            )
            progress_label.pack(fill="x")
        
        meta_frame = tk.Frame(content_frame, bg=COLOR_BG_MAIN)
        meta_frame.pack(side="right")
        
        focus_btn = tk.Label(
            meta_frame,
            text="▶️",
            bg=COLOR_BG_MAIN,
            fg=COLOR_TEXT_PRIMARY,
            font=("Segoe UI", 9),
            cursor="hand2"
        )
        focus_btn.pack(side="left", padx=2)
        focus_btn.bind("<Button-1>", lambda e, n=node: self._on_focus_click(node))
        
        quadrant_color = task.quadrant.color
        quadrant_indicator = tk.Frame(
            meta_frame,
            bg=quadrant_color,
            width=8,
            height=8
        )
        quadrant_indicator.pack(side="left", padx=4)
        
        widgets_to_bind = [
            widget, content_frame, title_frame, title_label,
            meta_frame, quadrant_indicator
        ]
        
        for w in widgets_to_bind:
            w.bind("<Button-1>", lambda e, n=node: self._on_node_click(n, e))
            w.bind("<Button-3>", lambda e, n=node: self._on_node_right_click(n, e))
            w.bind("<Enter>", lambda e, n=node: self._on_node_enter(n))
            w.bind("<Leave>", lambda e, n=node: self._on_node_leave(n))
            w.bind("<B1-Motion>", lambda e, n=node: self._on_drag_start(n, e))
        
        return widget
    
    def _on_focus_click(self, node: TreeNode):
        if self.on_focus_start:
            self.on_focus_start(node.task)
    
    def _on_node_enter(self, node: TreeNode):
        if node.widget:
            self._set_widget_bg(node.widget, COLOR_BG_HOVER)
    
    def _on_node_leave(self, node: TreeNode):
        if node.widget and node != self.selected_node:
            self._set_widget_bg(node.widget, COLOR_BG_MAIN)
    
    def _set_widget_bg(self, widget: tk.Frame, bg_color: str):
        widget.configure(bg=bg_color)
        for child in widget.winfo_children():
            if hasattr(child, 'configure'):
                try:
                    child.configure(bg=bg_color)
                    for subchild in child.winfo_children():
                        if hasattr(subchild, 'configure'):
                            subchild.configure(bg=bg_color)
                except:
                    pass
    
    def _toggle_expand(self, node: TreeNode):
        node.is_expanded = not node.is_expanded
        
        if node.is_expanded and node.task.id not in self.expanded_node_ids:
            self.expanded_node_ids.append(node.task.id)
        elif not node.is_expanded and node.task.id in self.expanded_node_ids:
            self.expanded_node_ids.remove(node.task.id)
        
        self._render()
    
    def _on_checkbox_change(self, node: TreeNode):
        task = node.task
        if task.is_completed:
            task.mark_incomplete()
        else:
            task.mark_complete()
        
        self._render()
        
        if self.on_select:
            self.on_select(task)
    
    def _on_node_click(self, node: TreeNode, event):
        self._select_node(node)
    
    def _on_node_right_click(self, node: TreeNode, event):
        self._select_node(node)
        if hasattr(self, 'on_right_click'):
            self.on_right_click(node.task, event)
    
    def _select_node(self, node: TreeNode):
        if self.selected_node and self.selected_node.widget:
            self._set_widget_bg(self.selected_node.widget, COLOR_BG_MAIN)
        
        self.selected_node = node
        
        if node.widget:
            self._set_widget_bg(node.widget, COLOR_BG_SELECTED)
        
        if self.on_select:
            self.on_select(node.task)
    
    def _on_drag_start(self, node: TreeNode, event):
        if self._drag_source and node.task.id == self._drag_source.task.id:
            return
        
        self._drag_source = node
        self._is_ctrl_drag = (event.state & 0x4) != 0
        self._is_dragging = True
        
        self.canvas.config(cursor="hand2")
    
    def _on_drag_end(self, event):
        if self._is_dragging and self._drag_source and self._drag_target:
            if self._drag_source != self._drag_target:
                if self.on_drag_complete:
                    self.on_drag_complete(
                        self._drag_source.task,
                        self._drag_target.task,
                        self._is_ctrl_drag
                    )
        
        self._drag_source = None
        self._drag_target = None
        self._is_ctrl_drag = False
        self._is_dragging = False
        self.canvas.config(cursor="")
        
        self._drag_indicator.pack_forget()
        
        for widget in self.inner_frame.winfo_children():
            if hasattr(widget, 'configure'):
                widget.configure(highlightthickness=0)
    
    def get_selected_task(self) -> Optional[Task]:
        if self.selected_node:
            return self.selected_node.task
        return None
    
    def get_expanded_node_ids(self) -> List[int]:
        return self.expanded_node_ids.copy()
    
    def get_all_nodes_flat(self) -> List[TreeNode]:
        return self._get_flat_node_list()
    
    def select_next_node(self):
        nodes = self._get_flat_node_list()
        if not nodes:
            return
        
        if self.selected_node:
            try:
                current_index = nodes.index(self.selected_node)
                if current_index < len(nodes) - 1:
                    self._select_node(nodes[current_index + 1])
            except ValueError:
                self._select_node(nodes[0])
        else:
            self._select_node(nodes[0])
    
    def select_prev_node(self):
        nodes = self._get_flat_node_list()
        if not nodes:
            return
        
        if self.selected_node:
            try:
                current_index = nodes.index(self.selected_node)
                if current_index > 0:
                    self._select_node(nodes[current_index - 1])
            except ValueError:
                self._select_node(nodes[0])
        else:
            self._select_node(nodes[0])
    
    def expand_selected(self):
        if self.selected_node and self.selected_node.task.has_children:
            self._toggle_expand(self.selected_node)
    
    def collapse_selected(self):
        if self.selected_node and self.selected_node.is_expanded:
            self._toggle_expand(self.selected_node)
    
    def refresh(self):
        self._render()


class TimelineWidget(tk.Frame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.configure(bg=COLOR_BG_PANEL)
        
        self._setup_ui()
    
    def _setup_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        self.header_frame = tk.Frame(self, bg=COLOR_BG_INPUT, padx=12, pady=10)
        self.header_frame.grid(row=0, column=0, sticky="ew")
        
        self.title_label = tk.Label(
            self.header_frame,
            text="今日时间轴",
            bg=COLOR_BG_INPUT,
            fg=COLOR_TEXT_PRIMARY,
            font=("Segoe UI", 11, "bold")
        )
        self.title_label.pack(side="left")
        
        today = datetime.now().strftime("%Y年%m月%d日")
        self.date_label = tk.Label(
            self.header_frame,
            text=today,
            bg=COLOR_BG_INPUT,
            fg=COLOR_TEXT_SECONDARY,
            font=("Segoe UI", 9)
        )
        self.date_label.pack(side="right")
        
        self.content_frame = tk.Frame(self, bg=COLOR_BG_PANEL)
        self.content_frame.grid(row=1, column=0, sticky="nsew")
        
        self._show_empty_state()
    
    def _show_empty_state(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        empty_frame = tk.Frame(self.content_frame, bg=COLOR_BG_PANEL)
        empty_frame.pack(expand=True)
        
        icon_label = tk.Label(
            empty_frame,
            text="⏱",
            bg=COLOR_BG_PANEL,
            fg=COLOR_TEXT_SECONDARY,
            font=("Segoe UI", 36)
        )
        icon_label.pack(pady=(0, 10))
        
        hint_label = tk.Label(
            empty_frame,
            text="今天还没有专注记录",
            bg=COLOR_BG_PANEL,
            fg=COLOR_TEXT_SECONDARY,
            font=("Segoe UI", 10)
        )
        hint_label.pack()
        
        sub_hint_label = tk.Label(
            empty_frame,
            text="点击任务开始计时吧",
            bg=COLOR_BG_PANEL,
            fg=COLOR_TEXT_SECONDARY,
            font=("Segoe UI", 9)
        )
        sub_hint_label.pack(pady=(5, 0))
    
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
            bg=COLOR_BG_PANEL,
            highlightthickness=0
        )
        scrollbar = ttk.Scrollbar(
            self.content_frame,
            orient="vertical",
            command=canvas.yview
        )
        scrollable_frame = tk.Frame(canvas, bg=COLOR_BG_PANEL)
        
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
            
            record_frame = tk.Frame(scrollable_frame, bg=COLOR_BG_MAIN, padx=12, pady=10)
            record_frame.pack(fill="x", pady=1, padx=8)
            
            title_label = tk.Label(
                record_frame,
                text=task.title,
                bg=COLOR_BG_MAIN,
                fg=COLOR_TEXT_PRIMARY,
                font=("Segoe UI", 10, "bold")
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
                bg=COLOR_BG_MAIN,
                fg=COLOR_TEXT_SECONDARY,
                font=("Segoe UI", 9)
            )
            time_label.pack(anchor="w", pady=(3, 0))
            
            duration_label = tk.Label(
                record_frame,
                text=f"持续: {record.duration_str}",
                bg=COLOR_BG_MAIN,
                fg=COLOR_BLUE_PRIMARY,
                font=("Segoe UI", 9)
            )
            duration_label.pack(anchor="w", pady=(3, 0))
        
        total_frame = tk.Frame(self, bg=COLOR_BG_INPUT, padx=12, pady=10)
        total_frame.grid(row=2, column=0, sticky="ew")
        
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        total_time_str = f"{hours}小时{minutes}分钟" if hours > 0 else f"{minutes}分钟"
        
        total_label = tk.Label(
            total_frame,
            text=f"今日总计: {total_time_str}",
            bg=COLOR_BG_INPUT,
            fg=COLOR_BLUE_PRIMARY,
            font=("Segoe UI", 10, "bold")
        )
        total_label.pack(side="right")


class FocusTimerBar(tk.Frame):
    def __init__(self, master, task: Task, on_pause: Optional[Callable] = None, 
                 on_stop: Optional[Callable] = None, **kwargs):
        super().__init__(master, **kwargs)
        
        self.task = task
        self.on_pause = on_pause
        self.on_stop = on_stop
        self._is_paused = False
        self._start_time = datetime.now()
        self._elapsed_seconds = 0
        self._update_job: Optional[str] = None
        
        self.configure(bg=COLOR_BLUE_PRIMARY)
        
        self._create_ui()
        self._start_timer()
    
    def _create_ui(self):
        self.info_label = tk.Label(
            self,
            text=f"当前专注: {self.task.title}",
            bg=COLOR_BLUE_PRIMARY,
            fg="#ffffff",
            font=("Segoe UI", 9)
        )
        self.info_label.pack(side="left", padx=10)
        
        self.time_label = tk.Label(
            self,
            text="00:00:00",
            bg=COLOR_BLUE_PRIMARY,
            fg="#ffffff",
            font=("Segoe UI", 10, "bold")
        )
        self.time_label.pack(side="left", padx=10)
        
        self.pause_btn = tk.Label(
            self,
            text="⏸️ 暂停",
            bg=COLOR_BLUE_PRIMARY,
            fg="#ffffff",
            font=("Segoe UI", 9),
            cursor="hand2"
        )
        self.pause_btn.pack(side="left", padx=5)
        self.pause_btn.bind("<Button-1>", self._on_pause_click)
        
        self.stop_btn = tk.Label(
            self,
            text="⏹️ 停止",
            bg=COLOR_BLUE_PRIMARY,
            fg="#ffffff",
            font=("Segoe UI", 9),
            cursor="hand2"
        )
        self.stop_btn.pack(side="left", padx=5)
        self.stop_btn.bind("<Button-1>", self._on_stop_click)
    
    def _start_timer(self):
        self._update_time()
    
    def _update_time(self):
        if not self._is_paused:
            self._elapsed_seconds += 1
        
        hours = self._elapsed_seconds // 3600
        minutes = (self._elapsed_seconds % 3600) // 60
        seconds = self._elapsed_seconds % 60
        
        self.time_label.config(
            text=f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        )
        
        self._update_job = self.after(1000, self._update_time)
    
    def _on_pause_click(self, event):
        self._is_paused = not self._is_paused
        if self._is_paused:
            self.pause_btn.config(text="▶️ 继续")
        else:
            self.pause_btn.config(text="⏸️ 暂停")
        
        if self.on_pause:
            self.on_pause(self._is_paused)
    
    def _on_stop_click(self, event):
        if self._update_job:
            self.after_cancel(self._update_job)
        
        time_record = TimeRecord(
            start_time=self._start_time,
            end_time=datetime.now()
        )
        
        if self.on_stop:
            self.on_stop(time_record)
        
        self.destroy()
    
    def get_elapsed_seconds(self) -> int:
        return self._elapsed_seconds
    
    def is_paused(self) -> bool:
        return self._is_paused


class TaskManagerApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.data_manager = DataManager()
        
        self.selected_task: Optional[Task] = None
        self.copied_task: Optional[Task] = None
        
        self._context_menu: Optional[tk.Menu] = None
        self._calendar_popup: Optional[CalendarPopup] = None
        self._focus_timer_bar: Optional[FocusTimerBar] = None
        self._current_focus_task: Optional[Task] = None
        
        self._setup_window()
        self._setup_styles()
        self._create_ui()
        self._restore_state()
        self._setup_callbacks()
        
        self.data_manager.start_auto_save(interval=30)
        self.data_manager.start_file_watcher(self._on_external_file_change)
        
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
    
    def _setup_window(self):
        self.root.title("高级任务管理器")
        self.root.configure(bg=COLOR_BG_MAIN)
        
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_rowconfigure(0, weight=1)
    
    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        
        style.configure(
            "Treeview",
            background=COLOR_BG_MAIN,
            foreground=COLOR_TEXT_PRIMARY,
            fieldbackground=COLOR_BG_MAIN,
            borderwidth=0
        )
        
        style.configure(
            "Treeview.Heading",
            background=COLOR_BG_INPUT,
            foreground=COLOR_TEXT_PRIMARY,
            relief="flat"
        )
        
        style.configure(
            "Vertical.TScrollbar",
            background=COLOR_BG_INPUT,
            troughcolor=COLOR_BG_MAIN,
            bordercolor=COLOR_BG_INPUT,
            arrowcolor=COLOR_TEXT_SECONDARY,
            width=12
        )
        
        style.map(
            "Vertical.TScrollbar",
            background=[("active", COLOR_BORDER)]
        )
    
    def _restore_state(self):
        state = self.data_manager.app_state
        
        try:
            self.root.geometry(
                f"{state.window_width}x{state.window_height}+{state.window_x}+{state.window_y}"
            )
        except:
            pass
    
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
        self.main_frame = tk.Frame(self.root, bg=COLOR_BG_MAIN, padx=10, pady=10)
        self.main_frame.grid(row=0, column=0, sticky="nsew")
        
        self.main_frame.grid_columnconfigure(0, weight=3)
        self.main_frame.grid_columnconfigure(1, weight=4)
        self.main_frame.grid_columnconfigure(2, weight=3)
        self.main_frame.grid_rowconfigure(1, weight=1)
        
        self._create_task_tree_panel()
        self._create_task_detail_panel()
        self._create_timeline_panel()
        
        self._refresh_tree_view()
    
    def _create_task_tree_panel(self):
        self.tree_header = tk.Frame(self.main_frame, bg=COLOR_BG_PANEL, padx=12, pady=10)
        self.tree_header.grid(row=0, column=0, sticky="ew", padx=(0, 5), pady=(0, 5))
        
        self.tree_title = tk.Label(
            self.tree_header,
            text="任务树",
            bg=COLOR_BG_PANEL,
            fg=COLOR_TEXT_PRIMARY,
            font=("Segoe UI", 11, "bold")
        )
        self.tree_title.pack(side="left")
        
        self.toolbar_frame = tk.Frame(self.tree_header, bg=COLOR_BG_PANEL)
        self.toolbar_frame.pack(side="right")
        
        self.add_root_btn = tk.Button(
            self.toolbar_frame,
            text="➕ 新建",
            command=self._add_root_task,
            bg=COLOR_BLUE_PRIMARY,
            fg="#ffffff",
            font=("Segoe UI", 9),
            relief="flat",
            padx=12,
            pady=4,
            cursor="hand2"
        )
        self.add_root_btn.pack(side="left", padx=2)
        
        self.tree_container = tk.Frame(self.main_frame, bg=COLOR_BG_PANEL)
        self.tree_container.grid(row=1, column=0, sticky="nsew", padx=(0, 5))
        
        self.tree_view = TreeView(
            self.tree_container,
            on_select=self._on_task_select,
            on_drag_complete=self._on_drag_complete,
            on_focus_start=self._on_focus_start
        )
        self.tree_view.pack(fill="both", expand=True)
        self.tree_view.on_right_click = self._on_tree_right_click
    
    def _on_drag_complete(self, source_task: Task, target_task: Task, is_ctrl_drag: bool):
        if source_task.id == target_task.id:
            return
        
        source_descendants = source_task.get_all_descendants()
        if any(d.id == target_task.id for d in source_descendants):
            return
        
        if is_ctrl_drag:
            self.data_manager.remove_task(source_task)
            self.data_manager.add_task(source_task, target_task)
        else:
            if target_task.parent_id:
                target_parent = self.data_manager.get_task(target_task.parent_id)
                if target_parent:
                    self.data_manager.move_task(source_task, target_parent, target_task.order)
            else:
                self.data_manager.move_task(source_task, None, target_task.order)
        
        self._refresh_tree_view()
    
    def _on_focus_start(self, task: Task):
        if self._focus_timer_bar:
            self._focus_timer_bar.destroy()
        
        self._current_focus_task = task
        
        self._focus_timer_bar = FocusTimerBar(
            self.root,
            task=task,
            on_pause=self._on_focus_pause,
            on_stop=self._on_focus_stop
        )
        self._focus_timer_bar.pack(fill="x", side="top")
    
    def _on_focus_pause(self, is_paused: bool):
        pass
    
    def _on_focus_stop(self, time_record: TimeRecord):
        if self._current_focus_task:
            self._current_focus_task.add_time_record(time_record)
            self.data_manager.save_immediately()
            self._refresh_timeline()
        
        self._current_focus_task = None
        self._focus_timer_bar = None
    
    def _create_task_detail_panel(self):
        self.detail_header = tk.Frame(self.main_frame, bg=COLOR_BG_PANEL, padx=12, pady=10)
        self.detail_header.grid(row=0, column=1, sticky="ew", padx=(0, 5), pady=(0, 5))
        
        self.detail_title = tk.Label(
            self.detail_header,
            text="任务详情",
            bg=COLOR_BG_PANEL,
            fg=COLOR_TEXT_PRIMARY,
            font=("Segoe UI", 11, "bold")
        )
        self.detail_title.pack(side="left")
        
        self.detail_close_btn = tk.Label(
            self.detail_header,
            text="✕",
            bg=COLOR_BG_PANEL,
            fg="#cccccc",
            font=("Segoe UI", 12, "bold"),
            cursor="hand2"
        )
        self.detail_close_btn.pack(side="right")
        self.detail_close_btn.bind("<Button-1>", self._close_detail_panel)
        self.detail_close_btn.bind("<Enter>", lambda e: self.detail_close_btn.configure(fg="#ffffff"))
        self.detail_close_btn.bind("<Leave>", lambda e: self.detail_close_btn.configure(fg="#cccccc"))
        
        self.detail_container = tk.Frame(self.main_frame, bg=COLOR_BG_PANEL)
        self.detail_container.grid(row=1, column=1, sticky="nsew", padx=(0, 5))
        
        self._create_detail_form()
        self._show_detail_empty_state()
    
    def _create_detail_form(self):
        self.detail_form = tk.Frame(self.detail_container, bg=COLOR_BG_MAIN, padx=16, pady=16)
        
        self.detail_form.grid_columnconfigure(1, weight=1)
        
        row = 0
        
        self.title_label = tk.Label(
            self.detail_form,
            text="标题 *",
            bg=COLOR_BG_MAIN,
            fg=COLOR_TEXT_PRIMARY,
            font=("Segoe UI", 9)
        )
        self.title_label.grid(row=row, column=0, sticky="w", pady=(0, 5))
        
        self.title_var = tk.StringVar()
        self.title_entry = tk.Entry(
            self.detail_form,
            textvariable=self.title_var,
            bg=COLOR_BG_INPUT,
            fg=COLOR_TEXT_PRIMARY,
            insertbackground=COLOR_TEXT_PRIMARY,
            font=("Segoe UI", 10),
            relief="flat",
            highlightthickness=1,
            highlightbackground=COLOR_BORDER,
            highlightcolor=COLOR_BLUE_PRIMARY
        )
        self.title_entry.grid(row=row, column=1, sticky="ew", pady=(0, 5))
        row += 1
        
        self.desc_label = tk.Label(
            self.detail_form,
            text="描述",
            bg=COLOR_BG_MAIN,
            fg=COLOR_TEXT_PRIMARY,
            font=("Segoe UI", 9)
        )
        self.desc_label.grid(row=row, column=0, sticky="nw", pady=(15, 5))
        
        self.desc_text = tk.Text(
            self.detail_form,
            bg=COLOR_BG_INPUT,
            fg=COLOR_TEXT_PRIMARY,
            insertbackground=COLOR_TEXT_PRIMARY,
            font=("Segoe UI", 9),
            relief="flat",
            highlightthickness=1,
            highlightbackground=COLOR_BORDER,
            highlightcolor=COLOR_BLUE_PRIMARY,
            height=4,
            wrap="word"
        )
        self.desc_text.grid(row=row, column=1, sticky="ew", pady=(15, 5))
        row += 1
        
        self.quadrant_label = tk.Label(
            self.detail_form,
            text="四象限",
            bg=COLOR_BG_MAIN,
            fg=COLOR_TEXT_PRIMARY,
            font=("Segoe UI", 9)
        )
        self.quadrant_label.grid(row=row, column=0, sticky="nw", pady=(15, 5))
        
        self.quadrant_selector = QuadrantSelector(
            self.detail_form,
            on_select=self._on_quadrant_change
        )
        self.quadrant_selector.grid(row=row, column=1, sticky="ew", pady=(15, 5))
        row += 1
        
        self.category_label = tk.Label(
            self.detail_form,
            text="分类",
            bg=COLOR_BG_MAIN,
            fg=COLOR_TEXT_PRIMARY,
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
            bg=COLOR_BG_MAIN,
            fg=COLOR_TEXT_PRIMARY,
            font=("Segoe UI", 9)
        )
        self.due_date_label.grid(row=row, column=0, sticky="w", pady=(15, 5))
        
        self.due_date_frame = tk.Frame(self.detail_form, bg=COLOR_BG_MAIN)
        self.due_date_frame.grid(row=row, column=1, sticky="w", pady=(15, 5))
        
        self.due_date_var = tk.StringVar(value="未设置")
        self.due_date_entry = tk.Entry(
            self.due_date_frame,
            textvariable=self.due_date_var,
            bg=COLOR_BG_INPUT,
            fg=COLOR_TEXT_PRIMARY,
            font=("Segoe UI", 9),
            relief="flat",
            highlightthickness=1,
            highlightbackground=COLOR_BORDER,
            highlightcolor=COLOR_BLUE_PRIMARY,
            width=12,
            state="readonly",
            readonlybackground=COLOR_BG_INPUT
        )
        self.due_date_entry.pack(side="left")
        
        self.due_date_btn = tk.Button(
            self.due_date_frame,
            text="📅",
            command=self._show_calendar,
            bg=COLOR_BG_INPUT,
            fg=COLOR_TEXT_PRIMARY,
            font=("Segoe UI", 9),
            relief="flat",
            padx=8,
            pady=1,
            cursor="hand2"
        )
        self.due_date_btn.pack(side="left", padx=(4, 0))
        row += 1
        
        self.tags_label = tk.Label(
            self.detail_form,
            text="标签",
            bg=COLOR_BG_MAIN,
            fg=COLOR_TEXT_PRIMARY,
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
            bg=COLOR_BG_MAIN,
            fg=COLOR_TEXT_PRIMARY,
            font=("Segoe UI", 9)
        )
        self.status_label.grid(row=row, column=0, sticky="w", pady=(15, 5))
        
        self.status_var = tk.StringVar(value="未完成")
        self.status_combo = ttk.Combobox(
            self.detail_form,
            textvariable=self.status_var,
            values=[s.value for s in TaskStatus],
            state="readonly",
            width=15
        )
        self.status_combo.grid(row=row, column=1, sticky="w", pady=(15, 5))
        self.status_combo.bind("<<ComboboxSelected>>", self._on_status_change)
        row += 1
        
        self.button_frame = tk.Frame(self.detail_form, bg=COLOR_BG_MAIN)
        self.button_frame.grid(row=row, column=0, columnspan=2, sticky="ew", pady=(20, 0))
        
        self.save_btn = ModernButton(
            self.button_frame,
            text="保存",
            command=self._save_task,
            bg_color=COLOR_BLUE_PRIMARY,
            hover_color=COLOR_BLUE_HOVER
        )
        self.save_btn.pack(side="left", padx=(0, 10))
        
        self.delete_btn = ModernButton(
            self.button_frame,
            text="删除",
            command=self._delete_task,
            bg_color=COLOR_RED_PRIMARY,
            hover_color=COLOR_RED_HOVER
        )
        self.delete_btn.pack(side="left")
    
    def _show_detail_empty_state(self):
        self.detail_form.pack_forget()
        
        if not hasattr(self, 'detail_empty_state'):
            self.detail_empty_state = tk.Frame(self.detail_container, bg=COLOR_BG_MAIN)
            
            icon_label = tk.Label(
                self.detail_empty_state,
                text="📋",
                bg=COLOR_BG_MAIN,
                fg=COLOR_TEXT_SECONDARY,
                font=("Segoe UI", 48)
            )
            icon_label.pack(pady=(0, 15))
            
            empty_label = tk.Label(
                self.detail_empty_state,
                text="选择一个任务查看详情",
                bg=COLOR_BG_MAIN,
                fg=COLOR_TEXT_SECONDARY,
                font=("Segoe UI", 11)
            )
            empty_label.pack()
            
            sub_label = tk.Label(
                self.detail_empty_state,
                text="或点击左侧「新建」创建任务",
                bg=COLOR_BG_MAIN,
                fg=COLOR_TEXT_SECONDARY,
                font=("Segoe UI", 9)
            )
            sub_label.pack(pady=(5, 0))
        
        self.detail_empty_state.pack(fill="both", expand=True)
    
    def _hide_detail_empty_state(self):
        if hasattr(self, 'detail_empty_state'):
            self.detail_empty_state.pack_forget()
        self.detail_form.pack(fill="both", expand=True)
    
    def _create_timeline_panel(self):
        self.timeline_container = tk.Frame(self.main_frame, bg=COLOR_BG_PANEL)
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
        self.root.bind("<Control-Shift-v>", lambda e: self._paste_task_as_child())
        self.root.bind("<Down>", lambda e: self._select_next_task())
        self.root.bind("<Up>", lambda e: self._select_prev_task())
        self.root.bind("<Right>", lambda e: self._expand_selected())
        self.root.bind("<Left>", lambda e: self._collapse_selected())
        self.root.bind("<Control-s>", lambda e: self._save_immediately())
    
    def _select_next_task(self):
        self.tree_view.select_next_node()
        return "break"
    
    def _select_prev_task(self):
        self.tree_view.select_prev_node()
        return "break"
    
    def _expand_selected(self):
        self.tree_view.expand_selected()
        return "break"
    
    def _collapse_selected(self):
        self.tree_view.collapse_selected()
        return "break"
    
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
        
        if task:
            self.tag_input.set_current_category(task.category)
        
        self.data_manager.update_app_state(selected_task_id=task.id if task else None)
    
    def _load_task_to_form(self, task: Task):
        if not task:
            return
        
        self.title_var.set(task.title)
        self.desc_text.delete(1.0, tk.END)
        self.desc_text.insert(tk.END, task.description)
        self.quadrant_selector.set_quadrant(task.quadrant)
        self.category_var.set(task.category.value)
        self.tag_input.set_current_category(task.category)
        self.tag_input.set_tags(task.tags)
        
        if task.due_date:
            self.due_date_var.set(task.due_date.strftime("%Y-%m-%d"))
        else:
            self.due_date_var.set("未设置")
        
        self.status_var.set(task.status.value)
    
    def _close_detail_panel(self, event=None):
        self.selected_task = None
        self._show_detail_empty_state()
        self.tree_view.selected_node = None
        self.data_manager.update_app_state(selected_task_id=None)
    
    def _on_status_change(self, event):
        if not self.selected_task:
            return
        
        status_value = self.status_var.get()
        for status in TaskStatus:
            if status.value == status_value:
                self.selected_task.status = status
                break
        
        self._refresh_tree_view()
    
    def _on_tree_right_click(self, task: Task, event):
        self._show_context_menu(task, event)
    
    def _show_context_menu(self, task: Task, event):
        if self._context_menu:
            self._context_menu.destroy()
        
        self._context_menu = tk.Menu(self.root, tearoff=0, bg=COLOR_BG_INPUT, fg=COLOR_TEXT_PRIMARY)
        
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
        self._context_menu.add_command(
            label="粘贴为子任务",
            command=lambda: self._paste_task_as_child()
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
            parent = None
            if self.selected_task.parent_id:
                parent = self.data_manager.get_task(self.selected_task.parent_id)
            if parent:
                self.data_manager.add_task(new_task, parent)
            else:
                self.data_manager.add_task(new_task)
        else:
            self.data_manager.add_task(new_task)
        
        self._refresh_tree_view()
        self._on_task_select(new_task)
    
    def _paste_task_as_child(self):
        if not self.copied_task:
            messagebox.showwarning("提示", "没有可粘贴的任务！")
            return
        
        if not self.selected_task:
            messagebox.showwarning("提示", "请先选择一个父任务！")
            return
        
        new_task = self.copied_task.deep_copy()
        self.data_manager.add_task(new_task, self.selected_task)
        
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
            category = Category(self.category_var.get())
            self.selected_task.category = category
            self.tag_input.set_current_category(category)
    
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