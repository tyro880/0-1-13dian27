import json
import os
import threading
import time
from typing import Optional, Callable
from datetime import datetime
from models import TaskTree, Task, AppState


class FileLock:
    def __init__(self, lock_file: str = ".data_lock"):
        self.lock_file = lock_file
        self._locked = False
    
    def acquire(self) -> bool:
        if os.path.exists(self.lock_file):
            try:
                with open(self.lock_file, 'r') as f:
                    content = f.read().strip()
                    if content:
                        lock_time = datetime.fromisoformat(content)
                        if (datetime.now() - lock_time).total_seconds() > 60:
                            os.remove(self.lock_file)
                        else:
                            return False
            except:
                return False
        
        try:
            with open(self.lock_file, 'w') as f:
                f.write(datetime.now().isoformat())
            self._locked = True
            return True
        except:
            return False
    
    def release(self):
        if self._locked and os.path.exists(self.lock_file):
            try:
                os.remove(self.lock_file)
            except:
                pass
            self._locked = False
    
    def __enter__(self):
        self.acquire()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.release()
        return False


class AutoSaveThread(threading.Thread):
    def __init__(self, save_callback: Callable, interval: int = 30):
        super().__init__(daemon=True)
        self.save_callback = save_callback
        self.interval = interval
        self._stop_event = threading.Event()
        self._save_requested = threading.Event()
    
    def run(self):
        while not self._stop_event.is_set():
            if self._save_requested.wait(timeout=self.interval):
                self._save_requested.clear()
            if not self._stop_event.is_set():
                try:
                    self.save_callback()
                except Exception as e:
                    print(f"Auto save error: {e}")
    
    def request_save(self):
        self._save_requested.set()
    
    def stop(self):
        self._stop_event.set()
        self._save_requested.set()


class FileWatcher(threading.Thread):
    def __init__(self, file_path: str, change_callback: Callable, check_interval: int = 5):
        super().__init__(daemon=True)
        self.file_path = file_path
        self.change_callback = change_callback
        self.check_interval = check_interval
        self._stop_event = threading.Event()
        self._last_modified: Optional[float] = None
        self._ignore_next_change = False
    
    def run(self):
        while not self._stop_event.is_set():
            try:
                if os.path.exists(self.file_path):
                    current_modified = os.path.getmtime(self.file_path)
                    
                    if self._last_modified is not None:
                        if current_modified > self._last_modified:
                            if self._ignore_next_change:
                                self._ignore_next_change = False
                            else:
                                try:
                                    self.change_callback()
                                except Exception as e:
                                    print(f"File watcher callback error: {e}")
                    
                    self._last_modified = current_modified
            except Exception as e:
                print(f"File watcher error: {e}")
            
            time.sleep(self.check_interval)
    
    def ignore_next_change(self):
        self._ignore_next_change = True
    
    def update_modified_time(self):
        if os.path.exists(self.file_path):
            self._last_modified = os.path.getmtime(self.file_path)
    
    def stop(self):
        self._stop_event.set()


