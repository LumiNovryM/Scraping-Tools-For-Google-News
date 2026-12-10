"""Tahap 2: decode link Google News lalu ambil isi berita."""
import time

import trafilatura
from googlenewsdecoder import gnewsdecoder

import config
from src.db import connect

MAX_DECODE_FAILS = 10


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
                    print("Gagal beruntun, kemungkinan kena limit. Coba lagi nanti dengan --retry")
                    break
                time.sleep(10)
                continue
            fails = 0
            url = result["decoded_url"]

        try:
            html = trafilatura.fetch_url(url)
            text = trafilatura.extract(html, include_comments=False) if html else None
        except Exception as error:  # satu situs error jangan menghentikan semuanya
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
