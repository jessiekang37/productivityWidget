from cmu_graphics import *
from datetime import date, datetime
import os
import urllib.error
from notion_service import loadTodaysToDoData
from notion_service import updateToDoCompleted
#imports for gcal
from google.auth.exceptions import RefreshError
from googleapiclient.errors import HttpError
from google_calendar_service import loadNextCalendarEvent

#set UI constants for the widget
WIDGET_BUTTON_COLOR = 'steelBlue'
WIDGET_DEFAULT_COLOR = ''

WIDGET_FONT = 'Roboto'
CHECKBOX_X = 28
TASK_START_Y = 125
TASK_SPACING = 27
CHECKBOX_SIZE = 16
MAX_VISIBLE_TASKS = 5 #might not need bc we are calculating line height wrapping now

#contants for task text wrapping - used Codex to caluclate these values
TASK_LINE_HEIGHT = 16
TASK_ROW_GAP = 8
TASK_AREA_TOP = 117
TASK_AREA_BOTTOM = 262
TASK_INDENT_WIDTH = 16 #if index level is 0, no indent, 1 = 16 pixels, and so on

class Task: #class for tasks/events data
    def __init__(self, title, isCompleted, notionBlockId, indentLevel):
        self.title = title
        self.isCompleted = isCompleted #this should be a booleans (True if completed, False, if not completed)
        self.notionBlockId = notionBlockId
        self.indentLevel = indentLevel #this will control the horizontal position for display later

    def __repr__(self):
        return f'{self.title}'

    def toggleCompleted(self): #every time this is called, the status of task completion changes
        self.isCompleted = not self.isCompleted

#helper received event dictionary returned by loadNextCalendarEvent and converts date info to one string
def formatCalendarEventTime(eventData):
    startValue = eventData.get('start')
    endValue = eventData.get('end')

    if startValue is None:
        return 'Time unavailable'

#allday events have a start date but no end time, so we will just display the start date for all day events
    if eventData.get('isAllDay', False):
        eventDate = datetime.strptime(
            startValue,
            '%Y-%m-%d'
        )
        dateText = eventDate.strftime(
            '%a, %b %d'
        ).replace(' 0', ' ')

        return f'{dateText} • All day'

    #create data potion ex: Thu, Dec 3
    startTime = datetime.fromisoformat(startValue)
    dateText = startTime.strftime(
        '%a, %b %d'
    ).replace(' 0', ' ')
    startText = startTime.strftime(
        '%I:%M %p'
    ).lstrip('0')

    #handles missing end time (ex: all day events) - if no end time, just display the start time
    if endValue is None:
        return f'{dateText} • {startText}'

    endTime = datetime.fromisoformat(endValue)
    endText = endTime.strftime(
        '%I:%M %p'
    ).lstrip('0')

    return f'{dateText} • {startText} - {endText}'


#MODEL
#onAppStart written by Codex - basic strucutre of the app initalized w/ help from Codex to learn MVC structure 
def onAppStart(app):
    app.hasLoadError = False #even if empty list of tasks doesn't mean there's an error - just nothing to show
    app.isCollapsed = False
    #function strftime formats the date to be displayed in a more readable format, and replace removes the leading 0 from the day of the month
    app.today = date.today().strftime('%A, %b %d').replace(' 0', ' ')

    app.taskPageIndex = 0 #where we Fare starting the display at 
    #PLACEHOLDER tasks/events data for now
    # app.tasks = [
    #     Task('Make 112 Final Study plan and make 241 study plan and make 151 study plan, etc etc etc etc blah blah blah', False),
    #     Task('Finish design sketch, finish figma wireframes, etc.', False),
    #     Task('Write project notes, finish link readings', False),
    #     Task("Plan tomorrow's tasks", False),
    #     Task("Plan today's tasks", False)
    # ]

    #actual tasks pulled from notion:
    loadTasksFromNotion(app)

    #SAMPLE Google Cal event
    # app.eventTitle = '15-112 Term Project Meeting'
    # app.eventTime = '1:30 PM - 2:15 PM'

    #actual event pulled from Google Calendar:
    loadEventFromGoogleCalendar(app)

