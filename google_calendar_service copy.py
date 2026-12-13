import datetime
import os

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

#a list bc Google suppports requesitng multiple permissions
#this allows viewing events but not modifying them
SCOPES = [
    'https://www.googleapis.com/auth/calendar.events.readonly'
]

# EXEMPT: OAuth authorization, token loading, refreshing, and storage
# use Google authentication concepts and external libraries.
#helper: returns Google Credentials object representing the uder's authorization
def getGoogleCredentials(credentialsPath, tokenPath):

    userCredentials = None

    #if token.json exist, load it and create a Credentials object from it
    if os.path.exists(tokenPath):
        userCredentials = Credentials.from_authorized_user_file(tokenPath, SCOPES)

    #if no valid credentials available, refresh or let user login (authroize)
    if userCredentials is None or not userCredentials.valid:
        #path 1: expired but refreshable (nobrowser login needed)
        if userCredentials and userCredentials.expired and userCredentials.refresh_token:
            userCredentials.refresh(Request())
        #path 2: no usable tokens, corrupt token, or cannot refresh 
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                credentialsPath, SCOPES
            )
            userCredentials = flow.run_local_server(port=0) #python chooses an available temp port 

        #save the credentials for the next run
        with open(tokenPath, 'w') as tokenFile:
            tokenFile.write(userCredentials.to_json())

    return userCredentials

# EXEMPT: Builds a Google Calendar API service and makes an external API request using the Google client library.
# authenticates, request one upcoming event, and returns dict for python
def loadNextCalendarEvent(credentialsPath, tokenPath):
    userCredentials = getGoogleCredentials(
        credentialsPath,
        tokenPath
    )

    calendarService = build(
        'calendar',
        'v3',
        credentials=userCredentials
    )

    now = datetime.datetime.now(
        tz=datetime.timezone.utc
    ).isoformat()

    eventsResult = (
        calendarService.events()
        .list(
            calendarId='primary',
            timeMin=now,
            maxResults=1, #unlike the test, we will only request one event 
            singleEvents=True,
            orderBy='startTime'
        )
        .execute()
    )

    events = eventsResult.get('items', [])

    if len(events) == 0:
        return None

    event = events[0]
    startData = event.get('start', {})
    endData = event.get('end', {})

    start = startData.get(
        'dateTime', #timed events use dateTime
        startData.get('date') #all day events use date
    )
    end = endData.get(
        'dateTime', #timed events use dateTime
        endData.get('date') #all day events use date
    )

    return {
        'title': event.get('summary', 'Untitled event'),
        'start': start,
        'end': end,
        'isAllDay': 'date' in startData
    }