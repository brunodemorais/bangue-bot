from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import requests


def check_rain(lat, lon, timezone, day_offset=1):
    """Return tomorrow's (day_offset=1) or today's (day_offset=0) rainy hours.

    The forecast API returns times already in the user's timezone, so we derive
    the target date from that same timezone (not the server clock) to stay correct
    near day boundaries. Returns a list of (timestamp, probability) tuples; an
    empty list means no rain expected.
    """
    url = (
        f"https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}"
        f"&hourly=precipitation_probability"
        f"&forecast_days=2"
        f"&timezone={timezone}"
    )
    response = requests.get(url)
    data = response.json()

    hourly = data.get('hourly', {})
    times = hourly.get('time', [])
    probs = hourly.get('precipitation_probability', [])

    # derive the target date in the user's own timezone
    today_local = datetime.now(ZoneInfo(timezone)).date()
    target = str(today_local + timedelta(days=day_offset))

    # pair each hour with its probability, keep only the target day's and above 0%
    rainy_hours = [
        (ts, prob)
        for ts, prob in zip(times, probs)
        if ts.startswith(target) and prob > 0
    ]

    return rainy_hours  # empty list means no rain expected