#reusable function to check if all tasks are completed for both collapsed and expanded widget states
def areAllTasksCompleted(tasks):
    if len(tasks) == 0:
        return True
    for task in tasks:
        if not task.isCompleted:
            return False
    return True

#grabs the tasks - will handle indentations as well - needs to return dicts of the task attributes
def loadTasksFromNotion(app):
    app.tasks = []
    app.hasLoadError = False
    app.taskPageIndex = 0

    #read the environment variables
    notionToken = os.environ.get('NOTION_TOKEN')
    dataSourceId = os.environ.get('NOTION_DATA_SOURCE_ID')

    #missing environment token / IDs, won't be able to find database 
    if notionToken is None or dataSourceId is None:
        app.hasLoadError = True
        app.isCollapsed = True
        print('Missing NOTION_TOKEN or NOTION_DATA_SOURCE_ID')
        return

    try:
        taskData = loadTodaysToDoData(notionToken, dataSourceId) #uses notion_service.py to pull the corresponding todos for today

        for item in taskData:
            title = item.get('title', '')
            isCompleted = item.get('isCompleted', False)
            notionBlockId = item.get('blockId')
            indentLevel = item.get('indentLevel', 0)

            app.tasks.append(Task(title, isCompleted, notionBlockId, indentLevel))
    
    #errors such as 401, 404
    except urllib.error.HTTPError as error:
        app.hasLoadError = True
        app.isCollapsed = True
        print(f'Notion returned HTTP {error.code}: {error.reason}')

    #connection w Notion error / network failures 
    except urllib.error.URLError as error:
        app.hasLoadError = True
        app.isCollapsed = True
        print(f'Could not reach Notion: {error.reason}')

#load the next google cal event 
def loadEventFromGoogleCalendar(app):
    app.hasCalendarError = False
    app.eventTitle = 'No upcoming events'
    app.eventTime = ''

    #read private paths from environment variables
    credentialsPath = os.environ.get(
        'GOOGLE_CALENDAR_CREDENTIALS_PATH'
    )
    tokenPath = os.environ.get(
        'GOOGLE_CALENDAR_TOKEN_PATH'
    )

    #handles missing credentials or token path - will display error in the widget
    if credentialsPath is None or tokenPath is None:
        app.hasCalendarError = True
        app.eventTitle = 'Calendar unavailable'
        app.eventTime = 'Missing configuration'
        print('Missing Google Calendar credential or token path')
        return

    #checks downloaded credtentials file exists - if not, will display error in the widget
    if not os.path.exists(credentialsPath):
        app.hasCalendarError = True
        app.eventTitle = 'Calendar unavailable'
        app.eventTime = 'Credentials not found'
        print('Google Calendar credentials file was not found')
        return

    #accesses files and internet here - returns one event dict or None 
    try:
        eventData = loadNextCalendarEvent(
            credentialsPath,
            tokenPath
        )

        if eventData is not None:
            app.eventTitle = eventData.get(
                'title',
                'Untitled event'
            )
            app.eventTime = formatCalendarEventTime(
                eventData
            )

    #handle Google API errors 
    except HttpError as error:
        app.hasCalendarError = True
        app.eventTitle = 'Calendar unavailable'
        app.eventTime = 'Try Refresh'
        print(f'Google Calendar returned an error: {error}')

    #handle expired authorization - will need to sign in again
    except RefreshError as error:
        app.hasCalendarError = True
        app.eventTitle = 'Calendar authorization expired'
        app.eventTime = 'Sign in again'
        print(f'Google Calendar authorization failed: {error}')

    #handle local file or data problems 
    except (OSError, ValueError) as error:
        app.hasCalendarError = True
        app.eventTitle = 'Calendar unavailable'
        app.eventTime = 'Configuration error'
        print(f'Could not load Google Calendar: {error}')

