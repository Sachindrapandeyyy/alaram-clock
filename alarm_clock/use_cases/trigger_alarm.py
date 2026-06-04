import datetime
import logging
from typing import List
from alarm_clock.domain.models import Alarm
from alarm_clock.use_cases.ports.notifier import AlarmNotifier
from alarm_clock.use_cases.ports.repository import AlarmRepository

logger = logging.getLogger(__name__)


class TriggerAlarmUseCase:
    """Business logic for checking active alarms and triggering those that are due."""

    def __init__(
        self,
        repository: AlarmRepository,
        notifier: AlarmNotifier,
        snooze_minutes: int = 5,
    ) -> None:
        self.repository: AlarmRepository = repository
        self.notifier: AlarmNotifier = notifier
        self.snooze_minutes: int = snooze_minutes

    def execute(self, current_datetime: datetime.datetime) -> List[str]:
        """
        Scans all alarms, triggers any that are currently due,
        processes user response (snooze/dismiss), and persists updated states.
        
        Returns a list of alarm IDs that were triggered.
        """
        alarms = self.repository.get_all()
        triggered_ids: List[str] = []

        for alarm in alarms:
            if alarm.is_due(current_datetime):
                logger.info(f"Triggering alarm: {alarm.id} set for {alarm.time.strftime('%H:%M')}")
                triggered_ids.append(alarm.id)
                
                # Ring notifier (sound and console prompt)
                action = self.notifier.ring(alarm)
                
                if action == "s":
                    # Snooze chosen
                    alarm.snooze(
                        snooze_minutes=self.snooze_minutes,
                        current_datetime=current_datetime,
                    )
                    logger.info(
                        f"Alarm {alarm.id} snoozed for {self.snooze_minutes} minutes "
                        f"(snooze count: {alarm.snooze_count}, next ring at {alarm.snoozed_until})"
                    )
                else:
                    # Dismiss chosen
                    alarm.dismiss(current_date=current_datetime.date())
                    logger.info(f"Alarm {alarm.id} dismissed at {current_datetime}")

                # Save updated alarm state to persistence
                self.repository.save(alarm)

        return triggered_ids
