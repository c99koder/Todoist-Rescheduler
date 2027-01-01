#!/usr/bin/python3

#  Copyright (C) 2027 Sam Steele
#  Licensed under the Apache License, Version 2.0 (the "License");
#  you may not use this file except in compliance with the License.
#  You may obtain a copy of the License at
#
#  http://www.apache.org/licenses/LICENSE-2.0
#
#  Unless required by applicable law or agreed to in writing, software
#  distributed under the License is distributed on an "AS IS" BASIS,
#  WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
#  See the License for the specific language governing permissions and
#  limitations under the License.

import sys, time, datetime, traceback
from todoist_api_python.api import TodoistAPI

TODOIST_ACCESS_TOKEN = '' #At the bottom of Settings > Integrations in the web/desktop app

MAX_ATTEMPTS = 5
RETRY_DELAY = 30  # seconds

if len(sys.argv) != 2:
	print("Usage: " + sys.argv[0] + " label")
	sys.exit(0)

def reschedule_label(api, label):
	pages = api.get_tasks(label=label)
	for page in pages:
		for item in page:
			date = item.due.date
			if isinstance(date, datetime.date) and not isinstance(date, datetime.datetime):
				date = datetime.datetime.combine(date, datetime.datetime.min.time())

			if date < datetime.datetime.now():
				print("Overdue (" + label + "): " + str(date) + " - " + item.content)
				api.update_task(task_id=item.id, due_string=item.due.string)

label = sys.argv[1]
api = TodoistAPI(TODOIST_ACCESS_TOKEN)

for attempt in range(1, MAX_ATTEMPTS + 1):
	try:
		reschedule_label(api, label)
		break
	except Exception:
		print("todoist-rescheduler (" + label + "): attempt " + str(attempt) + "/" + str(MAX_ATTEMPTS) + " failed", file=sys.stderr)
		traceback.print_exc()
		if attempt == MAX_ATTEMPTS:
			sys.exit(1)
		time.sleep(RETRY_DELAY)