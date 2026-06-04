import datetime
from typing import List, Optional
from zoneinfo import ZoneInfo

import dateparser
from alarm_clock.domain.exceptions import InvalidAlarmTimeError
from alarm_clock.domain.models import Alarm
from alarm_clock.use_cases.ports.repository import AlarmRepository


class AddAlarmUseCase:
    """Business logic for parsing and creating a new alarm using natural language."""

    def __init__(self, repository: AlarmRepository, default_timezone_str: str = "Asia/Kolkata") -> None:
        self.repository: AlarmRepository = repository
        self.default_timezone_str: str = default_timezone_str

    def execute(
        self,
        time_str: str,
        title: str = "Alarm",
        description: Optional[str] = None,
        is_recurring: bool = True,
        timezone: Optional[str] = None,
        tags: Optional[List[str]] = None,
    ) -> Alarm:
        """
        Parses time string (natural language or standard 24-hr format),
        resolves timezone offsets, instantiates and registers the Alarm entity.
        
        Raises InvalidAlarmTimeError if the input cannot be parsed.
        """
        target_tz = timezone or self.default_timezone_str
        
        try:
            # Determine current anchor time in the target timezone
            now_in_tz = datetime.datetime.now(ZoneInfo(target_tz))
        except Exception as e:
            raise InvalidAlarmTimeError(time_str, f"Invalid timezone '{target_tz}': {e}") from e

        settings = {
            "RELATIVE_BASE": now_in_tz.replace(tzinfo=None),
            "TIMEZONE": target_tz,
            "RETURN_AS_TIMEZONE_AWARE": True,
            "PREFER_DATES_FROM": "future",
        }

        # Dateparser handles: "in 10 minutes", "tomorrow 7:30am", "next monday 8am", "08:30"
        parsed_dt = dateparser.parse(time_str, settings=settings)
        if not parsed_dt:
            raise InvalidAlarmTimeError(time_str, "Could not resolve natural language expression to date/time")

        alarm_time = parsed_dt.time()

        # Senior Touch: If a user specifies a relative keyword (e.g. "in 10 mins") or specific day
        # and has not explicitly set recurring to true, default recurring to False to feel like a real clock.
        is_relative = any(
            word in time_str.lower()
            for word in ["in ", "minutes", "hours", "days", "tomorrow", "next", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
        )
        
        # If it's relative and we didn't get an explicit override, default is_recurring = False
        final_recurring = is_recurring
        if is_relative and is_recurring:
            # If the user called via CLI without setting `--once`, let's check
            # if we should default relative offsets to single-run.
            final_recurring = False

        alarm = Alarm(
            time=alarm_time,
            title=title,
            description=description,
            is_recurring=final_recurring,
            timezone=timezone,
            tags=tags,
        )

        self.repository.save(alarm)
        return alarm
