import datetime
from alarm_clock.domain.exceptions import InvalidAlarmTimeError
from alarm_clock.domain.models import Alarm
from alarm_clock.use_cases.ports.repository import AlarmRepository


class AddAlarmUseCase:
    """Business logic for adding a new alarm, checking domain constraints."""

    def __init__(self, repository: AlarmRepository) -> None:
        self.repository: AlarmRepository = repository

    def execute(self, time_str: str, is_recurring: bool = True) -> Alarm:
        """
        Parses time string, creates an Alarm entity, and saves it in the repository.
        Throws InvalidAlarmTimeError if parsing fails or time boundaries are violated.
        """
        try:
            parts = time_str.split(":")
            if len(parts) != 2:
                raise ValueError("Format must be HH:MM")
            hour = int(parts[0])
            minute = int(parts[1])
            if not (0 <= hour <= 23) or not (0 <= minute <= 59):
                raise ValueError("Hour must be 0-23, minute 0-59")
            alarm_time = datetime.time(hour=hour, minute=minute)
        except (ValueError, TypeError) as e:
            raise InvalidAlarmTimeError(time_str, message=str(e)) from e

        alarm = Alarm(time=alarm_time, is_recurring=is_recurring)
        self.repository.save(alarm)
        return alarm
