import json
import os
from typing import List
from alarm_clock.domain.exceptions import PersistenceWriteError, InvalidAlarmTimeError
from alarm_clock.domain.models import Alarm
from alarm_clock.use_cases.ports.repository import AlarmRepository


class ExportAlarmsUseCase:
    """Business logic for exporting all alarms to a backup JSON file."""

    def __init__(self, repository: AlarmRepository) -> None:
        self.repository: AlarmRepository = repository

    def execute(self, export_path: str) -> None:
        """Retrieves all registered alarms and saves them to the specified export path."""
        try:
            alarms = self.repository.get_all()
            data = [alarm.to_dict() for alarm in alarms]
            
            # Simple directory check and write
            dir_name = os.path.dirname(os.path.abspath(export_path))
            if dir_name:
                os.makedirs(dir_name, exist_ok=True)
                
            with open(export_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4)
        except Exception as e:
            raise PersistenceWriteError(f"Failed to export alarms configuration: {e}") from e


class ImportAlarmsUseCase:
    """Business logic for importing and merging alarms from a backup JSON file."""

    def __init__(self, repository: AlarmRepository) -> None:
        self.repository: AlarmRepository = repository

    def execute(self, import_path: str) -> int:
        """
        Reads backup file, validates entries, deserializes them,
        merges them into repository, and returns count of imported alarms.
        """
        if not os.path.exists(import_path):
            raise FileNotFoundError(f"Backup file '{import_path}' not found.")

        try:
            with open(import_path, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if not content:
                    return 0
                data = json.loads(content)
        except (json.JSONDecodeError, IOError) as e:
            raise ValueError(f"Failed to read backup configuration: {e}") from e

        if not isinstance(data, list):
            raise ValueError("Invalid backup structure. Top-level must be a list of alarms.")

        imported_count = 0
        for idx, item in enumerate(data):
            try:
                # Basic validation checks
                if "time" not in item:
                    raise KeyError("Missing required field: 'time'")
                
                # Check HH:MM structure
                time_parts = item["time"].split(":")
                if len(time_parts) != 2:
                    raise ValueError("Time field must be HH:MM format")

                alarm = Alarm.from_dict(item)
                self.repository.save(alarm)
                imported_count += 1
            except Exception as e:
                # Raise detailed parsing error with record context
                raise ValueError(f"Failed to import alarm record at index {idx}: {e}") from e

        return imported_count
