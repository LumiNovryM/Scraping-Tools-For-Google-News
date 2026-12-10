import random
import time
from calendar import timegm
from datetime import date, datetime, timedelta, timezone
from urllib.parse import urlencode

import feedparser
import requests

import config
from src import status
from src.db import connect, save_article

LIMIT = 100 
WIB = timezone(timedelta(hours=7))
COOLDOWN_MINUTES = (10, 15, 30)


def month_windows(start, end):
    current = start
    while current <= end:
        next_month = date(current.year + current.month // 12, current.month % 12 + 1, 1)
        yield current, min(next_month, end + timedelta(days=1))
        current = next_month


def wait_until_unblocked(problem):
    blocked_since = time.monotonic()
    print(f"\n[{status.now()}] STATUS: BERHENTI SEMENTARA - {problem}")
    attempt = 0
    while True:
        minutes = COOLDOWN_MINUTES[min(attempt, len(COOLDOWN_MINUTES) - 1)]
        attempt += 1
        status.countdown(minutes, blocked_since)
        ok, info = status.check()
        waited = status.duration(time.monotonic() - blocked_since)
        if ok:
            print(f"[{status.now()}] STATUS: SUDAH BISA ({info}), total menunggu {waited}\n")
            return
        print(f"[{status.now()}] Cek ke-{attempt}: {info}, total menunggu {waited}")


def fetch(keyword, start, stop, edition):
    query = f'"{keyword}" after:{start - timedelta(days=1)} before:{stop + timedelta(days=1)}'
    url = "https://news.google.com/rss/search?" + urlencode({"q": query, **edition})
    while True:
        try:
            response = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=config.TIMEOUT)
            if response.status_code == 200:
                time.sleep(config.DELAY_SECONDS + random.uniform(0, 3))
                return feedparser.parse(response.content).entries
            problem = f"IP diblokir (HTTP {response.status_code})"
        except requests.RequestException as error:
            problem = f"koneksi bermasalah ({type(error).__name__})"
        wait_until_unblocked(problem)


def to_item(entry, start, stop):
    published = datetime.fromtimestamp(timegm(entry.published_parsed), WIB).date()
    if not start <= published < stop:
        return None
    source = entry.get("source", {})
    name = source.get("title", "")
    return {
        "google_url": entry.link,
        "title": entry.title.removesuffix(f" - {name}").strip(),
        "source": name,
        "source_url": source.get("href", ""),
        "published": published.isoformat(),
    }


def collect_window(con, keyword, start, stop, edition):
    entries = fetch(keyword, start, stop, edition)
    days = (stop - start).days
    if len(entries) >= LIMIT and days > 1:
        middle = start + timedelta(days=days // 2)
        collect_window(con, keyword, start, middle, edition)
        collect_window(con, keyword, middle, stop, edition)
        return
    if len(entries) >= LIMIT:
        print(f"  PERINGATAN: {start} mentok {LIMIT} hasil, mungkin ada yang terlewat")
    for entry in entries:
        item = to_item(entry, start, stop)
        if item:
            save_article(con, keyword, item)
    con.commit()


def run():
    con = connect()
    for keyword in config.KEYWORDS:
        for edition in config.EDITIONS:
            for start, stop in month_windows(config.START_DATE, config.END_DATE):
                key = f"{keyword}|{edition['ceid']}|{start}|{stop}"
                if con.execute("SELECT 1 FROM done_windows WHERE window_key = ?", (key,)).fetchone():
                    continue
                print(f"{keyword} [{edition['ceid']}] {start:%Y-%m}")
                collect_window(con, keyword, start, stop, edition)
                con.execute("INSERT INTO done_windows VALUES (?)", (key,))
                con.commit()
    total = con.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
    print(f"Total berita terkumpul: {total}")
    con.close()
