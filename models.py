from enum import Enum
from datetime import datetime
from typing import Optional, List, Dict, Any
from copy import deepcopy


class Quadrant(Enum):
    CRITICAL = 1
    IMPORTANT = 2
    URGENT = 3
    NORMAL = 4
    
    @property
    def name_zh(self):
        names = {
            Quadrant.CRITICAL: "紧急重要",
            Quadrant.IMPORTANT: "重要不紧急",
            Quadrant.URGENT: "紧急不重要",
            Quadrant.NORMAL: "不紧急不重要"
        }
        return names[self]
    
    @property
    def color(self):
        colors = {
            Quadrant.CRITICAL: "#FF5252",
            Quadrant.IMPORTANT: "#4CAF50",
            Quadrant.URGENT: "#FFC107",
            Quadrant.NORMAL: "#9E9E9E"
        }
        return colors[self]


class Category(Enum):
    WORK = "工作"
    STUDY = "学习"
    LIFE = "生活"


class TaskStatus(Enum):
    PENDING = "未完成"
    IN_PROGRESS = "进行中"
    COMPLETED = "已完成"
    
    @property
    def color(self):
        colors = {
            TaskStatus.PENDING: "#858585",
            TaskStatus.IN_PROGRESS: "#0e639c",
            TaskStatus.COMPLETED: "#4a8f4a"
        }
        return colors[self]


class TimeRecord:
    def __init__(
        self,
        start_time: datetime,
        end_time: Optional[datetime] = None,
        duration_seconds: Optional[int] = None
    ):
        self.start_time = start_time
        self.end_time = end_time
        self._duration_seconds = duration_seconds
    
    @property
    def duration(self) -> int:
        if self._duration_seconds is not None:
            return self._duration_seconds
        if self.end_time:
            return int((self.end_time - self.start_time).total_seconds())
        return 0
    
    @property
    def duration_str(self) -> str:
        seconds = self.duration
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        secs = seconds % 60
        if hours > 0:
            return f"{hours}小时{minutes}分钟"
        elif minutes > 0:
            return f"{minutes}分钟{secs}秒"
        else:
            return f"{secs}秒"
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "duration_seconds": self._duration_seconds
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'TimeRecord':
        return cls(
            start_time=datetime.fromisoformat(data["start_time"]),
            end_time=datetime.fromisoformat(data["end_time"]) if data.get("end_time") else None,
            duration_seconds=data.get("duration_seconds")
        )


