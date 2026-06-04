import json
import os
import tempfile
from typing import Dict, List, Optional
from alarm_clock.domain.exceptions import PersistenceWriteError
from alarm_clock.domain.models import Alarm
from alarm_clock.use_cases.ports.repository import AlarmRepository


class JsonAlarmRepository(AlarmRepository):
    """Concrete repository implementation storing alarms in a JSON file."""

    def __init__(self, file_path: str = "alarms.json") -> None:
        self.file_path: str = file_path
        self._cache: Dict[str, Alarm] = {}
        self._load_from_file()

    def _load_from_file(self) -> None:
        """Loads data from the JSON file into the local memory cache."""
        if not os.path.exists(self.file_path):
            self._cache = {}
            self._save_to_file()
            return

        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if not content:
                    self._cache = {}
                    return
                data = json.loads(content)
                self._cache = {
                    item["id"]: Alarm.from_dict(item) for item in data
                }
        except (json.JSONDecodeError, IOError, KeyError):
            # Fallback to empty if file is corrupt or unreadable
            self._cache = {}

    def _save_to_file(self) -> None:
        """Saves current memory cache to the JSON file using an atomic write."""
        data = [alarm.to_dict() for alarm in self._cache.values()]
        
        # Write to temp file then rename it to achieve atomic write (prevents corruption)
        dir_name = os.path.dirname(os.path.abspath(self.file_path))
        os.makedirs(dir_name, exist_ok=True)
        
        fd, temp_path = tempfile.mkstemp(dir=dir_name, prefix="alarms_tmp_", suffix=".json")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4)
            # Atomic replace
            if os.path.exists(self.file_path):
                os.replace(temp_path, self.file_path)
            else:
                os.rename(temp_path, self.file_path)
        except Exception as e:
            if os.path.exists(temp_path):
                os.remove(temp_path)
            raise PersistenceWriteError(f"Failed to write alarms persistence file: {e}") from e

    def save(self, alarm: Alarm) -> None:
        """Saves or updates an alarm in cache and persists to disk."""
        # Always reload from file first to sync changes from external CLI runs
        self._load_from_file()
        self._cache[alarm.id] = alarm
        self._save_to_file()

    def get_all(self) -> List[Alarm]:
        """Gets all alarms, synced from disk."""
        self._load_from_file()
        return list(self._cache.values())

    def get_by_id(self, alarm_id: str) -> Optional[Alarm]:
        """Gets an alarm by ID, synced from disk."""
        self._load_from_file()
        return self._cache.get(alarm_id)

    def delete(self, alarm_id: str) -> bool:
        """Deletes an alarm by ID and persists changes."""
        self._load_from_file()
        if alarm_id in self._cache:
            del self._cache[alarm_id]
            self._save_to_file()
            return True
        return False
