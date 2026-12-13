import json
import urllib.parse
import urllib.request
from datetime import date, timedelta


NOTION_API_VERSION = '2026-03-11'

#pagination incorporated with Codex
#queries all weekly gallery pages - follows next_cursor until has_more is false, combining every page's results
def queryDataSource(notionToken, dataSourceId):
    url = f'https://api.notion.com/v1/data_sources/{dataSourceId}/query'
    headers = {
        'Authorization': f'Bearer {notionToken}',
        'Notion-Version': NOTION_API_VERSION,
        'Content-Type': 'application/json'
    }

    # PAGINATION: collect results from every response page in one list.
    allResults = []
    startCursor = None

    while True:
        requestBody = {}

        # PAGINATION: after the first request, ask for the next page.
        if startCursor is not None:
            requestBody['start_cursor'] = startCursor

        requestData = json.dumps(requestBody).encode('utf-8')
        request = urllib.request.Request(
            url,
            data=requestData,
            headers=headers,
            method='POST'
        )

        with urllib.request.urlopen(request) as response:
            responseText = response.read().decode('utf-8')
            responseData = json.loads(responseText)

        # PAGINATION: preserve the order while adding this page's results.
        allResults += responseData.get('results', [])

        # PAGINATION: stop when Notion says there are no more pages.
        if not responseData.get('has_more', False):
            break

        # PAGINATION: save the cursor needed for the next request.
        startCursor = responseData.get('next_cursor')
        if startCursor is None:
            break

    responseData['results'] = allResults
    return responseData


#two-way update between widget and notion - written through codex
def updateToDoCompleted(notionToken, blockId, isCompleted):
    url = f'https://api.notion.com/v1/blocks/{blockId}'
    headers = {
        'Authorization': f'Bearer {notionToken}',
        'Notion-Version': NOTION_API_VERSION,
        'Content-Type': 'application/json'
    }

    #only need info about the check box so notion only changes that 
    requestBody = {
        'to_do': {
            'checked': isCompleted
        }
    }

    # EXEMPT: Sends an authenticated HTTP PATCH request to the Notion API.
    requestData = json.dumps(requestBody).encode('utf-8')

    request = urllib.request.Request(
        url,
        data=requestData, #change being sent
        headers=headers, #authentication we wrote above
        method='PATCH' #updates an existing block 
    )  

    with urllib.request.urlopen(request) as response: #sends request and 'with' closes connection after response
        responseText = response.read().decode('utf-8') #reads notion's response and decotes bytes into text for python

        return json.loads(responseText) #returns python dict of JSON response

#finds page matching curr monday - same as notion_test
def findWeeklyPage(queryData, targetWeekStart):
    pages = queryData.get('results', [])

    for page in pages:
        properties = page.get('properties', {})
        weekStartData = properties.get('Week Start', {}).get('date')

        if weekStartData is not None:
            weekStart = weekStartData.get('start')

            if weekStart == targetWeekStart:
                return page

    return None

#helper to handle indentations (child blocks) - receives one todo block and its indentation depth
def collectToDoAndChildren(notionToken, block, indentLevel, toDoItems):

    blockId = block.get('id')
    toDoData = block.get('to_do', {})

    textParts = toDoData.get('rich_text', [])
    title = getPlainText(textParts)
    checked = toDoData.get('checked', False)

    if title != '' and blockId is not None:
        taskData = {
            'title': title,
            'isCompleted': checked,
            'blockId': blockId,
            'indentLevel': indentLevel
        }

        toDoItems.append(taskData)

    hasChildren = block.get('has_children', False)

    if hasChildren and blockId is not None:
        childData = retrieveBlockChildren(notionToken, blockId) #gets the data of the children!
        childBlocks = childData.get('results', [])

        for childBlock in childBlocks:
            if childBlock.get('type') == 'to_do': #recursively get the child blocks if there are multiple indent levels
                collectToDoAndChildren(notionToken, childBlock, indentLevel +1, toDoItems)


#retrieves all direct blocks from the weekly page - Pagination by Codex
def retrieveBlockChildren(notionToken, pageId):
    baseUrl = f'https://api.notion.com/v1/blocks/{pageId}/children'
    headers = {
        'Authorization': f'Bearer {notionToken}',
        'Notion-Version': NOTION_API_VERSION
    }

    # PAGINATION: collect blocks from every response page in one list.
    allResults = []
    startCursor = None

    while True:
        url = baseUrl

        # PAGINATION: add the next-page cursor to later GET request URLs.
        if startCursor is not None:
            queryParameters = urllib.parse.urlencode({
                'start_cursor': startCursor
            })
            url = f'{baseUrl}?{queryParameters}'

        request = urllib.request.Request(
            url,
            headers=headers,
            method='GET'
        )

        with urllib.request.urlopen(request) as response:
            responseText = response.read().decode('utf-8')
            responseData = json.loads(responseText)

        # PAGINATION: preserve block order while adding this page's results.
        allResults += responseData.get('results', [])

        # PAGINATION: stop when Notion says there are no more pages.
        if not responseData.get('has_more', False):
            break

        # PAGINATION: save the cursor needed for the next request.
        startCursor = responseData.get('next_cursor')
        if startCursor is None:
            break

    responseData['results'] = allResults
    return responseData

#calculates Monday and returns YYYY-MM-DD - same as test
def getCurrentWeekStart():
    today = date.today()
    daysSinceMonday = today.weekday()
    monday = today - timedelta(days=daysSinceMonday)
    return monday.isoformat()

#helper to combine Notion's return into one single string
def getPlainText(textParts):
    text = ''

    for textPart in textParts:
        text += textPart.get('plain_text', '')

    return text


#converts todo blocks into [task, ischecked] pairs 
def getToDosForDay(notionToken, blockData, targetDay):
    weekdays = [
        'Monday', 'Tuesday', 'Wednesday', 'Thursday',
        'Friday', 'Saturday', 'Sunday'
    ]

    blocks = blockData.get('results', [])
    currentDay = None
    toDoItems = []

    for block in blocks:
        blockType = block.get('type')

        if blockType == 'paragraph':
            paragraphData = block.get('paragraph', {})
            textParts = paragraphData.get('rich_text', [])
            paragraphText = getPlainText(textParts)

            lines = paragraphText.splitlines()
            for line in lines:
                possibleDay = line.strip()

                if possibleDay in weekdays:
                    currentDay = possibleDay

        elif blockType == 'to_do' and currentDay == targetDay:
            collectToDoAndChildren(notionToken, block, 0, toDoItems) #gets all tasks including the children! 

    return toDoItems
 
#gets today's todos - MAIN INTERFACE
def loadTodaysToDoData(notionToken, dataSourceId):
    queryData = queryDataSource(notionToken, dataSourceId)
    targetWeekStart = getCurrentWeekStart()
    weeklyPage = findWeeklyPage(queryData, targetWeekStart)

    if weeklyPage is None:
        return []

    pageId = weeklyPage.get('id')
    if pageId is None:
        return []

    pageBlocks = retrieveBlockChildren(notionToken, pageId)
    targetDay = date.today().strftime('%A')
    
    return getToDosForDay(notionToken, pageBlocks, targetDay)


