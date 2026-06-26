# AgileResultsMethodology

Getting Results the Agile Way Tools — a collection of lightweight CLI utilities to support personal productivity and time tracking.

---

## Tool: Activity Logger (`activity_log.py`)

### Purpose

A simple CLI prompt that fires on a schedule and asks: **"What are you working on?"** Entries are saved to a local SQLite database with a timestamp and hostname. The goal is frictionless activity tracking throughout the workday without becoming a distraction.

---

### Design

#### Guiding Principles

- **No external dependencies** — Python standard library only (`sqlite3`, `argparse`, `pathlib`, `socket`, `datetime`).
- **Portable** — runs on Linux and Windows (Git Bash) without admin rights.
- **Low maintenance** — a single self-contained script; no config files, no setup wizard.
- **Local-first** — each machine maintains its own database. Logs are not synced across machines due to security policies. A future merge script will consolidate logs from multiple machines into a master table.

#### Architecture

Single script, two modes selected via subcommand:

| Subcommand | Behavior |
|---|---|
| `log` (default) | Prompts for project and task, writes one row to the database |
| `review` | Queries and prints recent entries with optional filters |

#### Database

**Location**: `~/.activity_log/activity_log.db` (created automatically on first run).  
Override with the `ACTIVITY_LOG_DB` environment variable or the `--db` flag.

**Schema**:

```sql
CREATE TABLE activity_log (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT    NOT NULL,   -- ISO 8601, e.g. 2026-06-26T09:00:00
    project   TEXT,               -- optional; NULL if not provided
    task      TEXT    NOT NULL,
    machine   TEXT    NOT NULL    -- hostname, for future multi-machine merges
);
```

`machine` is captured automatically from `socket.gethostname()`. This field supports a future script that merges per-machine databases into a single master table.

#### Trigger / Scheduling

The script is designed to be invoked by the OS scheduler — not a background daemon. This avoids any persistent process and requires no admin rights.

- **Linux**: cron
- **Windows**: Task Scheduler (via `schtasks` from Git Bash)

---

### Installation

**Requirements**: Python 3 (standard library only). No `pip install` needed.

Clone the repository on any machine:

```bash
git clone <repo-url>
cd AgileResultsMethodology
```

---

### Scheduler Setup

#### Linux (cron)

Open your crontab:

```bash
crontab -e
```

Add one line. This example fires every 30 minutes during business hours, Monday–Friday:

```
*/30 9-17 * * 1-5 /usr/bin/python3 /path/to/activity_log.py
```

Verify with `crontab -l`.

> **Note**: cron runs without a terminal. If the interactive prompt does not appear, wrap the command to open a terminal emulator, e.g.:
> `*/30 9-17 * * 1-5 gnome-terminal -- /usr/bin/python3 /path/to/activity_log.py`

#### Windows (Git Bash / Task Scheduler)

Run once from Git Bash to register the task (no admin required):

```bash
schtasks /create /tn "ActivityLog" /tr "python3 C:\path\to\activity_log.py" /sc minute /mo 30 /st 09:00 /et 17:00 /du 0008:00 /k
```

Verify: `schtasks /query /tn "ActivityLog"`  
Remove: `schtasks /delete /tn "ActivityLog" /f`

---

### Usage

```bash
# Log what you're working on (called by scheduler, or run manually)
python3 activity_log.py

# Review last 20 entries
python3 activity_log.py review

# Review options
python3 activity_log.py review --today              # today's entries only
python3 activity_log.py review --days 7             # last 7 days
python3 activity_log.py review --project "Alpha"    # filter by project (partial match)
python3 activity_log.py review --limit 50           # show up to 50 entries

# Combine filters
python3 activity_log.py review --days 30 --project "Alpha" --limit 100

# Use a non-default database path
python3 activity_log.py --db /path/to/custom.db review --today
```

**Example log session:**

```
--- Activity Log ---
Project (optional, press Enter to skip): AgileResultsMethodology
Task: Writing README
Logged at 2026-06-26T14:00:00
```

**Example review output:**

```
Timestamp            Project               Task                                           Machine
-------------------  --------------------  ---------------------------------------------  --------------------
2026-06-26T14:00:00  AgileResultsMethodol  Writing README                                 Thorfinn
2026-06-26T13:30:00  AgileResultsMethodol  Building activity_log.py                       Thorfinn
```

---

### Planned Enhancements

- **Multi-machine merge script** — consolidate per-machine SQLite databases into a single master table for unified reporting.
- **Session logging** — capture start/end times and duration in addition to point-in-time snapshots.

---

## License

MIT — see [LICENSE](LICENSE).
