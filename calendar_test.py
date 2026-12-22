import datetime
from gmail_client import get_calendar_service

service = get_calendar_service()
now = datetime.datetime.now(datetime.timezone.utc).isoformat()

result = service.events().list(
    calendarId="primary", timeMin=now, maxResults=5,
    singleEvents=True, orderBy="startTime",
).execute()

events = result.get("items", [])
if not events:
    print("Aucun événement à venir")
for ev in events:
    start = ev["start"].get("dateTime", ev["start"].get("date"))
    print(start, "|", ev.get("summary", "(sans titre)"))