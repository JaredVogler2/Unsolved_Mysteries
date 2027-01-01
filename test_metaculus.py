import unittest

from source_metaculus import parse


def card(url, prize="$3,000", timing="Ends 2 days from now"):
    return (f'<a href="{url}"><div><span>{prize}</span> PRIZE POOL</div>'
            f'<div>123</div><h6>Space &amp; Science</h6><p>{timing}</p></a>')


class TournamentTests(unittest.TestCase):
    def test_live_upcoming_and_duplicates(self):
        html = (card("/tournament/Space/") +
                card("https://metaculus.com/tournament/Space?ref=1") +
                card("/index/test-2/", "$5,500", "Starts 3 weeks from now"))
        self.assertEqual(parse(html), [
            dict(title="Space & Science", url="https://www.metaculus.com/tournament/Space/",
                 prize="$3,000 prize pool", timing="Ends 2 days from now"),
            dict(title="Space & Science", url="https://www.metaculus.com/index/test-2/",
                 prize="$5,500 prize pool", timing="Starts 3 weeks from now"),
        ])

    def test_exclusions(self):
        html = (card("/tournament/a/", "NO") + card("/index/b/", "$0") +
                card("/tournament/c/", timing="Pending resolutions") +
                card("/tournament/d/", timing="Ended 1 month ago") +
                card("https://www.metaculus.com.evil.org/index/e/") +
                card("/tournament/../") + card("/questions/f/"))
        self.assertEqual(parse(html), [])

    def test_unrecognized_page(self):
        with self.assertRaises(ValueError):
            parse("<h1>Access denied</h1>")
