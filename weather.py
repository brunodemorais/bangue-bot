from datetime import date, timedelta

import requests


def check_rain_tomorrow(lat, lon, timezone):
    url = (
        f"https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}"
        f"&hourly=precipitation_probability"
        f"&forecast_days=2"
        f"&timezone={timezone}"
    )
    response = requests.get(url)
    data = response.json()

    times = data['hourly']['time']
    probs = data['hourly']['precipitation_probability']

    # get tomorrow's date as a string to filter hours
    tomorrow = str(date.today() + timedelta(days=1))

    # pair each hour with its probability, keep only tomorrow's and above 0%
    rainy_hours = [
        (ts, prob)
        for ts, prob in zip(times, probs)
        if ts.startswith(tomorrow) and prob > 0
    ]

    return rainy_hours  # empty list means no rain expected
