Project Overview

This project is a desktop productivity widget built with Python and CMU Graphics. It brings today's Notion tasks and the next Google Calendar event into one compact view, reducing the need to switch between applications while planning the day. Users can review and complete tasks, track progress, and check their next event from the widget.

How to Run

From the project folder, run:

    python3 legacy-python/main.py

Required external packages:

- cmu-graphics
- google-api-python-client
- google-auth
- google-auth-oauthlib

Notion requests use Python's standard-library modules, so no additional Notion package is required. Live integrations require locally configured `NOTION_TOKEN`, `NOTION_DATA_SOURCE_ID`, `GOOGLE_CALENDAR_CREDENTIALS_PATH`, and `GOOGLE_CALENDAR_TOKEN_PATH` environment variables. No private credentials or account information are included in this repository. For the live demo it will be ran using my local configuration.

###############################################
Features List
###############################################

- Notion retrieval and organization: The service follows Notion's pagination cursors and combines results in their original order. It finds the page for the current week, selects today's section, and recursively collects nested to-do blocks with their indentation levels. During the demonstration, graders can compare the widget's ordered parent and child tasks with my live Notion page.

- Task synchronization: Clicking a checkbox sends the opposite completion state to the corresponding Notion block. The local task changes only after a successful response, then displays a filled checkbox, gray text, and a strike-through. Graders can toggle a task and verify the same change in Notion.

- Dynamic layout, paging, and progress: Task titles wrap to fit the available width. Row heights and following row positions are calculated from the wrapped text, and nested tasks receive adjusted indentation and wrapping space. Tasks that exceed the available vertical area are divided into pages. Graders can view long and nested tasks, use the pager arrows, and watch the completion count and progress bar change.

- MVC interactions and widget states: Application data is stored in model state, drawing functions produce expanded and collapsed views, and `onMousePress` handles checkboxes, paging, refresh, collapse, and expansion. Graders can use each mouse control and observe the corresponding state and view change.

- Calendar, refresh, and status handling: The Calendar service filters for events after the current time, orders them by start time, and selects the next result. The widget formats timed and all-day events. Refresh reloads both services and resets task paging. Empty task and calendar results have clear messages, while configuration, authorization, HTTP, and network problems produce appropriate widget or console states.

###############################################
Grading Shortcuts:
###############################################

There are no dedicated grading shortcuts or keyboard controls.

Mouse controls: click a task checkbox to synchronize it, use the pager arrows to change task pages, click Refresh to reload both services, click Collapse for the compact view, and click “View Today” or “All caught up!” to expand after a successful task load. A Notion load error intentionally remains collapsed.

###############################################
Exempt Code
###############################################

Only source sections personally marked `EXEMPT` are exempt; neither service file is exempt as a whole.

- In `notion_service.py`, the marked external PATCH-request operations encode, send, read, and decode the authenticated Notion update.
- In `google_calendar_service.py`, the marked OAuth operations use Google's libraries for authorization, token loading, refreshing, and storage.
- In `google_calendar_service.py`, the marked client operations build the Calendar API service and make the external request.

Notion pagination, week/day selection, recursion, task organization, synchronization behavior, Calendar filtering choices, response processing, formatting, MVC state, drawing, and interactions remain code I can explain.

