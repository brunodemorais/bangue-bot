import os
from datetime import datetime, time
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv('TOKEN')
BOT_ENV = os.getenv('BOT_ENV', 'prod')  # 'dev' locally; defaults to prod on the server
PROFILES_FILE = 'profiles.json'

# default time of day (in each user's local timezone) that the daily rain alert
# fires, used as a fallback when a user hasn't set their own via /setalerttime
ALERT_TIME = time(18, 0, 0)

# canonical string format for alert times stored in profiles and shown to users
TIME_FORMAT = '%H:%M'


def parse_alert_time(value):
    """Parse an 'HH:MM' string into a datetime.time. Returns None if invalid."""
    try:
        return datetime.strptime(value, TIME_FORMAT).time()
    except (ValueError, TypeError):
        return None


def format_alert_time(value):
    """Format a datetime.time as 'HH:MM' for display."""
    return value.strftime(TIME_FORMAT)
