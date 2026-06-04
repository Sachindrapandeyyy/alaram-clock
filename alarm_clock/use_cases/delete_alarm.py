from alarm_clock.domain.exceptions import AlarmNotFoundError
from alarm_clock.use_cases.ports.repository import AlarmRepository


class DeleteAlarmUseCase:
    """Business logic for deleting an existing alarm, verifying existence constraint."""

    def __init__(self, repository: AlarmRepository) -> None:
        self.repository: AlarmRepository = repository

    def execute(self, alarm_id: str) -> None:
        """
        Deletes an alarm by ID.
        Raises AlarmNotFoundError if the alarm does not exist.
        """
        success = self.repository.delete(alarm_id)
        if not success:
            raise AlarmNotFoundError(alarm_id)
