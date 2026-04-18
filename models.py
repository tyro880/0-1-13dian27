from enum import Enum
from datetime import datetime
from typing import Optional


class Priority(Enum):
    HIGH = "高"
    MEDIUM = "中"
    LOW = "低"
    
    @property
    def color(self):
        colors = {
            Priority.HIGH: "#FF5252",
            Priority.MEDIUM: "#FFC107",
            Priority.LOW: "#4CAF50"
        }
        return colors[self]


class Category(Enum):
    WORK = "工作"
    STUDY = "学习"
    LIFE = "生活"


class Task:
    def __init__(
        self,
        title: str,
        description: str = "",
        priority: Priority = Priority.MEDIUM,
        category: Category = Category.WORK,
        is_completed: bool = False,
        created_at: Optional[datetime] = None,
        completed_at: Optional[datetime] = None,
        task_id: Optional[int] = None
    ):
        self.id = task_id
        self.title = title
        self.description = description
        self.priority = priority
        self.category = category
        self.is_completed = is_completed
        self.created_at = created_at if created_at else datetime.now()
        self.completed_at = completed_at
    
    def mark_complete(self):
        self.is_completed = True
        self.completed_at = datetime.now()
    
    def mark_incomplete(self):
        self.is_completed = False
        self.completed_at = None
    
    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "priority": self.priority.value,
            "category": self.category.value,
            "is_completed": self.is_completed,
            "created_at": self.created_at.isoformat(),
            "completed_at": self.completed_at.isoformat() if self.completed_at else None
        }
    
    @classmethod
    def from_dict(cls, data: dict):
        return cls(
            title=data["title"],
            description=data.get("description", ""),
            priority=Priority(data["priority"]),
            category=Category(data["category"]),
            is_completed=data.get("is_completed", False),
            created_at=datetime.fromisoformat(data["created_at"]) if data.get("created_at") else None,
            completed_at=datetime.fromisoformat(data["completed_at"]) if data.get("completed_at") else None,
            task_id=data.get("id")
        )
