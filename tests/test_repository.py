import datetime
import json
import os
import pytest
from alarm_clock.adapters.json_repository import JsonAlarmRepository
from alarm_clock.domain.models import Alarm


def test_repository_creates_file_if_missing(tmp_path) -> None:
    """The repository should create an empty JSON file if it does not exist."""
    db_file = tmp_path / "test_alarms.json"
    assert not os.path.exists(db_file)

    repository = JsonAlarmRepository(file_path=str(db_file))
    assert os.path.exists(db_file)
    assert repository.get_all() == []


def test_repository_save_and_retrieve(tmp_path) -> None:
    """The repository should correctly save and retrieve alarms."""
    db_file = tmp_path / "test_alarms.json"
    repository = JsonAlarmRepository(file_path=str(db_file))

    alarm1 = Alarm(time=datetime.time(hour=8, minute=0), id="alarm-01")
    alarm2 = Alarm(time=datetime.time(hour=9, minute=30), id="alarm-02")

    repository.save(alarm1)
    repository.save(alarm2)

    # Check cache retrieved
    all_alarms = repository.get_all()
    assert len(all_alarms) == 2
    assert any(a.id == "alarm-01" for a in all_alarms)
    assert any(a.id == "alarm-02" for a in all_alarms)

    # Instantiate new repository to test reading from disk
    new_repo = JsonAlarmRepository(file_path=str(db_file))
    disk_alarms = new_repo.get_all()
    assert len(disk_alarms) == 2
    assert new_repo.get_by_id("alarm-01").time == datetime.time(hour=8, minute=0)


def test_repository_delete(tmp_path) -> None:
    """The repository should correctly delete an alarm and update the file."""
    db_file = tmp_path / "test_alarms.json"
    repository = JsonAlarmRepository(file_path=str(db_file))

    alarm = Alarm(time=datetime.time(hour=8, minute=0), id="alarm-01")
    repository.save(alarm)
    assert len(repository.get_all()) == 1

    # Successful delete
    deleted = repository.delete("alarm-01")
    assert deleted is True
    assert len(repository.get_all()) == 0

    # Unsuccessful delete
    deleted_again = repository.delete("alarm-01")
    assert deleted_again is False


def test_repository_handles_corrupted_file(tmp_path) -> None:
    """The repository should handle corrupted JSON files by fallback to empty dict."""
    db_file = tmp_path / "corrupted_alarms.json"
    with open(db_file, "w", encoding="utf-8") as f:
        f.write("invalid json contents")

    repository = JsonAlarmRepository(file_path=str(db_file))
    assert repository.get_all() == []
