import io
import json
import unittest
from contextlib import redirect_stderr
from datetime import datetime, timezone

import radar
from test_metaculus import card

NOW = datetime(2027, 1, 2, tzinfo=timezone.utc)


SCROLL = ('<h2 id="progress-prizes">Monthly</h2>'
          '<p>The next deadline is 11:59pm Pacific, June 30th, 2027!</p>')


class RadarTest(unittest.TestCase):
    def test_dates(self):
        self.assertEqual(radar.label("2027-06-25T23:59:00-07:00"), "Jun 26, 2027 · 2:59 AM EDT")
        with self.assertRaises(ValueError):
            radar.eastern("2027-01-01")
        for ts, status in [(None, "Check next cutoff"), (NOW.isoformat(), "Cutoff passed"),
                           ("2027-01-08T20:15:00Z", "Within 7 days")]:
            self.assertEqual(radar.deadline_status({"deadline": ts}, NOW), status)

    def test_snapshot_and_terms(self):
        reviewed = json.loads((radar.ROOT / "reviewed.json").read_text())
        cache = json.loads((radar.ROOT / "listings.json").read_text())
        self.assertEqual(len(reviewed), len({item["id"] for item in reviewed}))
        self.assertEqual(len(reviewed), len({item["url"] for item in reviewed}))
        for item in reviewed:
            for field in ("title", "url", "rules_url", "award", "eligibility", "ai",
                          "rights", "cutoff", "payout", "first_step", "cost"):
                self.assertTrue(item[field].strip())
        radar.report(reviewed, cache, NOW, [])

    def test_no_duplicate_or_reopened_past_deadline(self):
        old = dict(url="https://www.metaculus.com/tournament/past/", deadline=NOW.isoformat())
        cache = {"Metaculus": dict(as_of=NOW.isoformat(), items=[old, old])}
        self.assertEqual(radar.group_leads([old], cache, NOW), ([], [old], []))

    def test_partial_failure_and_stale_warning(self):
        prior = {"DrivenData": {"as_of": "2026-12-25T12:00:00Z", "items": []}}
        def download(url):
            if "drivendata" in url:
                raise TimeoutError("No response")
            if "scrollprize" in url:
                return SCROLL
            return card("/tournament/ok/")
        with redirect_stderr(io.StringIO()):
            result, failed = radar.refresh(prior, NOW, download)
        self.assertEqual(result["DrivenData"], prior["DrivenData"])
        text = radar.report([], result, NOW, failed)
        for fragment in ("Refresh incomplete", "Older snapshot", "Space &amp; Science"):
            self.assertIn(fragment, text)

    def test_hostile_markup(self):
        link = radar.link("a](bad)\n<img>", "https://example.org/a")
        self.assertNotIn("](bad)", link)
        self.assertNotIn("<img>", link)
        with self.assertRaises(ValueError):
            radar.link("broken", "https://example.org/a)bad")

    def test_monthly_only(self):
        self.assertEqual(radar.source_vesuvius.parse(SCROLL), "2027-06-30T23:59:00-07:00")
        with self.assertRaises(ValueError):
            radar.source_vesuvius.parse(SCROLL.replace("progress-prizes", "another-prize"))

    def test_github_snapshot_mode(self):
        prior = {"Metaculus": {"as_of": NOW.isoformat(), "items": []}}
        def download(url):
            self.assertNotIn("metaculus", url)
            return SCROLL
        with redirect_stderr(io.StringIO()):
            data, failed = radar.refresh(prior, NOW, download, saved_metaculus=True)
        self.assertEqual(failed, ["DrivenData"])
        self.assertEqual(data["Metaculus"], prior["Metaculus"])
        reviewed = json.loads((radar.ROOT / "reviewed.json").read_text())
        self.assertIn("Jul 1, 2027", radar.report(reviewed, data, NOW, failed))
        later = datetime(2027, 7, 2, tzinfo=timezone.utc)
        self.assertIn("Last posted cutoff passed", radar.report(reviewed, data, later, failed))
