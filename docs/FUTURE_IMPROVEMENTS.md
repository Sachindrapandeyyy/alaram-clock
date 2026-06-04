# Future Improvements and Extensibility

This document outlines key technical additions that can be introduced to extend and scale the Alarm Clock application in production.

---

## 1. Native Desktop Notifications
*   **Goal:** Trigger visual popups/notifications in addition to terminal output when alarms ring.
*   **Implementation:** Inject a new `NotificationNotifier` (implementing `AlarmNotifier`) using libraries like `plyer` or platform-specific bindings. This would alert users even if the terminal is running minimized in the background.

---

## 2. Shift Persistence to SQLite
*   **Goal:** Replace the current flat JSON storage with a relational database.
*   **Implementation:**
    - Write an `SqliteAlarmRepository` subclassing `AlarmRepository` using SQLAlchemy or direct SQL queries.
    - Leverage database index lookups (e.g. index on alarm times and active states) for sub-millisecond querying times on thousands of alarms.

---

## 3. Real Daemonization / OS Service Integration
*   **Goal:** Keep the runner executing in the background without needing a terminal window to remain open.
*   **Implementation:**
    - Use platform-native tools to register the alarm runner as a system service.
    - Write launch agents / configurations:
      - **Windows:** Run as a Windows Service (`win32serviceutil`).
      - **Linux/macOS:** Configure systemd service files or LaunchDaemons.

---

## 4. Rich Sound Customization
*   **Goal:** Allow users to choose their alarm sound track (e.g. mp3/wav files).
*   **Implementation:**
    - Add `--sound` option to add/edit commands.
    - Integrate sound library adapters like `pygame` or `simpleaudio` to playback custom files, maintaining cross-platform fallbacks.