#VIEWER
# Draws one solid rounded shape using rectangles and circles.
def drawRoundedFill(x, y, width, height, fill, cornerRadius):
    if width <= 0 or height <= 0:
        return 
    cornerRadius = min(cornerRadius, width / 2, height / 2)

    #if cornerRadius is 0 or less, just draw a regular rectangle
    if cornerRadius <= 0:
        drawRect(x, y, width, height, fill=fill)
        return

    #check and make sure you don't end up with height of 0 or less when drawing the middle rectangle
    middleWidth = width - 2 * cornerRadius
    middleHeight = height - 2 * cornerRadius

    if middleWidth > 0:
        drawRect(x + cornerRadius, y,
                middleWidth, height,
                fill=fill)

    if middleHeight > 0:
        drawRect(x, y + cornerRadius,
                width, middleHeight,
                fill=fill)

    drawCircle(x + cornerRadius,
               y + cornerRadius,
               cornerRadius, fill=fill)

    drawCircle(x + width - cornerRadius,
               y + cornerRadius,
               cornerRadius, fill=fill)

    drawCircle(x + cornerRadius,
               y + height - cornerRadius,
               cornerRadius, fill=fill)

    drawCircle(x + width - cornerRadius,
               y + height - cornerRadius,
               cornerRadius, fill=fill)

# Adds an optional border by drawing a smaller rounded shape inside a larger one.
def drawRoundedRect(x, y, width, height, fill, cornerRadius,
                    border=None, borderWidth=0):
    if border is None or borderWidth <= 0:
        drawRoundedFill(x, y, width, height, fill, cornerRadius)
        return

    drawRoundedFill(x, y, width, height, border, cornerRadius)

    innerX = x + borderWidth
    innerY = y + borderWidth
    innerWidth = width - 2 * borderWidth
    innerHeight = height - 2 * borderWidth
    innerRadius = max(0, cornerRadius - borderWidth)
    drawRoundedFill(innerX, innerY, innerWidth, innerHeight,
                    fill, innerRadius)

def drawButton(label, x, width):
    drawRoundedRect(x, 28, width, 28, fill='aliceBlue', cornerRadius=9)
    drawLabel(label, x + width / 2, 42, fill='steelBlue', size=9,
              bold=True,font=WIDGET_FONT)


def drawHeader(app):
    drawLabel(app.today, 30, 40, align='left', size=16, fill='darkSlateGray', bold=True, font=WIDGET_FONT)
    drawButton('Refresh', 216, 55)
    drawButton('Collapse', 277, 65)
    drawRoundedRect(28, 82, 304, 1, fill='gainsboro',cornerRadius=0)


def drawCheckbox(isCompleted, x, y):
    checkboxTop = y - CHECKBOX_SIZE / 2
    if isCompleted:
        drawRoundedRect(x, checkboxTop, CHECKBOX_SIZE, CHECKBOX_SIZE,
                        fill='steelBlue', cornerRadius=3)
        drawLine(x + 4, y, x + 7, y + 4,
                 fill='white', lineWidth=2)
        drawLine(x + 7, y + 4, x + 13, y - 4,
                 fill='white', lineWidth=2)
    else:
        drawRoundedRect(x, checkboxTop, CHECKBOX_SIZE, CHECKBOX_SIZE,
                        fill='white', cornerRadius=3, border='slateGray',
                        borderWidth=1)

def getCompletedCount(tasks):
    completedCount = 0
    for task in tasks:
        if task.isCompleted:
            completedCount += 1
    return completedCount

def getTasksInDisplayOrder(tasks):
    # incompleteTasks = [task for task in tasks if not task.isCompleted]
    # completedTasks = [task for task in tasks if task.isCompleted]
    # return incompleteTasks + completedTasks
    return tasks

