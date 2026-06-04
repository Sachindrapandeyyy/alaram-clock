from abc import ABC, abstractmethod
from typing import List, Optional
from alarm_clock.domain.models import Alarm


class AlarmRepository(ABC):
    """Port for persistence. Defines how Alarms are saved and loaded."""

    @abstractmethod
    def save(self, alarm: Alarm) -> None:
        """Saves an alarm. Creates it if it doesn't exist, updates it if it does."""
        pass

    @abstractmethod
    def get_all(self) -> List[Alarm]:
        """Retrieves all alarms."""
        pass

    @abstractmethod
    def get_by_id(self, alarm_id: str) -> Optional[Alarm]:
        """Retrieves a specific alarm by its unique identifier."""
        pass

    @abstractmethod
    def delete(self, alarm_id: str) -> bool:
        """Deletes an alarm by its ID. Returns True if deleted, False otherwise."""
        pass
