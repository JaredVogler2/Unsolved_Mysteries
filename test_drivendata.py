import unittest

from source_drivendata import parse


CARD = """
<div class="panel-container active-comp prize-comp"
     data-status_active="1" data-total_prize_purse="2000.0">
  <div><h3 class="panel-competition-title">
    <a href="/competitions/32/space/">Stars &amp; Planets</a>
  </h3></div>
  <span class="prize"><strong>€2,000</strong></span>
  <span class="end-date"><strong>7&nbsp;weeks</strong> <span>left</span></span>
</div>"""


def listing(cards):
    return f'<div id="active_competitions">{cards}</div>'


class DrivenDataTest(unittest.TestCase):
    def test_only_active_cash_listings(self):
        free = CARD.replace("2000.0", "0")
        ended = CARD.replace("active-comp", "completed-comp")
        self.assertEqual(parse(listing(CARD + free + ended) + CARD), [{
            "title": "Stars & Planets",
            "url": "https://www.drivendata.org/competitions/32/space/",
            "prize": "€2,000 prize pool",
            "timing": "7 weeks left",
        }])

    def test_absolute_url_and_deadline(self):
        card = CARD.replace("/competitions/", "https://drivendata.org/competitions/")
        card = card.replace('class="end-date"', 'class="end-date" title="Feb 2 UTC"')
        row, = parse(listing(card))
        self.assertEqual(row["url"], "https://www.drivendata.org/competitions/32/space/")
        self.assertEqual(row["timing"], "Feb 2 UTC")

    def test_ignore_offsite_and_non_detail_links(self):
        for link in ("https://drivendata.org.example/competitions/32/space/",
                     "//example.org/competitions/32/space/", "/competitions/search/"):
            self.assertEqual(parse(listing(CARD.replace("/competitions/32/space/", link))), [])

    def test_empty_and_unrecognized(self):
        self.assertEqual(parse(listing("")), [])
        for html in ("<p>Unavailable</p>", listing(CARD)[:-6]):
            with self.assertRaises(ValueError):
                parse(html)