#this accounts for titles that are too long to fit in one row + wraps them
def wrapTaskTitle(title, maxCharacters):
    words = title.split()
    lines = []
    currentLine = ''

    for word in words: 
        #only append the word if line isn't full yet
        if currentLine == '':
            testLine = word
        else:
            testLine = currentLine + ' ' + word

        if len(testLine) <= maxCharacters:
            currentLine = testLine
        else: #if too long, save curr line and begin another
            if currentLine != '':
                lines.append(currentLine)
            currentLine = word 
    #append the last line if it's not empty 
    if currentLine != '':
        lines.append(currentLine)

    return lines 

#PREVIOUS FUNCTION FOR TASK LAYOUT --> CHANGED TO BY PAGE
# def getTaskLayout(app):
#     displayTasks = getTasksInDisplayOrder(app.tasks)
#     taskLayout = []
#     currentTop = TASK_AREA_TOP

#     taskCount = min(MAX_VISIBLE_TASKS, len(displayTasks))
#     taskLayout = []
#     for i in range(taskCount):
#         task = displayTasks[i]
#         taskLines = wrapTaskTitle(task.title, 35) #max characters per line is 35

#         textHeight = len(taskLines) * TASK_LINE_HEIGHT
#         contentHeight = max(textHeight, CHECKBOX_SIZE)
#         rowHeight = contentHeight + TASK_ROW_GAP
#         rowBottom = currentTop + rowHeight

#         if rowBottom > TASK_AREA_BOTTOM:
#             break

#         checkboxY = currentTop + TASK_LINE_HEIGHT // 2 #Where to put the checkbox

#         taskLayout.append([task, taskLines, currentTop, checkboxY, rowHeight])

#         currentTop = rowBottom 

#     return taskLayout 

def getTaskPages(app):
    displayTasks = getTasksInDisplayOrder(app.tasks)
    
    taskPages = [] #a 2d list containining all the pages with the tasks inside the pages
    currentPage = []
    currentTop = TASK_AREA_TOP

    for task in displayTasks:
        indentOffset = task.indentLevel * TASK_INDENT_WIDTH

        checkboxX = CHECKBOX_X + indentOffset
        textX = 55 + indentOffset
        maxCharacters = max(15, 35-task.indentLevel * 3)
        taskLines = wrapTaskTitle(task.title, maxCharacters)

        textHeight = len(taskLines) * TASK_LINE_HEIGHT
        contentHeight = max(textHeight, CHECKBOX_SIZE)
        rowHeight = contentHeight + TASK_ROW_GAP
        rowBottom = currentTop + rowHeight 

        #if the new task would extend below the task area AND if the current page already contain at least one task:
        if rowBottom > TASK_AREA_BOTTOM and len(currentPage) > 0:
            taskPages.append(currentPage) #save the completed current page inside the overall list of pages

            currentPage = [] #reset currentPage
            currentTop = TASK_AREA_TOP #reset curretTop

        #calculate task's new position 
        checkboxY = currentTop + TASK_LINE_HEIGHT // 2
        
        currentPage.append([task, taskLines, currentTop, checkboxY, rowHeight, checkboxX, textX]) #info for the current page

        currentTop += rowHeight

    if len(currentPage) > 0:
        taskPages.append(currentPage)

    return taskPages


def drawTaskRow(task, taskLines, rowTop, checkboxY, checkboxX, textX):
    if task.title == '':
        return
    
    drawCheckbox(task.isCompleted, checkboxX, checkboxY)
    
    textColor = 'gray' if task.isCompleted else 'darkSlateGray'

    for i in range(len(taskLines)):
        line = taskLines[i]
        lineY = rowTop + TASK_LINE_HEIGHT // 2 + i * TASK_LINE_HEIGHT #TASK_LINE_HEIGHT//2 positions the first line at the verticafl center of its line area

        #drawing each task
        drawLabel(line, textX, lineY, align='left', size=12,
                fill=textColor, font=WIDGET_FONT)
        
        if task.isCompleted:
            lineLength = len(line) * 6
            drawLine(textX, lineY, textX + lineLength, lineY, fill='gray', lineWidth=1)

