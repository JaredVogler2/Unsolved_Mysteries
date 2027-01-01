"""Discover paid competitions from the public Metaculus tournament cards."""

import re
from html.parser import HTMLParser

URL = "https://www.metaculus.com/tournaments/"
_LINK = re.compile(
    r"(?:https://(?:www\.)?metaculus\.com)?"
    r"(/(?:tournament|index)/[A-Za-z0-9_-]+)/?(?:[?#].*)?"
)
_POOL = re.compile(r"(NO|\$[\d,]+(?:\.\d{2})?)\s+PRIZE POOL\b", re.I)
_FUTURE = re.compile(r"(?:Starts|Ends) .+ from now", re.I)


class _Cards(HTMLParser):
    def __init__(self):
        super().__init__()
        self.url = None
        self.recognized = False
        self.results = {}

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            match = _LINK.fullmatch(dict(attrs).get("href") or "")
            self.url = f"https://www.metaculus.com{match[1]}/" if match else None
            self.parts = {"label": [], "title": [], "timing": []}
            self.field = "label"
        elif self.url:
            if re.fullmatch(r"h[1-6]", tag):
                self.field = "title"
            elif tag == "p":
                self.field = "timing"

    def handle_data(self, data):
        if self.url:
            self.parts[self.field].append(data)

    def handle_endtag(self, tag):
        if not self.url:
            return
        if tag == "a":
            self._finish_card()
            self.url = None
        elif tag == "p" or re.fullmatch(r"h[1-6]", tag):
            self.field = "label"

    def _finish_card(self):
        def clean(field):
            return " ".join(" ".join(self.parts[field]).split())

        pool = _POOL.match(clean("label"))
        title = clean("title")
        timing = clean("timing")
        if not pool or not title or not timing:
            return
        if re.match(r"(Pending|Ended|Archived|Closed)\b", timing, re.I):
            self.recognized = True
            return
        if not _FUTURE.fullmatch(timing):
            return
        self.recognized = True
        amount = pool[1]
        if amount.startswith("$") and re.search("[1-9]", amount):
            self.results[self.url] = {
                "title": title,
                "url": self.url,
                "prize": f"{amount} prize pool",
                "timing": timing,
            }


def parse(html: str) -> list[dict[str, str]]:
    """Return one record per cash tournament, preserving listing order."""
    parser = _Cards()
    parser.feed(html)
    parser.close()
    if not parser.recognized:
        raise ValueError("No recognizable Metaculus tournament cards found")
    return list(parser.results.values())
