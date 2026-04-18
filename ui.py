import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, List
from models import Task, Priority, Category
from data_manager import DataManager


class TaskItem(tk.Frame):
    def __init__(self, master, task: Task, on_select=None, on_double_click=None, **kwargs):
        super().__init__(master, **kwargs)
        self.task = task
        self.on_select = on_select
        self.on_double_click = on_double_click
        self._selected = False
        self._hovered = False
        
        self._setup_ui()
        self._bind_events()
    
    def _setup_ui(self):
        self.configure(
            bg="#2A2A4A" if not self.task.is_completed else "#1A1A2E",
            highlightthickness=1,
            highlightbackground="#3A3A5A"
        )
        
        self.grid_columnconfigure(1, weight=1)
        
        self.checkbox_var = tk.BooleanVar(value=self.task.is_completed)
        self.checkbox = tk.Checkbutton(
            self,
            variable=self.checkbox_var,
            bg=self["bg"],
            activebackground=self["bg"],
            selectcolor="#3A3A5A",
            command=self._on_checkbox_change
        )
        self.checkbox.grid(row=0, column=0, padx=8, pady=8, sticky="w")
        
        self.content_frame = tk.Frame(self, bg=self["bg"])
        self.content_frame.grid(row=0, column=1, padx=0, pady=8, sticky="ew")
        
        self.title_label = tk.Label(
            self.content_frame,
            text=self.task.title,
            bg=self["bg"],
            fg="#FFFFFF" if not self.task.is_completed else "#888888",
            font=("Segoe UI", 10),
            anchor="w"
        )
        self.title_label.pack(fill="x")
        
        self.meta_frame = tk.Frame(self.content_frame, bg=self["bg"])
        self.meta_frame.pack(fill="x", pady=(4, 0))
        
        self.priority_label = tk.Label(
            self.meta_frame,
            text=f"● {self.task.priority.value}",
            bg=self["bg"],
            fg=self.task.priority.color,
            font=("Segoe UI", 8)
        )
        self.priority_label.pack(side="left")
        
        self.category_label = tk.Label(
            self.meta_frame,
            text=f"【{self.task.category.value}】",
            bg=self["bg"],
            fg="#66A3FF",
            font=("Segoe UI", 8)
        )
        self.category_label.pack(side="left", padx=(8, 0))
    
    def _bind_events(self):
        widgets = [self, self.content_frame, self.title_label, self.meta_frame, self.priority_label, self.category_label]
        for widget in widgets:
            widget.bind("<Button-1>", self._on_click)
            widget.bind("<Enter>", self._on_enter)
            widget.bind("<Leave>", self._on_leave)
            widget.bind("<Double-Button-1>", self._on_double_click)
    
    def _on_click(self, event):
        if self.on_select:
            self.on_select(self.task)
        self.set_selected(True)
    
    def _on_double_click(self, event):
        if self.on_double_click:
            self.on_double_click(self.task)
    
    def _on_checkbox_change(self):
        if self.on_select:
            self.on_select(self.task)
        self.task.is_completed = self.checkbox_var.get()
    
    def _on_enter(self, event):
        self._hovered = True
        self._update_appearance()
    
    def _on_leave(self, event):
        self._hovered = False
        self._update_appearance()
    
    def _update_appearance(self):
        if self._selected:
            bg_color = "#3A5FCD"
        elif self._hovered:
            bg_color = "#3A3A5A"
        else:
            bg_color = "#2A2A4A" if not self.task.is_completed else "#1A1A2E"
        
        self.configure(bg=bg_color)
        self.checkbox.configure(bg=bg_color, activebackground=bg_color)
        self.content_frame.configure(bg=bg_color)
        self.title_label.configure(bg=bg_color)
        self.meta_frame.configure(bg=bg_color)
        self.priority_label.configure(bg=bg_color)
        self.category_label.configure(bg=bg_color)
    
    def set_selected(self, selected: bool):
        self._selected = selected
        self._update_appearance()


class TaskManagerApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.data_manager = DataManager()
        self.selected_task: Optional[Task] = None
        self.task_items: List[TaskItem] = []
        
        self._setup_window()
        self._setup_styles()
        self._create_ui()
        self._refresh_task_list()
    
    def _setup_window(self):
        self.root.title("任务管理器")
        self.root.geometry("900x600")
        self.root.minsize(800, 500)
        self.root.configure(bg="#1A1A2E")
        
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_rowconfigure(0, weight=1)
    
    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        
        style.configure(
            "Title.TLabel",
            background="#1A1A2E",
            foreground="#FFFFFF",
            font=("Segoe UI", 12, "bold")
        )
        
        style.configure(
            "Header.TLabel",
            background="#2A2A4A",
            foreground="#FFFFFF",
            font=("Segoe UI", 10)
        )
        
        style.configure(
            "Modern.TButton",
            background="#3A5FCD",
            foreground="#FFFFFF",
            font=("Segoe UI", 9),
            padding=(12, 6)
        )
        
        style.map(
            "Modern.TButton",
            background=[("active", "#2B4BA0")]
        )
        
        style.configure(
            "Danger.TButton",
            background="#DC3545",
            foreground="#FFFFFF",
            font=("Segoe UI", 9),
            padding=(12, 6)
        )
        
        style.map(
            "Danger.TButton",
            background=[("active", "#A71D2A")]
        )
        
        style.configure(
            "TCombobox",
            fieldbackground="#2A2A4A",
            background="#2A2A4A",
            foreground="#FFFFFF",
            selectbackground="#3A5FCD",
            selectforeground="#FFFFFF",
            font=("Segoe UI", 9)
        )
        
        style.configure(
            "Vertical.TScrollbar",
            background="#3A3A5A",
            troughcolor="#1A1A2E",
            bordercolor="#3A3A5A",
            arrowcolor="#FFFFFF",
            width=12
        )
    
    def _create_ui(self):
        self.main_frame = tk.Frame(self.root, bg="#1A1A2E")
        self.main_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        
        self.main_frame.grid_columnconfigure(0, weight=2)
        self.main_frame.grid_columnconfigure(1, weight=3)
        self.main_frame.grid_rowconfigure(1, weight=1)
        
        self._create_task_list_section()
        self._create_task_detail_section()
    
    def _create_task_list_section(self):
        self.task_list_header = tk.Frame(self.main_frame, bg="#2A2A4A", padx=10, pady=10)
        self.task_list_header.grid(row=0, column=0, sticky="ew", padx=(0, 10), pady=(0, 10))
        
        self.task_list_title = ttk.Label(
            self.task_list_header,
            text="任务列表",
            style="Title.TLabel"
        )
        self.task_list_title.pack(side="left")
        
        self.add_btn = ttk.Button(
            self.task_list_header,
            text="+ 新建任务",
            style="Modern.TButton",
            command=self._add_new_task
        )
        self.add_btn.pack(side="right")
        
        self.task_list_container = tk.Frame(self.main_frame, bg="#1A1A2E")
        self.task_list_container.grid(row=1, column=0, sticky="nsew", padx=(0, 10))
        
        self.task_list_container.grid_rowconfigure(0, weight=1)
        self.task_list_container.grid_columnconfigure(0, weight=1)
        
        self.canvas = tk.Canvas(
            self.task_list_container,
            bg="#1A1A2E",
            highlightthickness=0
        )
        self.canvas.grid(row=0, column=0, sticky="nsew")
        
        self.scrollbar = ttk.Scrollbar(
            self.task_list_container,
            orient="vertical",
            command=self.canvas.yview
        )
        self.scrollbar.grid(row=0, column=1, sticky="ns")
        
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        self.task_list_inner = tk.Frame(self.canvas, bg="#1A1A2E")
        self.canvas_window = self.canvas.create_window(
            (0, 0),
            window=self.task_list_inner,
            anchor="nw",
            width=self.canvas.winfo_width()
        )
        
        self.task_list_inner.bind("<Configure>", self._on_inner_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)
        
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)
    
    def _on_inner_configure(self, event):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
    
    def _on_canvas_configure(self, event):
        self.canvas.itemconfig(self.canvas_window, width=event.width)
    
    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")
    
    def _create_task_detail_section(self):
        self.task_detail_header = tk.Frame(self.main_frame, bg="#2A2A4A", padx=10, pady=10)
        self.task_detail_header.grid(row=0, column=1, sticky="ew", pady=(0, 10))
        
        self.task_detail_title = ttk.Label(
            self.task_detail_header,
            text="任务详情",
            style="Title.TLabel"
        )
        self.task_detail_title.pack(side="left")
        
        self.task_detail_container = tk.Frame(self.main_frame, bg="#2A2A4A")
        self.task_detail_container.grid(row=1, column=1, sticky="nsew")
        
        self._create_detail_form()
        self._show_empty_state()
    
    def _create_detail_form(self):
        self.detail_form = tk.Frame(self.task_detail_container, bg="#2A2A4A", padx=20, pady=20)
        self.detail_form.pack(fill="both", expand=True)
        
        self.detail_form.grid_columnconfigure(1, weight=1)
        
        row = 0
        
        self.title_label = ttk.Label(
            self.detail_form,
            text="标题 *",
            style="Header.TLabel"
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
        
        self.description_label = ttk.Label(
            self.detail_form,
            text="描述",
            style="Header.TLabel"
        )
        self.description_label.grid(row=row, column=0, sticky="nw", pady=(15, 5))
        
        self.description_text = tk.Text(
            self.detail_form,
            bg="#1A1A2E",
            fg="#FFFFFF",
            insertbackground="#FFFFFF",
            font=("Segoe UI", 10),
            relief="flat",
            highlightthickness=1,
            highlightbackground="#3A3A5A",
            highlightcolor="#3A5FCD",
            height=8,
            wrap="word"
        )
        self.description_text.grid(row=row, column=1, sticky="ew", pady=(15, 5))
        row += 1
        
        self.priority_label = ttk.Label(
            self.detail_form,
            text="优先级",
            style="Header.TLabel"
        )
        self.priority_label.grid(row=row, column=0, sticky="w", pady=(15, 5))
        
        self.priority_var = tk.StringVar()
        self.priority_combo = ttk.Combobox(
            self.detail_form,
            textvariable=self.priority_var,
            values=[p.value for p in Priority],
            state="readonly",
            width=15
        )
        self.priority_combo.grid(row=row, column=1, sticky="w", pady=(15, 5))
        row += 1
        
        self.category_label = ttk.Label(
            self.detail_form,
            text="分类",
            style="Header.TLabel"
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
        row += 1
        
        self.status_label = ttk.Label(
            self.detail_form,
            text="状态",
            style="Header.TLabel"
        )
        self.status_label.grid(row=row, column=0, sticky="w", pady=(15, 5))
        
        self.status_var = tk.StringVar(value="未完成")
        self.status_display = tk.Label(
            self.detail_form,
            textvariable=self.status_var,
            bg="#2A2A4A",
            fg="#FFFFFF",
            font=("Segoe UI", 10)
        )
        self.status_display.grid(row=row, column=1, sticky="w", pady=(15, 5))
        row += 1
        
        self.button_frame = tk.Frame(self.detail_form, bg="#2A2A4A")
        self.button_frame.grid(row=row, column=0, columnspan=2, sticky="ew", pady=(30, 0))
        
        self.save_btn = ttk.Button(
            self.button_frame,
            text="保存",
            style="Modern.TButton",
            command=self._save_task
        )
        self.save_btn.pack(side="left", padx=(0, 10))
        
        self.delete_btn = ttk.Button(
            self.button_frame,
            text="删除",
            style="Danger.TButton",
            command=self._delete_task
        )
        self.delete_btn.pack(side="left")
    
    def _show_empty_state(self):
        self.detail_form.pack_forget()
        if not hasattr(self, 'empty_state'):
            self.empty_state = tk.Frame(self.task_detail_container, bg="#2A2A4A")
            self.empty_state.pack(fill="both", expand=True)
            
            empty_label = tk.Label(
                self.empty_state,
                text="选择一个任务查看详情\n或点击左侧「新建任务」",
                bg="#2A2A4A",
                fg="#888888",
                font=("Segoe UI", 12),
                justify="center"
            )
            empty_label.pack(expand=True)
    
    def _hide_empty_state(self):
        if hasattr(self, 'empty_state'):
            self.empty_state.pack_forget()
        self.detail_form.pack(fill="both", expand=True)
    
    def _refresh_task_list(self):
        for widget in self.task_list_inner.winfo_children():
            widget.destroy()
        self.task_items = []
        
        tasks = self.data_manager.get_all_tasks()
        
        if not tasks:
            empty_label = tk.Label(
                self.task_list_inner,
                text="暂无任务\n点击「新建任务」添加第一个任务",
                bg="#1A1A2E",
                fg="#888888",
                font=("Segoe UI", 11),
                justify="center"
            )
            empty_label.pack(expand=True, pady=40)
            return
        
        for task in tasks:
            task_item = TaskItem(
                self.task_list_inner,
                task,
                on_select=self._on_task_select,
                on_double_click=self._on_task_double_click
            )
            task_item.pack(fill="x", pady=(0, 2))
            self.task_items.append(task_item)
        
        self.task_list_inner.update_idletasks()
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
    
    def _on_task_select(self, task: Task):
        for item in self.task_items:
            item.set_selected(item.task.id == task.id)
        
        self.selected_task = task
        self._load_task_to_form(task)
        self._hide_empty_state()
    
    def _on_task_double_click(self, task: Task):
        self._on_task_select(task)
        self.title_entry.focus_set()
    
    def _load_task_to_form(self, task: Task):
        self.title_var.set(task.title)
        self.description_text.delete(1.0, tk.END)
        self.description_text.insert(tk.END, task.description)
        self.priority_var.set(task.priority.value)
        self.category_var.set(task.category.value)
        self.status_var.set("已完成" if task.is_completed else "未完成")
    
    def _add_new_task(self):
        self.selected_task = None
        self.title_var.set("")
        self.description_text.delete(1.0, tk.END)
        self.priority_var.set(Priority.MEDIUM.value)
        self.category_var.set(Category.WORK.value)
        self.status_var.set("未完成")
        
        for item in self.task_items:
            item.set_selected(False)
        
        self._hide_empty_state()
        self.title_entry.focus_set()
    
    def _save_task(self):
        title = self.title_var.get().strip()
        if not title:
            messagebox.showwarning("提示", "标题不能为空！")
            self.title_entry.focus_set()
            return
        
        description = self.description_text.get(1.0, tk.END).strip()
        priority = Priority(self.priority_var.get())
        category = Category(self.category_var.get())
        
        if self.selected_task:
            self.data_manager.update_task(
                self.selected_task.id,
                title=title,
                description=description,
                priority=priority,
                category=category
            )
            messagebox.showinfo("成功", "任务已更新！")
        else:
            new_task = Task(
                title=title,
                description=description,
                priority=priority,
                category=category
            )
            self.data_manager.add_task(new_task)
            messagebox.showinfo("成功", "任务已添加！")
        
        self._refresh_task_list()
    
    def _delete_task(self):
        if not self.selected_task:
            messagebox.showwarning("提示", "请先选择一个任务！")
            return
        
        if messagebox.askyesno("确认", f"确定要删除任务「{self.selected_task.title}」吗？"):
            self.data_manager.delete_task(self.selected_task.id)
            self.selected_task = None
            self._show_empty_state()
            self._refresh_task_list()
            messagebox.showinfo("成功", "任务已删除！")
    
    def check_task_updates(self):
        for item in self.task_items:
            if item.task.is_completed != item.checkbox_var.get():
                if item.checkbox_var.get():
                    self.data_manager.mark_task_complete(item.task.id)
                else:
                    self.data_manager.mark_task_incomplete(item.task.id)
                
                self._refresh_task_list()
                if self.selected_task and self.selected_task.id == item.task.id:
                    self.status_var.set("已完成" if item.checkbox_var.get() else "未完成")
                break
        
        self.root.after(100, self.check_task_updates)
    
    def run(self):
        self.check_task_updates()
        self.root.mainloop()