class DataManager:
    def __init__(self, data_file: str = "tasks.json", state_file: str = "app_state.json"):
        self.data_file = data_file
        self.state_file = state_file
        self.task_tree = TaskTree()
        self.app_state = AppState()
        self.file_lock = FileLock()
        
        self._auto_save_thread: Optional[AutoSaveThread] = None
        self._file_watcher: Optional[FileWatcher] = None
        self._on_external_change: Optional[Callable] = None
        
        self._load_data()
        self._load_app_state()
    
    def _load_data(self):
        if not os.path.exists(self.data_file):
            self.task_tree = TaskTree()
            return
        
        try:
            with open(self.data_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if isinstance(data, dict) and "root_tasks" in data:
                self.task_tree = TaskTree.from_dict(data)
            else:
                self.task_tree = TaskTree()
        except (json.JSONDecodeError, KeyError, Exception):
            self.task_tree = TaskTree()
    
    def _save_data(self):
        with self.file_lock:
            temp_file = self.data_file + ".tmp"
            try:
                with open(temp_file, 'w', encoding='utf-8') as f:
                    json.dump(self.task_tree.to_dict(), f, ensure_ascii=False, indent=2)
                
                if os.path.exists(self.data_file):
                    old_file = self.data_file + ".bak"
                    if os.path.exists(old_file):
                        os.remove(old_file)
                    os.rename(self.data_file, old_file)
                
                os.rename(temp_file, self.data_file)
                
                if self._file_watcher:
                    self._file_watcher.ignore_next_change()
                
                return True
            except Exception as e:
                print(f"Save data error: {e}")
                if os.path.exists(temp_file):
                    os.remove(temp_file)
                return False
    
    def _load_app_state(self):
        if not os.path.exists(self.state_file):
            self.app_state = AppState()
            return
        
        try:
            with open(self.state_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            self.app_state = AppState.from_dict(data)
        except:
            self.app_state = AppState()
    
    def _save_app_state(self):
        try:
            with open(self.state_file, 'w', encoding='utf-8') as f:
                json.dump(self.app_state.to_dict(), f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"Save app state error: {e}")
            return False
    
    def start_auto_save(self, interval: int = 30):
        if self._auto_save_thread is not None:
            self._auto_save_thread.stop()
        
        self._auto_save_thread = AutoSaveThread(self._save_data, interval)
        self._auto_save_thread.start()
    
    def stop_auto_save(self):
        if self._auto_save_thread is not None:
            self._auto_save_thread.stop()
            self._auto_save_thread = None
    
    def start_file_watcher(self, on_change: Callable):
        self._on_external_change = on_change
        
        if self._file_watcher is not None:
            self._file_watcher.stop()
        
        self._file_watcher = FileWatcher(
            self.data_file,
            self._handle_external_change,
            check_interval=5
        )
        self._file_watcher.update_modified_time()
        self._file_watcher.start()
    
    def stop_file_watcher(self):
        if self._file_watcher is not None:
            self._file_watcher.stop()
            self._file_watcher = None
    
    def _handle_external_change(self):
        if self._on_external_change:
            self._on_external_change()
    
    def reload_data(self):
        self._load_data()
    
    def save_immediately(self):
        self._save_data()
        self._save_app_state()
    
    def add_task(self, task: Task, parent: Optional[Task] = None) -> Task:
        return self.task_tree.add_task(task, parent)
    
    def remove_task(self, task: Task) -> bool:
        return self.task_tree.remove_task(task)
    
    def get_task(self, task_id: int) -> Optional[Task]:
        return self.task_tree.get_task(task_id)
    
    def move_task(self, task: Task, new_parent: Optional[Task], new_order: int = 0):
        self.task_tree.move_task(task, new_parent, new_order)
    
    def reorder_task(self, task: Task, new_order: int):
        self.task_tree.reorder_sibling(task, new_order)
    
    def get_all_tasks(self) -> list:
        return self.task_tree.get_all_tasks()
    
    def get_root_tasks(self) -> list:
        return self.task_tree.get_all_root_tasks_sorted()
    
    def update_app_state(
        self,
        window_width: Optional[int] = None,
        window_height: Optional[int] = None,
        window_x: Optional[int] = None,
        window_y: Optional[int] = None,
        sash1_position: Optional[float] = None,
        sash2_position: Optional[float] = None,
        expanded_nodes: Optional[list] = None,
        selected_task_id: Optional[int] = None
    ):
        if window_width is not None:
            self.app_state.window_width = window_width
        if window_height is not None:
            self.app_state.window_height = window_height
        if window_x is not None:
            self.app_state.window_x = window_x
        if window_y is not None:
            self.app_state.window_y = window_y
        if sash1_position is not None:
            self.app_state.sash1_position = sash1_position
        if sash2_position is not None:
            self.app_state.sash2_position = sash2_position
        if expanded_nodes is not None:
            self.app_state.expanded_nodes = expanded_nodes
        if selected_task_id is not None:
            self.app_state.selected_task_id = selected_task_id
    
    def shutdown(self):
        self.stop_auto_save()
        self.stop_file_watcher()
        self.save_immediately()
