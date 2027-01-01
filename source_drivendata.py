"""Read the public DrivenData directory without following external listings."""

import re
from html.parser import HTMLParser

URL = "https://www.drivendata.org/competitions/"
_DETAIL = re.compile(
    r"(?:https://(?:www\.)?drivendata\.org)?/competitions/([1-9][0-9]*/[A-Za-z0-9_-]+)/?"
)


class _Directory(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows = []
        self.found = False
        self.depth = 0
        self.card_depth = 0
        self.in_title = False
        self.span_depth = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = (attrs.get("class") or "").split()
        if tag == "div":
            if not self.depth and attrs.get("id") == "active_competitions":
                self.found = True
                self.depth = 1
                return
            if not self.depth:
                return
            self.depth += 1
            if ({"active-comp", "prize-comp"} <= set(classes)
                    and attrs.get("data-status_active") == "1"):
                purse = attrs.get("data-total_prize_purse") or ""
                if not re.fullmatch(r"[0-9]+(?:\.0+)?", purse):
                    raise ValueError("Unexpected DrivenData prize amount")
                if int(purse.split(".")[0]):
                    self.card_depth = self.depth
                    self.fields = {"title": [], "prize": [], "end-date": []}
                    self.deadline = ""
                    self.href = ""
        if not self.card_depth:
            return
        if tag == "h3" and "panel-competition-title" in classes:
            self.in_title = True
        elif tag == "a" and self.in_title:
            self.href = attrs.get("href") or ""
        elif tag == "span":
            if self.span_depth:
                self.span_depth += 1
            elif "end-date" in classes or "prize" in classes:
                self.span_depth = 1
                self.field = "prize" if "prize" in classes else "end-date"
                if self.field == "end-date":
                    self.deadline = attrs.get("title") or ""

    def handle_data(self, data):
        if self.in_title:
            self.fields["title"].append(data)
        if self.span_depth:
            self.fields[self.field].append(data)

    def handle_endtag(self, tag):
        if tag == "h3":
            self.in_title = False
        elif tag == "span" and self.span_depth:
            self.span_depth -= 1
        elif tag == "div" and self.depth:
            if self.depth == self.card_depth:
                self.finish_card()
                self.card_depth = 0
            self.depth -= 1

    def finish_card(self):
        fields = {k: " ".join("".join(v).split()) for k, v in self.fields.items()}
        if not fields["title"] or not self.href:
            raise ValueError("Missing DrivenData competition title or link")
        match = _DETAIL.fullmatch(self.href)
        if match:
            if not fields["prize"]:
                raise ValueError("Missing DrivenData cash prize display")
            self.rows.append({
                "title": fields["title"],
                "url": URL + match[1] + "/",
                "prize": fields["prize"] + " prize pool",
                "timing": self.deadline or fields["end-date"],
            })


def parse(html: str) -> list[dict[str, str]]:
    directory = _Directory()
    directory.feed(html)
    directory.close()
    if not directory.found or directory.depth:
        raise ValueError("Missing or incomplete DrivenData active competitions list")
    return directory.rows
