"""Read only the dated monthly announcement, never infer the next month."""
import re
from datetime import datetime
from html import unescape
from zoneinfo import ZoneInfo

URL = "https://scrollprize.org/prizes"


def parse(html):
    for section in re.split(r"<h2\b", html, flags=re.I)[1:]:
        attrs, _, content = section.partition(">")
        if 'id="progress-prizes"' not in attrs:
            continue
        text = " ".join(unescape(re.sub("<[^>]*>", " ", content)).split())
        match = re.search(
            r"next deadline is (\d{1,2}:\d{2})\s*([ap]m) Pacific, "
            r"([A-Za-z]+ \d{1,2})(?:st|nd|rd|th)?, (\d{4})", text, re.I)
        if match:
            date = datetime.strptime(" ".join(match.groups()), "%I:%M %p %B %d %Y")
            return date.replace(tzinfo=ZoneInfo("America/Los_Angeles")).isoformat()
    raise ValueError("Monthly deadline format changed. Check the progress prize page.")
