import datetime
import os
import pytest
from alarm_clock.adapters.json_repository import JsonAlarmRepository
from alarm_clock.domain.exceptions import InvalidAlarmTimeError, AlarmNotFoundError
from alarm_clock.domain.models import Alarm
from alarm_clock.use_cases.add_alarm import AddAlarmUseCase
from alarm_clock.use_cases.delete_alarm import DeleteAlarmUseCase
from alarm_clock.use_cases.list_alarms import ListAlarmsUseCase
from alarm_clock.use_cases.ports.notifier import AlarmNotifier
from alarm_clock.use_cases.trigger_alarm import TriggerAlarmUseCase
from alarm_clock.use_cases.search_alarms import SearchAlarmsUseCase
from alarm_clock.use_cases.get_stats import GetAlarmStatsUseCase
from alarm_clock.use_cases.import_export import ExportAlarmsUseCase, ImportAlarmsUseCase


class MockNotifier(AlarmNotifier):
    """Mock notifier for testing without running background loops or actual audio."""

    def __init__(self, response_action: str = "d") -> None:
        self.response_action: str = response_action
        self.rung_alarms: list[Alarm] = []

    def ring(self, alarm: Alarm) -> str:
        self.rung_alarms.append(alarm)
        return self.response_action


def test_add_alarm_use_case(tmp_path) -> None:
    """Verifies that adding a valid alarm saves it and parsing works (including natural language)."""
    db_file = tmp_path / "test_alarms.json"
    repository = JsonAlarmRepository(file_path=str(db_file))
    use_case = AddAlarmUseCase(repository, default_timezone_str="Asia/Kolkata")

    # 1. Standard format HH:MM
    alarm1 = use_case.execute("08:15", title="Work Standup", is_recurring=True)
    assert alarm1.time == datetime.time(hour=8, minute=15)
    assert alarm1.title == "Work Standup"
    assert alarm1.is_recurring is True
    assert len(repository.get_all()) == 1

    # 2. Natural language parsing: "in 10 minutes" should default to one-off alarm
    alarm2 = use_case.execute("in 10 minutes", title="Coffee Break")
    assert alarm2.title == "Coffee Break"
    assert alarm2.is_recurring is False  # Correctly resolved as one-off due to relative statement

    # 3. Timezone specified
    alarm3 = use_case.execute("09:00", title="NY Synch", timezone="America/New_York")
    assert alarm3.timezone == "America/New_York"

    # 4. Invalid expressions
    with pytest.raises(InvalidAlarmTimeError):
        use_case.execute("sometime later")


def test_list_alarms_use_case(tmp_path) -> None:
    """Verifies that listing alarms returns them sorted chronologically and supports tag filtering."""
    db_file = tmp_path / "test_alarms.json"
    repository = JsonAlarmRepository(file_path=str(db_file))
    
    repository.save(Alarm(time=datetime.time(hour=18, minute=0), id="eve", tags=["home", "evening"]))
    repository.save(Alarm(time=datetime.time(hour=6, minute=0), id="morn", tags=["work", "morning"]))
    repository.save(Alarm(time=datetime.time(hour=12, minute=0), id="noon", tags=["work", "lunch"]))

    use_case = ListAlarmsUseCase(repository)
    
    # Unfiltered
    sorted_alarms = use_case.execute()
    assert len(sorted_alarms) == 3
    assert sorted_alarms[0].id == "morn"
    assert sorted_alarms[1].id == "noon"
    assert sorted_alarms[2].id == "eve"

    # Filtered by tag 'work'
    work_alarms = use_case.execute(tag="work")
    assert len(work_alarms) == 2
    assert work_alarms[0].id == "morn"
    assert work_alarms[1].id == "noon"


def test_delete_alarm_use_case(tmp_path) -> None:
    """Verifies deleting an alarm executes correctly through the usecase."""
    db_file = tmp_path / "test_alarms.json"
    repository = JsonAlarmRepository(file_path=str(db_file))
    alarm = Alarm(time=datetime.time(hour=8, minute=0), id="del-me")
    repository.save(alarm)

    use_case = DeleteAlarmUseCase(repository)
    use_case.execute("del-me")
    
    with pytest.raises(AlarmNotFoundError):
        use_case.execute("del-me")


