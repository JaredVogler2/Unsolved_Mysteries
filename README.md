# Unsolved Mysteries

Find paid research problems that an independent researcher can test with a phone, existing AI subscriptions and a $0 starting budget.

**[Open the shortlist](REPORT.md)** · [Jump to unreviewed leads](REPORT.md#directory-leads) · [Start a first experiment](FIRST_TEST.md)

The shortlist shows individual award amounts, shared pools, eligibility, AI rules, publication requirements and deadlines in US Eastern time. Listings are leads. A prize only becomes income when it is paid.

## Start on your phone

1. Open the shortlist. For a quick first project try the Vesuvius [browser tutorial](https://scrollprize.org/get_started).
2. Check the linked sponsor rules. Confirm eligibility, the next cutoff, tool and data permissions, and the steps required to receive money.
3. Follow the [first test](FIRST_TEST.md) with Claude Code or Codex. Ask the other to check the result independently.

This repository is public. Keep unpublished discoveries, private files, credentials, payment information and contest data out of commits, issues, pull requests and logs. Only share evidence the sponsor permits.

## Refresh

Open [Build shortlist](https://github.com/JaredVogler2/Unsolved_Mysteries/actions/workflows/shortlist.yml) in your phone browser, select **Run workflow** on main, then open the finished run’s **Summary**. If GitHub requests it, enable Actions first. The read-only run tests the code and builds a new report in the summary. It checks DrivenData and the monthly Vesuvius deadline live. Metaculus returned HTTP 403 on the GitHub runner, so this run labels its saved snapshot. The saved repository copy stays unchanged. There is no schedule or automatic submission.

Alternatively, use this prompt in a coding session connected to this repository.

> Run python3 -m unittest discover -v and then python3 radar.py --refresh. Show the changed listings, any failed sources and three leads worth checking for solo entrants in the US. Link to official terms for any claim about AI use or payout. No paid calls, signups or submissions.

The report builds with Python 3.11+ on Linux or macOS, system time zone data and curl. No pip packages, model keys, or paid services are required.

~~~sh
python3 radar.py            # Offline build from saved listings
python3 radar.py --refresh  # Three public page requests
python3 -m unittest discover -v
~~~

## What updates

- [DrivenData](https://www.drivendata.org/competitions/) covers active cash competitions hosted on DrivenData. Externally hosted contests are skipped.
- [Metaculus](https://www.metaculus.com/tournaments/) covers paid live and upcoming tournament cards. Verify whether entries are still accepted and whether bots are allowed for each tournament.
- [Reviewed opportunities](reviewed.json) are curated in priority order. The refresh does not verify or rewrite sponsor terms. Review these manually, including Vesuvius. The monthly Vesuvius cutoff alone is read from the public prize page. Each cutoff describes a specific milestone. Passing it may leave other rounds available.

The builder merges matching links, flags old snapshots and separates past cutoffs. A directory failure or empty result preserves its last saved listings, prints a warning and returns a nonzero exit code. Always check the timestamp on relative dates. To update the repository copy, review the changes to REPORT.md and listings.json before committing.
