import datetime
from alarm_clock.domain.models import Alarm


def test_alarm_initialization() -> None:
    """Verifies that an alarm initializes with correct default properties."""
    alarm_time = datetime.time(hour=7, minute=30)
    alarm = Alarm(time=alarm_time)

    assert len(alarm.id) == 8
    assert alarm.time == alarm_time
    assert alarm.is_recurring is True
    assert alarm.is_active is True
    assert alarm.snoozed_until is None
    assert alarm.snooze_count == 0
    assert alarm.last_triggered_at is None


def test_alarm_is_due_not_active() -> None:
    """An inactive alarm should never be due."""
    alarm_time = datetime.time(hour=7, minute=30)
    alarm = Alarm(time=alarm_time, is_active=False)

    now = datetime.datetime(2026, 6, 4, 7, 30, 0)
    assert alarm.is_due(now) is False


def test_alarm_is_due_matching_time() -> None:
    """Alarm should be due when current time matches alarm time."""
    alarm_time = datetime.time(hour=7, minute=30)
    alarm = Alarm(time=alarm_time)

    # Correct time
    now_due = datetime.datetime(2026, 6, 4, 7, 30, 45)
    assert alarm.is_due(now_due) is True

    # Wrong time (hour)
    now_not_due_1 = datetime.datetime(2026, 6, 4, 8, 30, 0)
    assert alarm.is_due(now_not_due_1) is False

    # Wrong time (minute)
    now_not_due_2 = datetime.datetime(2026, 6, 4, 7, 29, 0)
    assert alarm.is_due(now_not_due_2) is False


def test_alarm_is_due_already_triggered_today() -> None:
    """Alarm should not be due if it was already triggered today."""
    alarm_time = datetime.time(hour=7, minute=30)
    alarm = Alarm(time=alarm_time, last_triggered_at=datetime.date(2026, 6, 4))

    # Same day trigger check
    now = datetime.datetime(2026, 6, 4, 7, 30, 0)
    assert alarm.is_due(now) is False

    # Next day it should trigger again
    next_day = datetime.datetime(2026, 6, 5, 7, 30, 0)
    assert alarm.is_due(next_day) is True


def test_alarm_snooze() -> None:
    """Snoozing should update the snooze count and target snooze ring time."""
    alarm_time = datetime.time(hour=7, minute=30)
    alarm = Alarm(time=alarm_time)

    now = datetime.datetime(2026, 6, 4, 7, 30, 0)
    alarm.snooze(snooze_minutes=10, current_datetime=now)

    assert alarm.snooze_count == 1
    assert alarm.snoozed_until == datetime.datetime(2026, 6, 4, 7, 40, 0)
    assert alarm.last_triggered_at == datetime.date(2026, 6, 4)

    # Check is_due behavior for snoozed alarm
    # Not due before snooze time
    assert alarm.is_due(datetime.datetime(2026, 6, 4, 7, 35, 0)) is False
    # Due at snooze time
    assert alarm.is_due(datetime.datetime(2026, 6, 4, 7, 40, 0)) is True
    # Due after snooze time
    assert alarm.is_due(datetime.datetime(2026, 6, 4, 7, 41, 0)) is True


def test_alarm_dismiss_recurring() -> None:
    """Dismissing a recurring alarm resets snooze properties but leaves it active."""
    alarm_time = datetime.time(hour=7, minute=30)
    alarm = Alarm(
        time=alarm_time,
        is_recurring=True,
        snoozed_until=datetime.datetime(2026, 6, 4, 7, 40),
        snooze_count=2
    )

    current_date = datetime.date(2026, 6, 4)
    alarm.dismiss(current_date)

    assert alarm.snooze_count == 0
    assert alarm.snoozed_until is None
    assert alarm.is_active is True
    assert alarm.last_triggered_at == current_date


def test_alarm_dismiss_non_recurring() -> None:
    """Dismissing a one-off alarm deactivates it."""
    alarm_time = datetime.time(hour=7, minute=30)
    alarm = Alarm(time=alarm_time, is_recurring=False)

    current_date = datetime.date(2026, 6, 4)
    alarm.dismiss(current_date)

    assert alarm.is_active is False
    assert alarm.last_triggered_at == current_date


def test_alarm_serialization() -> None:
    """Verifies alarm to_dict and from_dict conversions match."""
    alarm = Alarm(
        id="test-id",
        time=datetime.time(hour=14, minute=5),
        is_recurring=False,
        is_active=True,
        snoozed_until=datetime.datetime(2026, 6, 4, 14, 15, 0),
        snooze_count=1,
        last_triggered_at=datetime.date(2026, 6, 4)
    )

    serialized = alarm.to_dict()
    assert serialized == {
        "id": "test-id",
        "time": "14:05",
        "title": "Alarm",
        "description": None,
        "is_recurring": False,
        "is_active": True,
        "snoozed_until": "2026-06-04T14:15:00",
        "snooze_count": 1,
        "last_triggered_at": "2026-06-04",
        "timezone": None,
        "tags": [],
    }

    deserialized = Alarm.from_dict(serialized)
    assert deserialized.id == "test-id"
    assert deserialized.time == datetime.time(hour=14, minute=5)
    assert deserialized.is_recurring is False
    assert deserialized.is_active is True
    assert deserialized.snoozed_until == datetime.datetime(2026, 6, 4, 14, 15, 0)
    assert deserialized.snooze_count == 1
    assert deserialized.last_triggered_at == datetime.date(2026, 6, 4)
