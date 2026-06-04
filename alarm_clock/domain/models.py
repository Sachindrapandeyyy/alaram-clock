import datetime
from typing import Any, Dict, Optional
import uuid


class Alarm:
    """Domain representation of an Alarm."""

    def __init__(
        self,
        time: datetime.time,
        is_recurring: bool = True,
        is_active: bool = True,
        id: Optional[str] = None,
        snoozed_until: Optional[datetime.datetime] = None,
        snooze_count: int = 0,
        last_triggered_at: Optional[datetime.date] = None,
    ) -> None:
        self.id: str = id or str(uuid.uuid4())[:8]  # Short unique identifier
        self.time: datetime.time = time
        self.is_recurring: bool = is_recurring
        self.is_active: bool = is_active
        self.snoozed_until: Optional[datetime.datetime] = snoozed_until
        self.snooze_count: int = snooze_count
        self.last_triggered_at: Optional[datetime.date] = last_triggered_at

    def is_due(self, current_datetime: datetime.datetime) -> bool:
        """Determines if the alarm is currently due to ring."""
        if not self.is_active:
            return False

        # If alarm is currently snoozed, check the snooze trigger time
        if self.snoozed_until is not None:
            return current_datetime >= self.snoozed_until

        current_time = current_datetime.time()
        current_date = current_datetime.date()

        # Check if the time matches (hour and minute)
        time_matches = (
            current_time.hour == self.time.hour
            and current_time.minute == self.time.minute
        )

        if not time_matches:
            return False

        # Check if it was already triggered today
        if self.last_triggered_at == current_date:
            return False

        return True

    def snooze(self, snooze_minutes: int, current_datetime: datetime.datetime) -> None:
        """Snoozes the alarm by setting the snoozed_until time."""
        self.snoozed_until = current_datetime + datetime.timedelta(minutes=snooze_minutes)
        self.snooze_count += 1
        self.last_triggered_at = current_datetime.date()

    def dismiss(self, current_date: datetime.date) -> None:
        """Dismisses the alarm, resetting the snooze state and active state if not recurring."""
        self.snoozed_until = None
        self.snooze_count = 0
        self.last_triggered_at = current_date
        if not self.is_recurring:
            self.is_active = False

    def to_dict(self) -> Dict[str, Any]:
        """Serializes the Alarm object to a dictionary."""
        return {
            "id": self.id,
            "time": self.time.strftime("%H:%M"),
            "is_recurring": self.is_recurring,
            "is_active": self.is_active,
            "snoozed_until": self.snoozed_until.isoformat() if self.snoozed_until else None,
            "snooze_count": self.snooze_count,
            "last_triggered_at": self.last_triggered_at.isoformat() if self.last_triggered_at else None,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Alarm":
        """Deserializes a dictionary into an Alarm object."""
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
            is_recurring=data.get("is_recurring", True),
            is_active=data.get("is_active", True),
            snoozed_until=snoozed_until,
            snooze_count=data.get("snooze_count", 0),
            last_triggered_at=last_triggered_at,
        )

    def __repr__(self) -> str:
        status = "Active" if self.is_active else "Inactive"
        recurring = "Recurring" if self.is_recurring else "Once"
        snooze_info = f", Snoozed until {self.snoozed_until.strftime('%H:%M')}" if self.snoozed_until else ""
        return f"Alarm(id={self.id}, time={self.time.strftime('%H:%M')}, status={status}, mode={recurring}{snooze_info})"
