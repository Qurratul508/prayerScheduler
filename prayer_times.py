import requests
import datetime
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ['https://www.googleapis.com/auth/calendar']

def get_location():
    response = requests.get("https://ipinfo.io/json")
    data = response.json()
    loc = data["loc"]
    lat, lon = loc.split(",")
    return float(lat), float(lon)

def get_prayer_times(lat, lon):
    url = f"https://api.aladhan.com/v1/timings?latitude={lat}&longitude={lon}&method=2"
    response = requests.get(url)
    return response.json()["data"]["timings"]

def get_calendar_service():
    flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
    creds = flow.run_local_server(port=0)
    return build('calendar', 'v3', credentials=creds)

def create_events(service, timings):
    calendar_id = 'primary'
    today = datetime.date.today()
    timezone = 'America/Los_Angeles'  # Change if you're not in California

    for prayer, time_str in timings.items():
        hour, minute = map(int, time_str.split(":"))
        start = datetime.datetime(today.year, today.month, today.day, hour, minute)
        end = start + datetime.timedelta(minutes=10)

        event = {
            'summary': f'{prayer} Prayer',
            'start': {'dateTime': start.isoformat(), 'timeZone': timezone},
            'end': {'dateTime': end.isoformat(), 'timeZone': timezone},
            'reminders': {'useDefault': False, 'overrides': [{'method': 'popup', 'minutes': 5}]}
        }

        service.events().insert(calendarId=calendar_id, body=event).execute()
        print(f'✅ Event created: {prayer} at {time_str}')

if __name__ == '__main__':
    lat, lon = get_location()
    timings = get_prayer_times(lat, lon)
    service = get_calendar_service()
    create_events(service, timings)
