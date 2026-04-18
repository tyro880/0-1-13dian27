import json
import os
from typing import List, Optional
from models import Task, Priority, Category


class DataManager:
    def __init__(self, data_file: str = "tasks.json"):
        self.data_file = data_file
        self.tasks: List[Task] = []
        self.next_id: int = 1
        self._load_tasks()
    
    def _load_tasks(self):
        if not os.path.exists(self.data_file):
            self.tasks = []
            self.next_id = 1
            return
        
        try:
            with open(self.data_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.tasks = []
            max_id = 0
            for task_data in data:
                task = Task.from_dict(task_data)
                self.tasks.append(task)
                if task.id and task.id > max_id:
                    max_id = task.id
            
            self.next_id = max_id + 1 if max_id > 0 else 1
        except (json.JSONDecodeError, KeyError):
            self.tasks = []
            self.next_id = 1
    
    def _save_tasks(self):
        tasks_data = [task.to_dict() for task in self.tasks]
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(tasks_data, f, ensure_ascii=False, indent=2)
    
    def add_task(self, task: Task) -> Task:
        task.id = self.next_id
        self.next_id += 1
        self.tasks.append(task)
        self._save_tasks()
        return task
    
    def get_task(self, task_id: int) -> Optional[Task]:
        for task in self.tasks:
            if task.id == task_id:
                return task
        return None
    
    def update_task(self, task_id: int, **kwargs) -> Optional[Task]:
        task = self.get_task(task_id)
        if task:
            for key, value in kwargs.items():
                if hasattr(task, key):
                    setattr(task, key, value)
            self._save_tasks()
        return task
    
    def delete_task(self, task_id: int) -> bool:
        task = self.get_task(task_id)
        if task:
            self.tasks.remove(task)
            self._save_tasks()
            return True
        return False
    
    def mark_task_complete(self, task_id: int) -> Optional[Task]:
        task = self.get_task(task_id)
        if task:
            task.mark_complete()
            self._save_tasks()
        return task
    
    def mark_task_incomplete(self, task_id: int) -> Optional[Task]:
        task = self.get_task(task_id)
        if task:
            task.mark_incomplete()
            self._save_tasks()
        return task
    
    def get_all_tasks(self) -> List[Task]:
        incomplete_tasks = [t for t in self.tasks if not t.is_completed]
        complete_tasks = [t for t in self.tasks if t.is_completed]
        
        incomplete_tasks.sort(key=lambda x: x.created_at, reverse=True)
        complete_tasks.sort(key=lambda x: x.completed_at, reverse=True)
        
        return incomplete_tasks + complete_tasks
    
    def get_tasks_by_priority(self, priority: Priority) -> List[Task]:
        return [task for task in self.tasks if task.priority == priority]
    
    def get_tasks_by_category(self, category: Category) -> List[Task]:
        return [task for task in self.tasks if task.category == category]
