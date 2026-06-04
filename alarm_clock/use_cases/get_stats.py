import datetime
from typing import Any, Dict
from zoneinfo import ZoneInfo
from alarm_clock.use_cases.ports.repository import AlarmRepository


class GetAlarmStatsUseCase:
    """Business logic for aggregating alarm usage and state statistics."""

    def __init__(self, repository: AlarmRepository, default_timezone_str: str = "Asia/Kolkata") -> None:
        self.repository: AlarmRepository = repository
        self.default_timezone_str: str = default_timezone_str

    def execute(self, current_datetime: datetime.datetime) -> Dict[str, Any]:
        """
        Gathers and aggregates statistical counters for all alarms.
        Uses current_datetime to determine 'today' boundary.
        """
        alarms = self.repository.get_all()
        
        # Localize current_datetime to check today's date
        curr_aware = current_datetime
        if curr_aware.tzinfo is None:
            curr_aware = curr_aware.replace(tzinfo=ZoneInfo(self.default_timezone_str))
            
        today_date = curr_aware.date()

        total = len(alarms)
        recurring = sum(1 for a in alarms if a.is_recurring)
        active = sum(1 for a in alarms if a.is_active)
        
        # Triggered today: last_triggered_at is today
        triggered_today = sum(1 for a in alarms if a.last_triggered_at == today_date)
        
        # Snoozed today: currently snoozed or was snoozed today
        snoozed_today = sum(
            1 for a in alarms 
            if a.snoozed_until is not None or (a.last_triggered_at == today_date and a.snooze_count > 0)
        )

        return {
            "total_alarms": total,
            "recurring_alarms": recurring,
            "active_alarms": active,
            "triggered_today": triggered_today,
            "snoozed_today": snoozed_today,
        }