class Task:
    def __init__(
        self,
        title: str,
        description: str = "",
        quadrant: Quadrant = Quadrant.NORMAL,
        category: Category = Category.WORK,
        tags: Optional[List[str]] = None,
        due_date: Optional[datetime] = None,
        is_completed: bool = False,
        status: Optional[TaskStatus] = None,
        created_at: Optional[datetime] = None,
        completed_at: Optional[datetime] = None,
        task_id: Optional[int] = None,
        parent_id: Optional[int] = None,
        order: int = 0,
        time_records: Optional[List[TimeRecord]] = None
    ):
        self.id = task_id
        self.title = title
        self.description = description
        self.quadrant = quadrant
        self.category = category
        self.tags = tags if tags else []
        self.due_date = due_date
        if status:
            self._status = status
        else:
            self._status = TaskStatus.COMPLETED if is_completed else TaskStatus.PENDING
        self.created_at = created_at if created_at else datetime.now()
        self.completed_at = completed_at
        self.parent_id = parent_id
        self.order = order
        self.time_records = time_records if time_records else []
        self._children: List['Task'] = []
    
    @property
    def is_completed(self) -> bool:
        return self._status == TaskStatus.COMPLETED
    
    @is_completed.setter
    def is_completed(self, value: bool):
        if value:
            self._status = TaskStatus.COMPLETED
        else:
            self._status = TaskStatus.PENDING
    
    @property
    def status(self) -> TaskStatus:
        return self._status
    
    @status.setter
    def status(self, value: TaskStatus):
        self._status = value
        if value == TaskStatus.COMPLETED:
            self.completed_at = datetime.now()
        else:
            self.completed_at = None
    
    @property
    def children(self) -> List['Task']:
        return self._children
    
    @property
    def has_children(self) -> bool:
        return len(self._children) > 0
    
    @property
    def completion_progress(self) -> float:
        if not self.has_children:
            return 1.0 if self.is_completed else 0.0
        
        total_tasks = self._count_all_descendants() + 1
        completed_count = self._count_completed_descendants() + (1 if self.is_completed else 0)
        return completed_count / total_tasks
    
    @property
    def completion_percent(self) -> str:
        return f"{int(self.completion_progress * 100)}%"
    
    def _count_all_descendants(self) -> int:
        count = len(self._children)
        for child in self._children:
            count += child._count_all_descendants()
        return count
    
    def _count_completed_descendants(self) -> int:
        count = sum(1 for child in self._children if child.is_completed)
        for child in self._children:
            count += child._count_completed_descendants()
        return count
    
    @property
    def should_auto_complete(self) -> bool:
        if not self.has_children:
            return False
        return all(child.is_completed for child in self._children) and all(child.should_auto_complete for child in self._children if child.has_children)
    
    def add_child(self, child: 'Task'):
        child.parent_id = self.id
        if child.order == 0:
            child.order = len(self._children)
        self._children.append(child)
        self._sort_children()
    
    def remove_child(self, child: 'Task'):
        if child in self._children:
            self._children.remove(child)
            child.parent_id = None
    
    def _sort_children(self):
        self._children.sort(key=lambda x: x.order)
    
    def get_all_descendants(self) -> List['Task']:
        descendants = []
        for child in self._children:
            descendants.append(child)
            descendants.extend(child.get_all_descendants())
        return descendants
    
    def find_child_by_id(self, task_id: int) -> Optional['Task']:
        if self.id == task_id:
            return self
        for child in self._children:
            found = child.find_child_by_id(task_id)
            if found:
                return found
        return None
    
    def mark_complete(self):
        self.is_completed = True
        self.completed_at = datetime.now()
    
    def mark_incomplete(self):
        self.is_completed = False
        self.completed_at = None
    
    def add_tag(self, tag: str):
        if tag and tag not in self.tags:
            self.tags.append(tag)
    
    def remove_tag(self, tag: str):
        if tag in self.tags:
            self.tags.remove(tag)
    
    def add_time_record(self, time_record: TimeRecord):
        self.time_records.append(time_record)
    
    def get_total_time_spent(self) -> int:
        return sum(record.duration for record in self.time_records)
    
    def get_total_time_spent_str(self) -> str:
        seconds = self.get_total_time_spent()
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        if hours > 0:
            return f"{hours}小时{minutes}分钟"
        elif minutes > 0:
            return f"{minutes}分钟"
        else:
            return f"{seconds}秒"
    
    def get_today_time_records(self) -> List[TimeRecord]:
        today = datetime.now().date()
        return [
            record for record in self.time_records
            if record.start_time.date() == today
        ]
    
    def deep_copy(self) -> 'Task':
        copied = Task(
            title=self.title,
            description=self.description,
            quadrant=self.quadrant,
            category=self.category,
            tags=deepcopy(self.tags),
            due_date=deepcopy(self.due_date),
            is_completed=self.is_completed,
            created_at=deepcopy(self.created_at),
            completed_at=deepcopy(self.completed_at),
            parent_id=self.parent_id,
            order=self.order,
            time_records=deepcopy(self.time_records)
        )
        for child in self._children:
            copied.add_child(child.deep_copy())
        return copied
    
    def to_dict(self, include_children: bool = True) -> Dict[str, Any]:
        data = {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "quadrant": self.quadrant.value,
            "category": self.category.value,
            "tags": self.tags,
            "due_date": self.due_date.isoformat() if self.due_date else None,
            "is_completed": self.is_completed,
            "status": self._status.value,
            "created_at": self.created_at.isoformat(),
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "parent_id": self.parent_id,
            "order": self.order,
            "time_records": [record.to_dict() for record in self.time_records]
        }
        if include_children and self._children:
            data["children"] = [child.to_dict(include_children=True) for child in self._children]
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Task':
        status = None
        if data.get("status"):
            for s in TaskStatus:
                if s.value == data["status"]:
                    status = s
                    break
        
        task = cls(
            title=data["title"],
            description=data.get("description", ""),
            quadrant=Quadrant(data.get("quadrant", Quadrant.NORMAL.value)),
            category=Category(data.get("category", Category.WORK.value)),
            tags=data.get("tags", []),
            due_date=datetime.fromisoformat(data["due_date"]) if data.get("due_date") else None,
            is_completed=data.get("is_completed", False),
            status=status,
            created_at=datetime.fromisoformat(data["created_at"]) if data.get("created_at") else None,
            completed_at=datetime.fromisoformat(data["completed_at"]) if data.get("completed_at") else None,
            task_id=data.get("id"),
            parent_id=data.get("parent_id"),
            order=data.get("order", 0),
            time_records=[TimeRecord.from_dict(r) for r in data.get("time_records", [])]
        )
        
        for child_data in data.get("children", []):
            task.add_child(cls.from_dict(child_data))
        
        return task


