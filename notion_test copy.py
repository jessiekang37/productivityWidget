import json
import os
import urllib.error
import urllib.request
from datetime import date, timedelta

#this file was created by Codex! Added function step by step so I'd add my own understanding through comments

NOTION_API_VERSION = '2026-03-11'

#creates request, adds bearer tokens and notion version; decodes the response and converts JSON into a dict
def retrieveDatabase(notionToken, databaseId):
    url = f'https://api.notion.com/v1/databases/{databaseId}'
    headers = {
        'Authorization': f'Bearer {notionToken}',
        'Notion-Version': NOTION_API_VERSION
    }
    request = urllib.request.Request(url, headers=headers, method='GET')

    with urllib.request.urlopen(request) as response:
        responseText = response.read().decode('utf-8')
        return json.loads(responseText)


#uses dict .get() calls and loop to print only safe metadata
def printDatabaseSummary(databaseData):
    title = ''
    for titlePart in databaseData.get('title', []):
        title += titlePart.get('plain_text', '')

    if title == '':
        title = 'Untitled database'

    print(f'Database: {title}')
    print(f"Database ID: {databaseData.get('id', 'Unknown')}")
    print('Data sources:')

    dataSources = databaseData.get('data_sources', [])
    if len(dataSources) == 0:
        print('  No readable data sources were returned.')
    else:
        for dataSource in dataSources:
            name = dataSource.get('name', 'Unnamed data source')
            dataSourceId = dataSource.get('id', 'Unknown')
            print(f'  {name}: {dataSourceId}')

#after database, this function retrieves areas inside database we will pull data from
def retrieveDataSource(notionToken, dataSourceId): 
    url = f'https://api.notion.com/v1/data_sources/{dataSourceId}'

    headers = { #authorization sends the integration token, bearer is the authentication format Notion expects; notion-version tells Notion which API version the program uses
        'Authorization': f'Bearer {notionToken}',
        'Notion-Version': NOTION_API_VERSION
    }

    request = urllib.request.Request( 
        url,
        headers=headers,
        method='GET' #asks server to send info back 
    )

    with urllib.request.urlopen(request) as response: #this reads the response 
        responseText = response.read().decode('utf-8')
        return json.loads(responseText) #convers JSON from notion into python dicts and lists that we can use

def printDataSourceProperties(dataSourceData):
    properties = dataSourceData.get('properties', {}) #dict returned by Notion that we've converted; diff keys like "Completed"

    print('Properties:')
    for propertyName in properties:
        propertyData = properties[propertyName] #gets the info under each property
        propertyType = propertyData.get('type', 'Unknown') #finds whether it is a checkbox, title, date, etc
        print(f'  {propertyName}: {propertyType}')

#sends information to the server
def queryDataSource(notionToken, dataSourceId):
    url = f'https://api.notion.com/v1/data_sources/{dataSourceId}/query'

    headers = {
        'Authorization': f'Bearer {notionToken}',
        'Notion-Version': NOTION_API_VERSION,
        'Content-Type': 'application/json'
    }

    requestBody = {} #no filters yet 
    requestData = json.dumps(requestBody).encode('utf-8') #json.dumps convers dict to JSON text and .encode() onverts text to bytes for the request

    request = urllib.request.Request(
        url,
        data=requestData,
        headers=headers,
        method='POST' #tells Notion to treat it as a query request
    )

    with urllib.request.urlopen(request) as response:
        responseText = response.read().decode('utf-8')
        return json.loads(responseText)

#prints how many pages were returned + IDs
def printQuerySummary(queryData):
    pages = queryData.get('results', [])

    print(f'Pages returned: {len(pages)}')
    for page in pages:
        pageId = page.get('id', 'Unknown')
        print(f'  Page ID: {pageId}')

#gets weekly pages from results 
def printWeeklyPages(queryData):
    pages = queryData.get('results', [])

    for page in pages:
        properties = page.get('properties', {})

        nameData = properties.get('Name', {}) #reads each page's Name property
        titleParts = nameData.get('title', [])
        name = ''
        for titlePart in titleParts:
            name += titlePart.get('plain_text', '')

        weekStartData = properties.get('Week Start', {}).get('date') #reads Week Start property in looking for right page
        if weekStartData is None:
            weekStart = 'No date'
        else:
            weekStart = weekStartData.get('start', 'No date')

        pageId = page.get('id', 'Unknown')
        print(f'Week: {name}')
        print(f'Week Start: {weekStart}')
        print(f'Page ID: {pageId}')
        print()

#find and return the CORRECT weekly page
def findWeeklyPage(queryData, targetWeekStart): #target is the date we want in YYYY-MM-DD form
    pages = queryData.get('results', []) #get all pages (if result missing, empty list)

    #loop through pages to find one we want
    for page in pages:
        properties = page.get('properties', {})
        weekStartData = properties.get('Week Start', {}).get('date')

        if weekStartData is not None:
            weekStart = weekStartData.get('start')

            if weekStart == targetWeekStart:
                return page

    return None #eventually, widget should display "does not exist" or "something went wrong" - smth like that

#retrieves the content blocks inside matching weekly page - involves the GET request! - sim to retrieveDataSource
def retrieveBlockChildren(notionToken, pageId): #notionToken authenticates request and pageID from the match tells us which weekly page we want
    url = f'https://api.notion.com/v1/blocks/{pageId}/children' #a page is a block, its content are represented by child blocks!!

    headers = {
        'Authorization': f'Bearer {notionToken}',
        'Notion-Version': NOTION_API_VERSION
    }

    request = urllib.request.Request(
        url,
        headers=headers,
        method='GET'
    )

    with urllib.request.urlopen(request) as response:
        responseText = response.read().decode('utf-8')
        return json.loads(responseText)

