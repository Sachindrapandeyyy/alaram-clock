from typing import List
from alarm_clock.domain.models import Alarm
from alarm_clock.use_cases.ports.repository import AlarmRepository


class SearchAlarmsUseCase:
    """Business logic for searching alarms by metadata (title, tags, description, ID)."""

    def __init__(self, repository: AlarmRepository) -> None:
        self.repository: AlarmRepository = repository

    def execute(self, query: str) -> List[Alarm]:
        """
        Filters all alarms based on a text search query.
        Returns matching alarms sorted chronologically.
        """
        if not query:
            return []

        q = query.strip().lower()
        alarms = self.repository.get_all()
        results: List[Alarm] = []

        for alarm in alarms:
            # Check ID match
            if alarm.id.lower() == q:
                results.append(alarm)
                continue

            # Check Title match
            if q in alarm.title.lower():
                results.append(alarm)
                continue

            # Check Description match
            if alarm.description and q in alarm.description.lower():
                results.append(alarm)
                continue

            # Check Tags match
            if any(q in tag.lower() for tag in alarm.tags):
                results.append(alarm)
                continue

        # Sort chronologically by time
        return sorted(results, key=lambda a: (a.time.hour, a.time.minute))
