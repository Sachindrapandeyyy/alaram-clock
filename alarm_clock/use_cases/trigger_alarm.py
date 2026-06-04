import datetime
import logging
from typing import List
from zoneinfo import ZoneInfo
from alarm_clock.domain.models import Alarm
from alarm_clock.use_cases.ports.notifier import AlarmNotifier
from alarm_clock.use_cases.ports.repository import AlarmRepository

logger = logging.getLogger(__name__)


class TriggerAlarmUseCase:
    """Business logic for checking active alarms and triggering those that are due, accounting for timezone offsets."""

    def __init__(
        self,
        repository: AlarmRepository,
        notifier: AlarmNotifier,
        snooze_minutes: int = 5,
        default_timezone_str: str = "Asia/Kolkata",
    ) -> None:
        self.repository: AlarmRepository = repository
        self.notifier: AlarmNotifier = notifier
        self.snooze_minutes: int = snooze_minutes
        self.default_timezone_str: str = default_timezone_str

    def execute(self, current_datetime: datetime.datetime) -> List[str]:
        """
        Scans all alarms, triggers any that are currently due in their respective timezone,
        processes user response (snooze/dismiss), and persists updated states.
        
        Returns a list of alarm IDs that were triggered.
        """
        alarms = self.repository.get_all()
        triggered_ids: List[str] = []

        # Localize current_datetime to ensure comparisons are timezone-aware
        curr_aware = current_datetime
        if curr_aware.tzinfo is None:
            curr_aware = curr_aware.replace(tzinfo=ZoneInfo(self.default_timezone_str))

        for alarm in alarms:
            if alarm.is_due(curr_aware, default_timezone_str=self.default_timezone_str):
                logger.info(
                    f"Triggering alarm: {alarm.id} ('{alarm.title}') set for {alarm.time.strftime('%H:%M')} "
                    f"in zone {alarm.timezone or self.default_timezone_str}"
                )
                triggered_ids.append(alarm.id)
                
                # Ring notifier (sound and console prompt, displays title/desc)
                action = self.notifier.ring(alarm)
                
                if action == "s":
                    # Snooze chosen
                    alarm.snooze(
                        snooze_minutes=self.snooze_minutes,
                        current_datetime=curr_aware,
                    )
                    logger.info(
                        f"Alarm {alarm.id} ('{alarm.title}') snoozed for {self.snooze_minutes} minutes "
                        f"(snooze count: {alarm.snooze_count}, next ring at {alarm.snoozed_until})"
                    )
                else:
                    # Dismiss chosen: resolve today's date in target timezone
                    alarm_tz_str = alarm.timezone or self.default_timezone_str
                    date_in_tz = curr_aware.astimezone(ZoneInfo(alarm_tz_str)).date()
                    
                    alarm.dismiss(current_date=date_in_tz)
                    logger.info(f"Alarm {alarm.id} ('{alarm.title}') dismissed on date {date_in_tz}")

                # Save updated alarm state to persistence
                self.repository.save(alarm)

        return triggered_ids
