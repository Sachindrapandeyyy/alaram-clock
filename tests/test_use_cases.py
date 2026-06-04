import datetime
import pytest
from alarm_clock.adapters.json_repository import JsonAlarmRepository
from alarm_clock.domain.exceptions import InvalidAlarmTimeError, AlarmNotFoundError
from alarm_clock.domain.models import Alarm
from alarm_clock.use_cases.add_alarm import AddAlarmUseCase
from alarm_clock.use_cases.delete_alarm import DeleteAlarmUseCase
from alarm_clock.use_cases.list_alarms import ListAlarmsUseCase
from alarm_clock.use_cases.ports.notifier import AlarmNotifier
from alarm_clock.use_cases.trigger_alarm import TriggerAlarmUseCase


class MockNotifier(AlarmNotifier):
    """Mock notifier for testing without running background loops or actual audio."""

    def __init__(self, response_action: str = "d") -> None:
        self.response_action: str = response_action
        self.rung_alarms: list[Alarm] = []

    def ring(self, alarm: Alarm) -> str:
        self.rung_alarms.append(alarm)
        return self.response_action


def test_add_alarm_use_case(tmp_path) -> None:
    """Verifies that adding a valid alarm saves it and parsing works."""
    db_file = tmp_path / "test_alarms.json"
    repository = JsonAlarmRepository(file_path=str(db_file))
    use_case = AddAlarmUseCase(repository)

    # Valid alarm
    alarm = use_case.execute("08:15", is_recurring=True)
    assert alarm.time == datetime.time(hour=8, minute=15)
    assert alarm.is_recurring is True
    assert len(repository.get_all()) == 1

    # Invalid format hours
    with pytest.raises(InvalidAlarmTimeError):
        use_case.execute("25:00")

    # Invalid format format
    with pytest.raises(InvalidAlarmTimeError):
        use_case.execute("8-15")


def test_list_alarms_use_case(tmp_path) -> None:
    """Verifies that listing alarms returns them sorted chronologically."""
    db_file = tmp_path / "test_alarms.json"
    repository = JsonAlarmRepository(file_path=str(db_file))
    
    repository.save(Alarm(time=datetime.time(hour=18, minute=0), id="eve"))
    repository.save(Alarm(time=datetime.time(hour=6, minute=0), id="morn"))
    repository.save(Alarm(time=datetime.time(hour=12, minute=0), id="noon"))

    use_case = ListAlarmsUseCase(repository)
    sorted_alarms = use_case.execute()

    assert len(sorted_alarms) == 3
    assert sorted_alarms[0].id == "morn"
    assert sorted_alarms[1].id == "noon"
    assert sorted_alarms[2].id == "eve"


def test_delete_alarm_use_case(tmp_path) -> None:
    """Verifies deleting an alarm executes correctly through the use case."""
    db_file = tmp_path / "test_alarms.json"
    repository = JsonAlarmRepository(file_path=str(db_file))
    alarm = Alarm(time=datetime.time(hour=8, minute=0), id="del-me")
    repository.save(alarm)

    use_case = DeleteAlarmUseCase(repository)
    # Succeeds silently on deletion of existing alarm
    use_case.execute("del-me")
    
    # Raises AlarmNotFoundError on deletion of non-existent alarm
    with pytest.raises(AlarmNotFoundError):
        use_case.execute("del-me")


def test_trigger_alarm_use_case_snooze(tmp_path) -> None:
    """Verifies triggering an alarm and selecting snooze updates repository state."""
    db_file = tmp_path / "test_alarms.json"
    repository = JsonAlarmRepository(file_path=str(db_file))
    alarm = Alarm(time=datetime.time(hour=8, minute=0), id="alarm-snooze")
    repository.save(alarm)

    notifier = MockNotifier(response_action="s")
    use_case = TriggerAlarmUseCase(repository, notifier, snooze_minutes=10)

    # Not time yet
    not_due_time = datetime.datetime(2026, 6, 4, 7, 59, 0)
    triggered = use_case.execute(not_due_time)
    assert len(triggered) == 0
    assert len(notifier.rung_alarms) == 0

    # Due time
    due_time = datetime.datetime(2026, 6, 4, 8, 0, 0)
    triggered = use_case.execute(due_time)
    assert len(triggered) == 1
    assert triggered[0] == "alarm-snooze"
    assert len(notifier.rung_alarms) == 1

    # Verify state in repository has updated to snoozed
    updated_alarm = repository.get_by_id("alarm-snooze")
    assert updated_alarm.snooze_count == 1
    assert updated_alarm.snoozed_until == datetime.datetime(2026, 6, 4, 8, 10, 0)


def test_trigger_alarm_use_case_dismiss(tmp_path) -> None:
    """Verifies triggering an alarm and selecting dismiss resets/deactivates appropriately."""
    db_file = tmp_path / "test_alarms.json"
    repository = JsonAlarmRepository(file_path=str(db_file))
    
    # 1. Recurring alarm
    alarm_rec = Alarm(time=datetime.time(hour=8, minute=0), id="alarm-rec", is_recurring=True)
    # 2. One-off alarm
    alarm_once = Alarm(time=datetime.time(hour=8, minute=0), id="alarm-once", is_recurring=False)
    
    repository.save(alarm_rec)
    repository.save(alarm_once)

    notifier = MockNotifier(response_action="d")
    use_case = TriggerAlarmUseCase(repository, notifier)

    due_time = datetime.datetime(2026, 6, 4, 8, 0, 0)
    triggered = use_case.execute(due_time)
    
    assert len(triggered) == 2
    
    # Verify state of recurring alarm in database
    updated_rec = repository.get_by_id("alarm-rec")
    assert updated_rec.is_active is True
    assert updated_rec.last_triggered_at == datetime.date(2026, 6, 4)
    assert updated_rec.snoozed_until is None

    # Verify state of one-off alarm in database (deactivated)
    updated_once = repository.get_by_id("alarm-once")
    assert updated_once.is_active is False
    assert updated_once.last_triggered_at == datetime.date(2026, 6, 4)