def test_search_alarms_use_case(tmp_path) -> None:
    """Verifies search usecase filters matches by ID, title, description, and tags."""
    db_file = tmp_path / "test_alarms.json"
    repository = JsonAlarmRepository(file_path=str(db_file))
    
    a1 = Alarm(time=datetime.time(hour=7, minute=0), title="Morning Gym", description="Upper body day", tags=["gym", "health"])
    a2 = Alarm(time=datetime.time(hour=9, minute=0), title="Weekly Standup", description="Status reporting", tags=["work"])
    repository.save(a1)
    repository.save(a2)

    search = SearchAlarmsUseCase(repository)

    # 1. Match title
    matches = search.execute("gym")
    assert len(matches) == 1
    assert matches[0].title == "Morning Gym"

    # 2. Match description
    matches = search.execute("reporting")
    assert len(matches) == 1
    assert matches[0].title == "Weekly Standup"

    # 3. Match tag
    matches = search.execute("gym")
    assert len(matches) == 1

    # 4. No matches
    matches = search.execute("dinner")
    assert len(matches) == 0


def test_get_stats_use_case(tmp_path) -> None:
    """Verifies stats calculations for total, active, triggered, and snoozed numbers."""
    db_file = tmp_path / "test_alarms.json"
    repository = JsonAlarmRepository(file_path=str(db_file))
    
    # 1. Recurring and active
    a1 = Alarm(time=datetime.time(hour=8, minute=0), is_recurring=True, is_active=True, id="a1")
    # 2. Already triggered today
    a2 = Alarm(time=datetime.time(hour=9, minute=0), is_recurring=True, is_active=True, id="a2", last_triggered_at=datetime.date(2026, 6, 4))
    # 3. Currently snoozed
    a3 = Alarm(time=datetime.time(hour=10, minute=0), is_recurring=False, is_active=True, id="a3", snoozed_until=datetime.datetime(2026, 6, 4, 10, 15))
    
    repository.save(a1)
    repository.save(a2)
    repository.save(a3)

    use_case = GetAlarmStatsUseCase(repository, default_timezone_str="Asia/Kolkata")
    now = datetime.datetime(2026, 6, 4, 10, 0, 0)
    stats = use_case.execute(now)

    assert stats["total_alarms"] == 3
    assert stats["recurring_alarms"] == 2
    assert stats["active_alarms"] == 3
    assert stats["triggered_today"] == 1  # alarm a2 triggered today
    assert stats["snoozed_today"] == 1  # alarm a3 snoozed until 10:15


def test_import_export_use_case(tmp_path) -> None:
    """Verifies backup exporting and importing correctly merges alarms."""
    db_file = tmp_path / "test_alarms.json"
    repository = JsonAlarmRepository(file_path=str(db_file))
    
    a1 = Alarm(time=datetime.time(hour=8, minute=0), title="Workout", id="a1")
    repository.save(a1)

    export_path = tmp_path / "backup.json"
    export_use_case = ExportAlarmsUseCase(repository)
    export_use_case.execute(str(export_path))

    assert os.path.exists(export_path)

    # Clear repository
    repository.delete("a1")
    assert len(repository.get_all()) == 0

    # Import
    import_use_case = ImportAlarmsUseCase(repository)
    count = import_use_case.execute(str(export_path))

    assert count == 1
    assert len(repository.get_all()) == 1
    assert repository.get_by_id("a1").title == "Workout"


def test_trigger_alarm_use_case_timezone_offset(tmp_path) -> None:
    """Verifies that alarms trigger correctly based on target timezone settings."""
    db_file = tmp_path / "test_alarms.json"
    repository = JsonAlarmRepository(file_path=str(db_file))
    
    # Alarm set for 08:30 in America/New_York
    alarm = Alarm(time=datetime.time(hour=8, minute=30), title="NY Work Sync", timezone="America/New_York", id="ny-sync")
    repository.save(alarm)

    notifier = MockNotifier()
    use_case = TriggerAlarmUseCase(repository, notifier, default_timezone_str="Asia/Kolkata")

    # Time in Kolkata is 19:00 on June 4 (which is 09:30 AM in NY) -> Not due (alarm was for 8:30 NY)
    not_due_kolkata = datetime.datetime(2026, 6, 4, 19, 0, 0)
    triggered = use_case.execute(not_due_kolkata)
    assert len(triggered) == 0

    # Time in Kolkata is 18:00 on June 4 (which is 08:30 AM in NY) -> Due!
    due_kolkata = datetime.datetime(2026, 6, 4, 18, 0, 0)
    triggered = use_case.execute(due_kolkata)
    assert len(triggered) == 1
    assert triggered[0] == "ny-sync"
