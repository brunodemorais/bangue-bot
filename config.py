import os
from datetime import time
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv('TOKEN')
PROFILES_FILE = 'profiles.json'

# time of day (in each user's local timezone) that the daily rain alert fires
ALERT_TIME = time(18, 0, 0)