#temp block-inspection: before converting to Task objs, print returned block types
def printBlockTypes(blockData):
    blocks = blockData.get('results', [])

    print(f'Blocks returned: {len(blocks)}')
    for block in blocks:
        blockType = block.get('type', 'Unknown')
        print(f'  Block type: {blockType}')

#gets our curr weekstart from notion
def getCurrentWeekStart():
    today = date.today()
    daysSinceMonday = today.weekday() #returns 0 for Monday and 6 for Sunday
    monday = today - timedelta(days=daysSinceMonday) #finds the current Monday of the week
    return monday.isoformat() #produces the YYYY-MM-DD format

#FUNCTIONS INVOLVING EXTRACTING TITLES + TASKS:
#helper: Notion gives formatted text as list of pieces, this combines pieces into one str
def getPlainText(textParts):
    text = ''

    for textPart in textParts:
        text += textPart.get('plain_text', '')

    return text

#gets todos for the day we are on 
def getToDosForDay(blockData, targetDay):
    weekdays = [
        'Monday', 'Tuesday', 'Wednesday', 'Thursday',
        'Friday', 'Saturday', 'Sunday'
    ]

    blocks = blockData.get('results', [])
    currentDay = None
    toDoItems = [] #this is what we will RETURN

    for block in blocks:
        blockType = block.get('type')

        #if it's a day title; ex: 'Monday'
        if blockType == 'paragraph':
            paragraphData = block.get('paragraph', {})
            textParts = paragraphData.get('rich_text', [])
            paragraphText = getPlainText(textParts)

            lines = paragraphText.splitlines()

            #this handles possibility of multiple days without tasks under them
            for line in lines:
                possibleDay = line.strip()

                if possibleDay in weekdays:
                    currentDay = possibleDay

        #option 2: it's a task checkbox!
        elif blockType == 'to_do' and currentDay == targetDay:
            toDoData = block.get('to_do', {})
            textParts = toDoData.get('rich_text', [])
            title = getPlainText(textParts)
            checked = toDoData.get('checked', False)

            if title != '':
                toDoItems.append([title, checked])

    return toDoItems

#wrapper that combines all the steps
def loadTodaysToDoData(token, dataSourceId):
    queryData = queryDataSource(token, dataSourceId)

    targetWeekStart = getCurrentWeekStart()
    weeklyPage = findWeeklyPage(queryData, targetWeekStart)

    if weeklyPage is None:
        return []

    pageId = weeklyPage.get('id')

    if pageId is None:
        return []
    
    pageBlocks = retrieveBlockChildren(token, pageId)

    targetDay = date.today().strftime('%A')
    todayTodos = getToDosForDay(pageBlocks, targetDay)

    return todayTodos


#loads the environment variables and prevents request when either is missing - main written by Codex
def main():
    notionToken = os.environ.get('NOTION_TOKEN')
    databaseId = os.environ.get('NOTION_DATABASE_ID')
    dataSourceId = os.environ.get('NOTION_DATA_SOURCE_ID')

    if notionToken is None:
        print('NOTION_TOKEN is not set.')
        return

    if databaseId is None:
        print('NOTION_DATABASE_ID is not set.')
        return

    if dataSourceId is None:
        print('NOTION_DATA_SOURCE_ID is not set.')
        return

    try:
        # databaseData = retrieveDatabase(notionToken, databaseId)
        # printDatabaseSummary(databaseData)

        # dataSourceData = retrieveDataSource(notionToken, dataSourceId)
        # printDataSourceProperties(dataSourceData)
        
        # queryData = queryDataSource(notionToken, dataSourceId)
        # printWeeklyPages(queryData) 

        #real test connecting all the pieces
        toDoItems = loadTodaysToDoData(notionToken, dataSourceId)
        targetDay = date.today().strftime('%A')

        print(f'Tasks for {targetDay}:')
        for item in toDoItems:
            print(f'  {item[0]}: completed={item[1]}')

        # #SAMPLE TEST with target date of this monday
        # targetWeekStart = getCurrentWeekStart()
        # weeklyPage = findWeeklyPage(queryData, targetWeekStart)

        # if weeklyPage is None:
        #     print('No matching weekly page was found.')
        # else:
        #     pageId = weeklyPage.get('id', 'Unknown')
        #     print(f'Matching weekly page ID: {pageId}')

        #     #TEMP TEST: print out the block type
        #     blockData = retrieveBlockChildren(notionToken, pageId)
        #     printBlockTypes(blockData)

        #     #TEST for retrieving our list of todos for the correct day
        #     targetDay = date.today().strftime('%A')
        #     toDoItems = getToDosForDay(blockData, targetDay)

        #     print(f'Tasks for {targetDay}:')
        #     for item in toDoItems:
        #         print(f'  {item[0]}: completed={item[1]}')

    except urllib.error.HTTPError as error: #401+404 related errors
        errorText = error.read().decode('utf-8')
        print(f'Notion returned HTTP {error.code}: {error.reason}')
        print(errorText)
    except urllib.error.URLError as error: #loading errors
        print(f'Could not reach Notion: {error.reason}')


main()
