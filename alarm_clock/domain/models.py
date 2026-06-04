import datetime
from typing import Any, Dict, List, Optional
import uuid
from zoneinfo import ZoneInfo


class Alarm:
    """Domain representation of an Alarm with support for timezones, tags, and metadata."""

    def __init__(
        self,
        time: datetime.time,
        title: str = "Alarm",
        description: Optional[str] = None,
        is_recurring: bool = True,
        is_active: bool = True,
        id: Optional[str] = None,
        snoozed_until: Optional[datetime.datetime] = None,
        snooze_count: int = 0,
        last_triggered_at: Optional[datetime.date] = None,
        timezone: Optional[str] = None,
        tags: Optional[List[str]] = None,
    ) -> None:
        self.id: str = id or str(uuid.uuid4())[:8]
        self.time: datetime.time = time
        self.title: str = title
        self.description: Optional[str] = description
        self.is_recurring: bool = is_recurring
        self.is_active: bool = is_active
        self.snoozed_until: Optional[datetime.datetime] = snoozed_until
        self.snooze_count: int = snooze_count
        self.last_triggered_at: Optional[datetime.date] = last_triggered_at
        self.timezone: Optional[str] = timezone
        self.tags: List[str] = tags or []

    def is_due(self, current_datetime: datetime.datetime, default_timezone_str: str = "Asia/Kolkata") -> bool:
        """
        Determines if the alarm is currently due to ring, standardizing timezones.
        """
        if not self.is_active:
            return False

        # Localize current_datetime to default timezone if naive
        curr_aware = current_datetime
        if curr_aware.tzinfo is None:
            curr_aware = curr_aware.replace(tzinfo=ZoneInfo(default_timezone_str))

        # 1. If alarm is currently snoozed, check absolute trigger time
        if self.snoozed_until is not None:
            snoozed_aware = self.snoozed_until
            if snoozed_aware.tzinfo is None:
                # Assume snooze time was computed in default timezone or same timezone
                snoozed_aware = snoozed_aware.replace(tzinfo=ZoneInfo(default_timezone_str))
            return curr_aware >= snoozed_aware

        # 2. Check time match in target timezone
        alarm_tz_str = self.timezone or default_timezone_str
        try:
            curr_in_alarm_tz = curr_aware.astimezone(ZoneInfo(alarm_tz_str))
        except Exception:
            # Fallback to system time if zone lookup fails
            curr_in_alarm_tz = curr_aware

        current_time_in_tz = curr_in_alarm_tz.time()
        current_date_in_tz = curr_in_alarm_tz.date()

        # Check if hour and minute matches
        time_matches = (
            current_time_in_tz.hour == self.time.hour
            and current_time_in_tz.minute == self.time.minute
        )

        if not time_matches:
            return False

        # Check if it was already triggered today in that target timezone
        if self.last_triggered_at == current_date_in_tz:
            return False

        return True

    def snooze(self, snooze_minutes: int, current_datetime: datetime.datetime) -> None:
        """Snoozes the alarm by setting the snoozed_until target time."""
        self.snoozed_until = current_datetime + datetime.timedelta(minutes=snooze_minutes)
        self.snooze_count += 1
        # Record trigger date to prevent double ring on original time block
        self.last_triggered_at = current_datetime.date()

    def dismiss(self, current_date: datetime.date) -> None:
        """Dismisses the alarm, resetting snooze states."""
        self.snoozed_until = None
        self.snooze_count = 0
        self.last_triggered_at = current_date
        if not self.is_recurring:
            self.is_active = False

    def to_dict(self) -> Dict[str, Any]:
        """Serializes the Alarm to a dictionary, capturing all senior metadata."""
        return {
            "id": self.id,
            "time": self.time.strftime("%H:%M"),
            "title": self.title,
            "description": self.description,
            "is_recurring": self.is_recurring,
            "is_active": self.is_active,
            "snoozed_until": self.snoozed_until.isoformat() if self.snoozed_until else None,
            "snooze_count": self.snooze_count,
            "last_triggered_at": self.last_triggered_at.isoformat() if self.last_triggered_at else None,
            "timezone": self.timezone,
            "tags": self.tags,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Alarm":
        """Deserializes a dictionary into an Alarm object, maintaining fallbacks."""
        time_parts = [int(p) for p in data["time"].split(":")]
        alarm_time = datetime.time(hour=time_parts[0], minute=time_parts[1])

        snoozed_until = None
        if data.get("snoozed_until"):
            snoozed_until = datetime.datetime.fromisoformat(data["snoozed_until"])

        last_triggered_at = None
        if data.get("last_triggered_at"):
            last_triggered_at = datetime.date.fromisoformat(data["last_triggered_at"])

        return cls(
            id=data["id"],
            time=alarm_time,
            title=data.get("title", "Alarm"),
            description=data.get("description"),
            is_recurring=data.get("is_recurring", True),
            is_active=data.get("is_active", True),
            snoozed_until=snoozed_until,
            snooze_count=data.get("snooze_count", 0),
            last_triggered_at=last_triggered_at,
            timezone=data.get("timezone"),
            tags=data.get("tags"),
        )

    def __repr__(self) -> str:
        status = "Active" if self.is_active else "Inactive"
        mode = "Recurring" if self.is_recurring else "Once"
        tz_info = f", TZ: {self.timezone}" if self.timezone else ""
        tags_info = f", Tags: {self.tags}" if self.tags else ""
        return (
            f"Alarm(id={self.id}, title='{self.title}', time={self.time.strftime('%H:%M')}, "
            f"status={status}, mode={mode}{tz_info}{tags_info})"
        )