def drawProgressBar(app):
    completedCount = getCompletedCount(app.tasks)
    taskCount = len(app.tasks)

    allCompleted = (taskCount == 0 or completedCount == taskCount) #this will later lead saying "All caught up"

    if taskCount == 0:
        progress = 0
    else:
        progress = completedCount / taskCount #calculates how much of the progress bar should be filled

    drawLabel(f'{completedCount} of {taskCount} completed', 28, 274,
              align='left', size=10, fill='dimGray', font=WIDGET_FONT)
    drawRoundedRect(28, 289, 304, 6, fill='gainsboro', cornerRadius=3)
    drawRoundedRect(28, 289, 304 * progress, 6, fill='steelBlue', cornerRadius=3)

#helper for drawTaskPager to draw the up and down arrows
def drawPagerArrow(centerX, centerY, direction, color):
    if direction == 'up':
        drawPolygon(
            centerX, centerY - 4,
            centerX - 5, centerY + 4,
            centerX + 5, centerY + 4,
            fill=color
        )
    else:
        drawPolygon(
            centerX, centerY + 4,
            centerX - 5, centerY - 4,
            centerX + 5, centerY - 4,
            fill=color
        )

#helper for drawing the scroll pager each time we click up or down arrow
def drawTaskPager(app, taskPages):
    totalPages = len(taskPages)

    if totalPages <= 1: #only one page - no need for scrolling
        return

    currentPageNumber = app.taskPageIndex + 1

    #up arrow color 
    if app.taskPageIndex > 0:
        upColor = 'steelBlue'
    #if on first page (index 0), can only scroll down (gray)
    else:
        upColor = 'gainsboro'

    #down arrow color
    if app.taskPageIndex < totalPages -1: #not the last page
        downColor = 'steelBlue'
    else:
        downColor = 'gainsboro'

    #up arrow
    drawPagerArrow(270, 274, 'up', upColor)

    #page number display 
    drawLabel(f'{currentPageNumber} / {totalPages}',
              300, 274, size=10, fill='dimGray',
              font=WIDGET_FONT)

    #down arrow
    drawPagerArrow(330, 274, 'down', downColor)

def drawTaskSection(app):
    #title for tasks
    drawLabel("Today's tasks", 30, 100, align='left', size=13, bold=True,
              fill='darkSlateGray', font=WIDGET_FONT)

    taskPages = getTaskPages(app)

    if len(taskPages) == 0:
        drawLabel('All caught up!', 55, TASK_START_Y, align='center', size=12, fill='steelBlue', font=WIDGET_FONT)

    else: 
        currentPage =  taskPages[app.taskPageIndex]
        
        for item in currentPage:
            task = item[0]
            taskLines = item[1]
            rowTop = item[2]
            checkboxY = item[3]
            checkboxX = item[5]
            textX = item[6]

            drawTaskRow(task, taskLines, rowTop, checkboxY, checkboxX, textX)

        drawTaskPager(app, taskPages) #uses helper to draw the current page

    drawProgressBar(app)


def drawEventSection(app):
    drawLabel('Upcoming event', 28, 326, align='left', size=14, bold=True,
              fill='darkSlateGray', font=WIDGET_FONT)
    drawRoundedRect(28, 348, 304, 82, fill='steelBlue', cornerRadius=14)
    drawLabel(app.eventTitle, 45, 374, align='left', size=13, bold=True,
              fill='white', font=WIDGET_FONT)
    drawLabel(app.eventTime, 45, 399, align='left', size=11,
              fill='white', font=WIDGET_FONT)

