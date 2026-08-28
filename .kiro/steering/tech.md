# Tech

## Language & runtime

- Python (developed on 3.14, Windows).
- Virtual environment lives in `venv/` at the project root.

## Key libraries

- **python-telegram-bot[job-queue]** — the bot framework. The `[job-queue]` extra pulls in APScheduler, which is required for scheduled/proactive messages. Installing the base `python-telegram-bot` alone is not enough for the daily alerts.
- **requests** — HTTP calls to the Open-Meteo APIs.
- **python-dotenv** — loads the bot `TOKEN` from `.env`.
- **tzdata** — the IANA timezone database. Required because `zoneinfo` (used for per-user scheduling) has no OS-provided timezone data on Windows. Do not use `pytz`; the project uses the stdlib `zoneinfo` module instead.

## External APIs (Open-Meteo, no API key required)

- **Geocoding**: `https://geocoding-api.open-meteo.com/v1/search?name=<city>&count=1` — returns `latitude`, `longitude`, `name`, and `timezone`.
- **Forecast**: `https://api.open-meteo.com/v1/forecast?latitude=<lat>&longitude=<lon>&hourly=precipitation_probability&forecast_days=2&timezone=<tz>`.

## Configuration

- The bot token is stored in `.env` as `TOKEN=...` and must never be committed. `.env` is gitignored.
- Shared config values live in `config.py`: `TOKEN`, `PROFILES_FILE`, and `ALERT_TIME`.
- `ALERT_TIME` (in `config.py`) controls the daily alert time. Change this single value to adjust when alerts fire — useful for testing (set it a couple minutes out) versus production (18:00).

## Common commands

Run these from the project root with the venv activated (`venv\Scripts\activate` on Windows).

```cmd
python main.py                                    # run the bot
pip install -r requirements.txt                   # install dependencies
pip freeze > requirements.txt                     # update the lockfile after adding deps
pip install "python-telegram-bot[job-queue]"      # base bot + scheduler
```

## Conventions

- Imports go at the top of the file, never inside functions or after `__main__`.
- `load_dotenv()` runs once, at import time, in `config.py`.
- Treat all external API responses defensively — check that expected keys exist before accessing them.
- All user-facing strings live in `texts.py` as constants with named `{placeholders}`, formatted with `.format(...)` at the call site. Never hardcode user-facing text in handlers or jobs.
- User-facing copy is written in Brazilian Portuguese, in the Banguela cat persona (see `product.md`).
