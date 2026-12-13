import os

from googleapiclient.errors import HttpError
from google_calendar_service import loadNextCalendarEvent


def main():
    credentialsPath = os.environ.get(
        'GOOGLE_CALENDAR_CREDENTIALS_PATH'
    )
    tokenPath = os.environ.get(
        'GOOGLE_CALENDAR_TOKEN_PATH'
    )

    #error 1: missing credentials or token path
    if credentialsPath is None or tokenPath is None:
        print('Missing Google Calendar credential or token path')
        return

    #error 2: credentials file not found
    if not os.path.exists(credentialsPath):
        print('Google Calendar credentials file was not found')
        return


    #new test: now it tests the configuration 
    try:
        eventData = loadNextCalendarEvent(
            credentialsPath,
            tokenPath
        )

        if eventData is None:
            print('No upcoming events found')
        else:
            print(f"Title: {eventData['title']}")
            print(f"Start: {eventData['start']}")
            print(f"End: {eventData['end']}")
            print(f"All day: {eventData['isAllDay']}")

    except HttpError as error:
        print(f'Google Calendar returned an error: {error}')

if __name__ == '__main__':
    main()