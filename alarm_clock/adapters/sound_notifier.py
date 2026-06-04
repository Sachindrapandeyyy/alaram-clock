import sys
import threading
import time
from typing import Optional
from alarm_clock.domain.models import Alarm
from alarm_clock.use_cases.ports.notifier import AlarmNotifier

try:
    import winsound
    HAS_WINSOUND = True
except ImportError:
    HAS_WINSOUND = False


class SoundAlarmNotifier(AlarmNotifier):
    """Concrete implementation of AlarmNotifier using Windows winsound or terminal bell."""

    def __init__(self) -> None:
        self._stop_event = threading.Event()
        self._sound_thread: Optional[threading.Thread] = None

    def _beep_loop(self) -> None:
        """Loop that runs in a background thread to play audio repeatedly."""
        while not self._stop_event.is_set():
            if HAS_WINSOUND:
                try:
                    # Ring with two alternating tones
                    winsound.Beep(2500, 300)
                    time.sleep(0.1)
                    winsound.Beep(2000, 300)
                    time.sleep(0.5)
                except Exception:
                    # Fallback in case of sound card failures
                    sys.stdout.write("\a")
                    sys.stdout.flush()
                    time.sleep(1.0)
            else:
                # Cross-platform terminal bell fallback
                sys.stdout.write("\a")
                sys.stdout.flush()
                time.sleep(1.0)

    def ring(self, alarm: Alarm) -> str:
        """Rings the alarm continuously, prompting the user for Snooze or Dismiss."""
        self._stop_event.clear()
        
        # ANSI Escape Codes for formatting
        red_bg = "\033[41m\033[37m"
        bold = "\033[1m"
        reset = "\033[0m"
        cyan = "\033[36m"
        yellow = "\033[33m"

        alarm_time_str = alarm.time.strftime("%H:%M")
        tz_info = f" ({alarm.timezone})" if alarm.timezone else ""

        # Visual banner
        print("\n" + "=" * 55)
        print(f"{red_bg}{bold}   !!! ALARM IS RINGING !!!   {reset}")
        print(f"{bold}Title: {yellow}{alarm.title}{reset}")
        if alarm.description:
            print(f"Description: {alarm.description}")
        print(f"Time: {alarm_time_str}{tz_info}")
        print(f"Alarm ID: {cyan}{alarm.id}{reset}")
        print("=" * 55)
        
        # Start sound thread
        self._sound_thread = threading.Thread(target=self._beep_loop, daemon=True)
        self._sound_thread.start()

        # Input prompt
        try:
            while True:
                choice = input(f"{bold}Enter [S]nooze or [D]ismiss: {reset}").strip().lower()
                if choice in ("s", "snooze", "d", "dismiss"):
                    break
                print("Invalid input. Please enter 'S' to Snooze or 'D' to Dismiss.")
        except KeyboardInterrupt:
            # Handle Ctrl+C gracefully as a dismiss
            choice = "d"

        # Stop background sound thread
        self._stop_event.set()
        if self._sound_thread:
            self._sound_thread.join(timeout=2.0)

        # Print acknowledgement
        if choice in ("s", "snooze"):
            print(f"\n{yellow}Alarm {alarm.id} snoozed.{reset}\n")
            return "s"
        else:
            print(f"\n{cyan}Alarm {alarm.id} dismissed.{reset}\n")
            return "d"
