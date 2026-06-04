from typing import List, Optional
from alarm_clock.domain.models import Alarm
from alarm_clock.use_cases.ports.repository import AlarmRepository


class ListAlarmsUseCase:
    """Business logic for listing and sorting all alarms."""

    def __init__(self, repository: AlarmRepository) -> None:
        self.repository: AlarmRepository = repository

    def execute(self, tag: Optional[str] = None) -> List[Alarm]:
        """Retrieves all alarms, optionally filtered by tag, sorted chronologically."""
        alarms = self.repository.get_all()
        if tag:
            t = tag.strip().lower()
            alarms = [a for a in alarms if any(t in existing_tag.lower() for existing_tag in a.tags)]
        # Sort alarms by time (hour, minute)
        return sorted(alarms, key=lambda a: (a.time.hour, a.time.minute))
