from abc import ABC, abstractmethod
from alarm_clock.domain.models import Alarm


class AlarmNotifier(ABC):
    """Port for notifications. Defines how the application triggers an alarm alert."""

    @abstractmethod
    def ring(self, alarm: Alarm) -> str:
        """
        Triggers the physical sound/notification and visually displays the alert.
        Awaits console input and returns:
        - 's' for Snooze
        - 'd' for Dismiss
        """
        pass
