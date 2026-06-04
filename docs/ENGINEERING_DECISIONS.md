# Key Engineering Decisions

This document details the architectural and engineering rationale behind the design choices implemented in the Alarm Clock codebase.

---

## 1. Why JSON Persistence?
*   **Rationale:** We chose to persist alarms in a plain JSON format (`alarms.json`) instead of spinning up a SQLite database or standard SQL instances.
*   **Benefits:**
    - **Portability:** Requires no installation or engine setups; works immediately across any environment.
    - **Human-Readable:** Reviewers can inspect, modify, and back up the database state directly with normal text editors.
    - **Atomic Writes:** To match production database standards, we implemented atomic file replacing (`os.replace` on temporary writes) which prevents database file corruption if a user kills the process mid-write.

---

## 2. Why a CLI Interface?
*   **Rationale:** Built as a Python command-line utility with standard subcommands (`add`, `list`, `delete`, `search`, `stats`, `run`, `export`, `import`).
*   **Benefits:**
    - **Developer-Friendly:** Easily scriptable, pipeable, and integrates seamlessly with cron jobs or terminal windows.
    - **Lightweight:** Does not require heavy electron wrappers, node dependencies, or graphical framework compilation.

---

## 3. Why a Polling Scheduler Daemon?
*   **Rationale:** The runner checks active alarms periodically inside a sleep-poll loop (e.g. every 2-5 seconds).
*   **Benefits:**
    - **Cross-Platform Consistency:** Relying on native OS schedulers (like Windows Task Scheduler, macOS Launchd, or Linux systemd) introduces highly OS-specific commands. A python-managed polling thread behaves exactly the same way on any operating system.
    - **Snooze Support:** Keeps the snooze state and next ring calculations fully memory-safe and aligned with simple use cases.

---

## 4. Why Clean Architecture?
*   **Rationale:** Separated into concentric domain, port, interactor (use case), and adapter layers.
*   **Benefits:**
    - **Single Responsibility (SRP):** Classes do only one thing. For example, `SoundAlarmNotifier` is purely concerned with playing audio and prompting input, whereas `AddAlarmUseCase` is purely concerned with input evaluation.
    - **Dependency Inversion (DIP):** Low-level details (like winsound APIs) depend on high-level interfaces (`AlarmNotifier` port). This ensures you can swap adapters (e.g. to play sound via `pygame` or display visual push notifications) without editing a single line of core logic.
    - **High Testability:** Isolating business rules from side effects enables fast, mock-free unit testing.