class TaskTree:
    def __init__(self):
        self._root_tasks: List[Task] = []
        self._next_id: int = 1
        self._task_map: Dict[int, Task] = {}
    
    @property
    def root_tasks(self) -> List[Task]:
        return self._root_tasks
    
    def _get_next_id(self) -> int:
        next_id = self._next_id
        self._next_id += 1
        return next_id
    
    def add_root_task(self, task: Task) -> Task:
        if task.id is None:
            task.id = self._get_next_id()
        else:
            if task.id >= self._next_id:
                self._next_id = task.id + 1
        
        if task.order == 0:
            task.order = len(self._root_tasks)
        
        self._root_tasks.append(task)
        self._task_map[task.id] = task
        self._sort_root_tasks()
        
        for descendant in task.get_all_descendants():
            if descendant.id is None:
                descendant.id = self._get_next_id()
            self._task_map[descendant.id] = descendant
        
        return task
    
    def add_task(self, task: Task, parent: Optional[Task] = None) -> Task:
        if task.id is None:
            task.id = self._get_next_id()
        else:
            if task.id >= self._next_id:
                self._next_id = task.id + 1
        
        if parent:
            parent.add_child(task)
        else:
            if task.order == 0:
                task.order = len(self._root_tasks)
            self._root_tasks.append(task)
            self._sort_root_tasks()
        
        self._task_map[task.id] = task
        
        for descendant in task.get_all_descendants():
            if descendant.id is None:
                descendant.id = self._get_next_id()
            self._task_map[descendant.id] = descendant
        
        return task
    
    def remove_task(self, task: Task) -> bool:
        if task.id not in self._task_map:
            return False
        
        for descendant in task.get_all_descendants():
            if descendant.id in self._task_map:
                del self._task_map[descendant.id]
        
        if task.parent_id:
            parent = self.get_task(task.parent_id)
            if parent:
                parent.remove_child(task)
        else:
            if task in self._root_tasks:
                self._root_tasks.remove(task)
        
        if task.id in self._task_map:
            del self._task_map[task.id]
        
        return True
    
    def get_task(self, task_id: int) -> Optional[Task]:
        return self._task_map.get(task_id)
    
    def _sort_root_tasks(self):
        self._root_tasks.sort(key=lambda x: x.order)
    
    def move_task(self, task: Task, new_parent: Optional[Task], new_order: int = 0):
        if task.parent_id:
            old_parent = self.get_task(task.parent_id)
            if old_parent:
                old_parent.remove_child(task)
        else:
            if task in self._root_tasks:
                self._root_tasks.remove(task)
        
        task.order = new_order
        
        if new_parent:
            new_parent.add_child(task)
        else:
            self._root_tasks.append(task)
            self._sort_root_tasks()
    
    def reorder_sibling(self, task: Task, new_order: int):
        siblings = self.get_siblings(task)
        if not siblings:
            return
        
        old_order = task.order
        if old_order == new_order:
            return
        
        if new_order < old_order:
            for sibling in siblings:
                if new_order <= sibling.order < old_order:
                    sibling.order += 1
        else:
            for sibling in siblings:
                if old_order < sibling.order <= new_order:
                    sibling.order -= 1
        
        task.order = new_order
        
        if task.parent_id:
            parent = self.get_task(task.parent_id)
            if parent:
                parent._sort_children()
        else:
            self._sort_root_tasks()
    
    def get_siblings(self, task: Task) -> List[Task]:
        if task.parent_id:
            parent = self.get_task(task.parent_id)
            if parent:
                return [s for s in parent.children if s.id != task.id]
        else:
            return [t for t in self._root_tasks if t.id != task.id]
        return []
    
    def get_all_tasks(self) -> List[Task]:
        all_tasks = []
        for root in self._root_tasks:
            all_tasks.append(root)
            all_tasks.extend(root.get_all_descendants())
        return all_tasks
    
    def get_all_root_tasks_sorted(self) -> List[Task]:
        incomplete = [t for t in self._root_tasks if not t.is_completed]
        complete = [t for t in self._root_tasks if t.is_completed]
        
        incomplete.sort(key=lambda x: x.order)
        complete.sort(key=lambda x: x.order)
        
        return incomplete + complete
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "next_id": self._next_id,
            "root_tasks": [task.to_dict(include_children=True) for task in self._root_tasks]
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'TaskTree':
        tree = cls()
        tree._next_id = data.get("next_id", 1)
        
        for task_data in data.get("root_tasks", []):
            task = Task.from_dict(task_data)
            tree.add_root_task(task)
        
        return tree


class AppState:
    def __init__(self):
        self.window_width: int = 1200
        self.window_height: int = 700
        self.window_x: int = 100
        self.window_y: int = 100
        self.sash1_position: float = 0.3
        self.sash2_position: float = 0.7
        self.expanded_nodes: List[int] = []
        self.selected_task_id: Optional[int] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "window_width": self.window_width,
            "window_height": self.window_height,
            "window_x": self.window_x,
            "window_y": self.window_y,
            "sash1_position": self.sash1_position,
            "sash2_position": self.sash2_position,
            "expanded_nodes": self.expanded_nodes,
            "selected_task_id": self.selected_task_id
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'AppState':
        state = cls()
        state.window_width = data.get("window_width", 1200)
        state.window_height = data.get("window_height", 700)
        state.window_x = data.get("window_x", 100)
        state.window_y = data.get("window_y", 100)
        state.sash1_position = data.get("sash1_position", 0.3)
        state.sash2_position = data.get("sash2_position", 0.7)
        state.expanded_nodes = data.get("expanded_nodes", [])
        state.selected_task_id = data.get("selected_task_id")
        return state
