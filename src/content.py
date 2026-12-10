import time

import requests
import trafilatura
from googlenewsdecoder import gnewsdecoder

import config
from src import status
from src.db import connect

MAX_DECODE_FAILS = 10
COOLDOWN_MINUTES = 30
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/140.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9,id;q=0.8",
}


def extract(html):
    return trafilatura.extract(html, include_comments=False) if html else None


def get_text(url):
    text = extract(trafilatura.fetch_url(url))
    if text:
        return text
    response = requests.get(url, headers=HEADERS, timeout=config.TIMEOUT)
    return extract(response.content) if response.ok else None


def run(retry=False):
    con = connect()
    statuses = ("pending", "decode_failed", "no_content") if retry else ("pending",)
    marks = ",".join("?" * len(statuses))
    rows = con.execute(
        f"SELECT google_url, url FROM articles WHERE status IN ({marks})", statuses
    ).fetchall()
    fails = 0

    for number, row in enumerate(rows, 1):
        print(f"[{number}/{len(rows)}]", end=" ", flush=True)
        url = row["url"]
        if not url:
            result = gnewsdecoder(row["google_url"], interval=config.DELAY_SECONDS)
            if not result.get("success"):
                fails += 1
                print("gagal decode:", result.get("message"))
                con.execute(
                    "UPDATE articles SET status = 'decode_failed' WHERE google_url = ?",
                    (row["google_url"],),
                )
                con.commit()
                if fails >= MAX_DECODE_FAILS:
                    print(f"Gagal beruntun, kemungkinan kena limit. Istirahat {COOLDOWN_MINUTES} menit")
                    status.countdown(COOLDOWN_MINUTES, time.monotonic())
                    fails = 0
                time.sleep(10)
                continue
            fails = 0
            url = result["decoded_url"]

        try:
            text = get_text(url)
        except Exception as error:
            print("error:", error, end=" ")
            text = None

        status = "ok" if text else "no_content"
        con.execute(
            "UPDATE articles SET url = ?, content = ?, status = ? WHERE google_url = ?",
            (url, text, status, row["google_url"]),
        )
        con.commit()
        print(status, url[:80])

    con.close()