#helper to draw collapsed view of the widget
def drawCollapsedView(app):
    drawRect(0, 0, 360, 480, fill='aliceBlue') 
    drawRoundedRect(10, 10, 340, 80, fill='white', cornerRadius=24)

    #drawHeader but just the date lolz
    drawLabel(app.today, 30, 40, align='left', size=16, fill='darkSlateGray', bold=True, font=WIDGET_FONT)

    if app.hasLoadError:
        message = 'Uh oh...something went wrong'
    else:
        if areAllTasksCompleted(app.tasks):
            message = 'All caught up!'
        else:
            message = 'View Today'

    drawLabel(message, 32, 62, align='left', size=12, fill='steelBlue', font=WIDGET_FONT)

def redrawAll(app):
    if app.isCollapsed:
        drawCollapsedView(app)
    else:   
        drawRect(0, 0, 360, 480, fill='aliceBlue')
        drawRoundedRect(10, 10, 340, 460, fill='white', cornerRadius=24)
        drawHeader(app) #draws header, refresh button, collapse button, and line under header
        drawTaskSection(app)
        drawEventSection(app)


# CONTROLLER 

def onMousePress(app, mouseX, mouseY):
    taskPages = getTaskPages(app)

    if app.isCollapsed:
        #cannot expand if there's an error 
        if (not app.hasLoadError and 32 <= mouseX <= 32 + 100 and 62 <= mouseY <= 62 + 20): #check if the message
            app.isCollapsed = False
        
        return
    
    else: #in expanded view
        #refresh button
        if (216 <= mouseX <= 271 and 28 <= mouseY <= 56):
            loadTasksFromNotion(app) #grabs tasks from notion again for updated tasks
            loadEventFromGoogleCalendar(app) #grabs event from google calendar again for updated event
            return

        #if user clicks on the collapse button, collapse the widget
        if (277 <= mouseX <= 342 and 28 <= mouseY <= 56):
            app.isCollapsed = True
            return


    if len(taskPages)>0:
        currentPage = taskPages[app.taskPageIndex]

        for item in currentPage:
            task = item[0]
            checkboxX = item[5]
            checkboxY = item[3] #this is the center y of the box
            checkboxTop = checkboxY - CHECKBOX_SIZE / 2 #this is the top of the box


            if (checkboxX <= mouseX <= checkboxX + CHECKBOX_SIZE and
                checkboxTop <= mouseY <= checkboxTop + CHECKBOX_SIZE):
                twoWayUpdate(task) #two way update happening right here
                
                return

    #switching between pages "scrolling"
    #first: scrolling up
    if (260 <= mouseX <= 280 and 264 <= mouseY <= 284): 
        changeTaskPage(app, -1)
        
        return
   
    #scroll down
    elif (320 <= mouseX <= 340 and 264 <= mouseY <= 284):
        changeTaskPage(app, 1)
        
        return


#helper to scroll in the controller view
def changeTaskPage(app, direction):
    #direction: -1, is move up (lower index), +1 means move down one page

    taskPages = getTaskPages(app)

    if len(taskPages) == 0:
        return

    targetPageIndex = app.taskPageIndex + direction

    lastPageIndex = len(taskPages) - 1

    if targetPageIndex >= 0 and targetPageIndex <= lastPageIndex:
        app.taskPageIndex = targetPageIndex

#helper for the two way update between the widget and notion
def twoWayUpdate(task):
    notionToken = os.environ.get('NOTION_TOKEN')

    #error 1: missing notion token
    if notionToken is None:
        print('Missing NOTION_TOKEN')
        return
    
    blockId = task.notionBlockId
    isCompleted = not task.isCompleted

    try:
        updateToDoCompleted(notionToken, blockId, isCompleted)
        task.toggleCompleted()
    #error 2: Notion returned an HTTP error (e.g., 401, 404)
    except urllib.error.HTTPError as error:
        print(f'Notion returned HTTP {error.code}: {error.reason}')

    #error 3: connection error / network failure
    except urllib.error.URLError as error:
        print(f'Could not reach Notion: {error.reason}')

runApp(width=360, height=480)


