# Structure

## Layout

```
bangue-bot/
  main.py              # entry point: builds the app, registers handlers, schedules startup jobs, runs polling
  config.py            # loads TOKEN from .env; defines PROFILES_FILE and ALERT_TIME
  storage.py           # load_profiles / save_profiles (JSON persistence)
  weather.py           # check_rain_tomorrow (Open-Meteo forecast logic)
  texts.py             # all user-facing strings (Portuguese, Banguela cat persona)
  jobs.py              # daily_rain_check job + schedule_user_job helper
  handlers/
    __init__.py
    commands.py        # /start, /setlocation, /status, /pause, /resume handlers
    messages.py        # random cat echo for non-command text
  .env                 # secrets (gitignored)
  .gitignore
  requirements.txt     # pinned dependencies
  profiles.json        # per-user data (gitignored)
```

## Module responsibilities

- **main.py** — the only file that builds the `Application` and calls `run_polling()`. On startup it loops through saved profiles and schedules a daily job for each user that has a location + timezone and is not paused. Its `post_init` hook registers the Telegram command menu via `set_my_commands`.
- **config.py** — single source of truth for configuration. Runs `load_dotenv()` at import.
- **storage.py** — the only module that reads/writes `profiles.json`. `load_profiles` tolerates a missing, empty, or invalid file by returning `{}`.
- **weather.py** — pure API logic. Returns a list of `(timestamp, probability)` tuples for tomorrow; an empty list means no rain.
- **texts.py** — the single home for every user-facing string. Constants use named `{placeholders}` and are formatted with `.format(...)` at the call site. All copy is Portuguese, in the Banguela cat persona.
- **jobs.py** — holds `daily_rain_check` (the scheduled callback), `schedule_user_job` (cancels any existing job and reschedules), and `cancel_user_job` (removes a user's job, used by `/pause`). `main.py` startup, `setlocation`, and `resume` all reuse `schedule_user_job` so the scheduling logic is never duplicated.
- **handlers/** — Telegram update handlers, split by type (commands vs. messages).

## Data model

Profiles are keyed by `chat_id` (as a string, since JSON keys must be strings):

```json
{
    "<chat_id>": {
        "chat_id": 123456789,
        "username": "bruno",
        "first_name": "Bruno",
        "joined": "2026-08-28T02:26:08",
        "location": {
            "city": "Porto Alegre",
            "lat": -30.03283,
            "lon": -51.23019,
            "timezone": "America/Sao_Paulo"
        },
        "alerts_paused": false
    }
}
```

`alerts_paused` is optional and defaults to falsy (a missing key means alerts are active). When `true`, the startup loop skips scheduling for that user.

## Guidelines for changes

- New commands: add the handler function to `handlers/commands.py`, register it in `main.py`, and add its description to `texts.COMMAND_DESCRIPTIONS` so it shows in the Telegram command menu.
- New scheduled behavior: add the job callback to `jobs.py`; reuse or mirror `schedule_user_job` for per-user timing.
- New user-facing text: add a constant to `texts.py` and format it at the call site. Never hardcode user-facing strings in handlers/jobs. Keep it Portuguese and in the Banguela persona.
- Never write to `profiles.json` outside `storage.py`.
- A profile always has `chat_id`; `location` is optional. Guard against missing `location`/`timezone` before scheduling (the startup loop already does this).
