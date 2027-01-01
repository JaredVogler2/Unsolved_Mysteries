import io
import json
import unittest
from contextlib import redirect_stderr
from datetime import datetime, timezone

import radar
from test_metaculus import card

NOW = datetime(2027, 1, 2, tzinfo=timezone.utc)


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
