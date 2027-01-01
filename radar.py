"""Build a phone-readable shortlist. No network access unless --refresh is set."""
import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from html import escape
from pathlib import Path
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

import source_drivendata
import source_metaculus
import source_vesuvius

ROOT = Path(__file__).resolve().parent
EASTERN = ZoneInfo("America/New_York")
SOURCES = {"DrivenData": source_drivendata, "Metaculus": source_metaculus}


def fetch(url):
    # Only fetch fixed directory URLs. Never open discovered links.
    return subprocess.run(
        ["curl", "-q", "--fail", "--silent", "--show-error", "--compressed",
         "--proto", "=https", "--max-time", "25", "--max-filesize", "8000000", url],
        check=True, stdout=subprocess.PIPE,
    ).stdout.decode("utf-8")


def refresh(previous, now, download=fetch, saved_metaculus=False):
    """Refresh independently so an outage can't erase either last good snapshot."""
    result, failed = {}, []
    for name, source in {**SOURCES, "Vesuvius": source_vesuvius}.items():
        if saved_metaculus and name == "Metaculus":
            if name in previous:
                result[name] = previous[name]
            continue
        try:
            items = source.parse(download(source.URL))
            if not items:
                raise ValueError("No cash listings found. Check the directory manually.")
            key = "cutoff" if name == "Vesuvius" else "items"
            result[name] = {"as_of": now.isoformat(timespec="minutes"), key: items}
        except (OSError, ValueError, subprocess.CalledProcessError) as exc:
            print(f"{name}: {exc}", file=sys.stderr)
            failed.append(name)
            if name in previous:
                result[name] = previous[name]
    return result, failed


def eastern(ts):
    date = datetime.fromisoformat(ts)
    if date.tzinfo is None:
        raise ValueError(f"Missing UTC offset in {ts}")
    return date.astimezone(EASTERN)


def label(ts):
    return eastern(ts).strftime("%b %-d, %Y · %-I:%M %p %Z")


def plain(text):
    # Directory text must not turn into Markdown, mentions, or HTML.
    text = escape(" ".join(text.split()), quote=False)
    return re.sub(r"([\\\x60*_{}\[\]()#+!|~@])", r"\\\1", text)


def link(title, url):
    if not re.fullmatch(r"https://[a-zA-Z0-9.-]+/[\w./#%-]*", url):
        raise ValueError(f"Unexpected source URL {url!r}")
    return f"[{plain(title)}]({url})"


def deadline_status(item, now):
    if not item["deadline"]:
        return "Check next cutoff"
    gap = eastern(item["deadline"]) - now
    if gap <= timedelta(0):
        return "Cutoff passed"
    if gap <= timedelta(days=7):
        return "Within 7 days"
    return "Upcoming cutoff"


def group_leads(reviewed, listings, now):
    # Preserve editorial priority. Matching a listing never updates the rules.
    known = {row["url"].rstrip("/") for row in reviewed}
    active, passed, new = [], [], []
    for item in reviewed:
        dest = passed if deadline_status(item, now) == "Cutoff passed" else active
        dest.append(item)
    for source, snapshot in listings.items():
        for item in snapshot.get("items", []):
            url = item["url"].rstrip("/")
            if url in known:
                continue
            if urlsplit(url).netloc != urlsplit(SOURCES[source].URL).netloc:
                raise ValueError("Off-site listing")
            known.add(url)
            new.append(dict(item, source=source, as_of=snapshot["as_of"]))
    return active, passed, new


def report(reviewed, listings, now, failed, saved_metaculus=False):
    active, passed, new = group_leads(reviewed, listings, now)
    out = ["# Unsolved Mysteries · Shortlist", "",
           f"Built {label(now.isoformat())} · Eastern time", "",
           f"**{len(active)} reviewed** · **{len(new)} to check** · **{len(passed)} past cutoff**", "",
           "Prize pools can be split among many winners. Budget $0 for the first test. "
           "Confirm the current rules before investing time or uploading data.", ""]
    if failed:
        out += ["> **Refresh incomplete** — " + ", ".join(failed)
                + ". Check the snapshot dates below. Earlier listings may have closed.", ""]
    if saved_metaculus:
        out += ["**Metaculus** · Saved snapshot only. GitHub runners could not access this directory.", ""]
    out += ["## Reviewed opportunities", ""]
    for i, item in enumerate(active, 1):
        if item["id"] == "vesuvius-progress" and "Vesuvius" in listings:
            snap = listings["Vesuvius"]
            current = eastern(snap["cutoff"]) > now
            note = f"Monthly judging. Page checked {label(snap['as_of'])}."
            if not current:
                note += f" Last posted cutoff passed ({label(snap['cutoff'])}). Check the next round."
            item = dict(item, deadline=snap["cutoff"] if current else None, cutoff=note)
        due = label(item["deadline"]) if item["deadline"] else "No verified date"
        status = deadline_status(item, now)
        if (now.astimezone(EASTERN).date() - datetime.fromisoformat(item["checked"]).date()).days > 30:
            status += " · Review over 30 days old"
        out += [f"### {i}. {link(item['title'], item['url'])}", "",
                f"**{item['award']}**", "",
                f"**{status}** · {due}", "", item["cutoff"], "",
                f"**First test** · {item['first_step']}", "",
                f"- **Cost** · {item['cost']}",
                f"- **Eligibility** · {item['eligibility']}",
                f"- **AI use** · {item['ai']}",
                f"- **Sharing** · {item['rights']}",
                f"- **Payment** · {item['payout']}", "",
                f"{link('Official rules', item['rules_url'])} · Reviewed {item['checked']}", ""]
    out += ["## Directory leads", "",
            "Unreviewed. Check eligibility, AI restrictions, deadlines, rights and payment. "
            "Relative times refer to each directory snapshot.", ""]
    for name, source in SOURCES.items():
        snap = listings.get(name)
        when = label(snap["as_of"]) if snap else "No snapshot"
        out += [f"### {link(name, source.URL)} · {when}", ""]
        if snap and now - eastern(snap["as_of"]) > timedelta(days=1):
            out += ["**Older snapshot** · Refresh before relying on relative times.", ""]
        found = [row for row in new if row["source"] == name]
        if not found:
            out += ["No additional listings in this snapshot." if snap else "Check the directory directly."]
        for row in found:
            out += [f"- {link(row['title'], row['url'])} — {plain(row['prize'])} · {plain(row['timing'])}"]
        out += [""]
    if passed:
        out += ["## Past cutoff", ""]
        for row in passed:
            out += [f"- {link(row['title'], row['url'])} · {label(row['deadline'])} · {row['cutoff']}"]
    return "\n".join(out).strip() + "\n"


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--refresh", action="store_true", help="Fetch public prize directories and the monthly scroll cutoff")
    cli.add_argument("--saved-metaculus", action="store_true",
                     help="Use the saved Metaculus listing on GitHub runners")
    args = cli.parse_args()
    now = datetime.now(timezone.utc)
    reviewed = json.loads((ROOT / "reviewed.json").read_text())
    cache = ROOT / "listings.json"
    listings = json.loads(cache.read_text()) if cache.exists() else {}
    failed = []
    if args.refresh:
        listings, failed = refresh(listings, now, saved_metaculus=args.saved_metaculus)
    md = report(reviewed, listings, now, failed, args.saved_metaculus)
    if args.refresh:
        cache.write_text(json.dumps(listings, indent=2, ensure_ascii=False) + "\n")
    (ROOT / "REPORT.md").write_text(md)
    print("Built REPORT.md")
    return int(bool(failed))


if __name__ == "__main__":
    raise SystemExit(main())
