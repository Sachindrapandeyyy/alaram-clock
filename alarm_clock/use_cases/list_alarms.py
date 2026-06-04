from typing import List
from alarm_clock.domain.models import Alarm
from alarm_clock.use_cases.ports.repository import AlarmRepository


class ListAlarmsUseCase:
    """Business logic for listing and sorting all alarms."""

    def __init__(self, repository: AlarmRepository) -> None:
        self.repository: AlarmRepository = repository

    def execute(self) -> List[Alarm]:
        """Retrieves all alarms, sorted chronologically by alarm time."""
        alarms = self.repository.get_all()
        # Sort alarms by time (hour, minute)
        return sorted(alarms, key=lambda a: (a.time.hour, a.time.minute))
