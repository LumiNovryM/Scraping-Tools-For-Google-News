import time
from datetime import datetime, timedelta, timezone

import requests

import config

WIB = timezone(timedelta(hours=7))
CHECK_URL = "https://news.google.com/rss/search?q=indonesia&hl=id&gl=ID&ceid=ID:id"


def now():
    return datetime.now(WIB).strftime("%H:%M:%S")


def duration(seconds):
    minutes, seconds = divmod(int(seconds), 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


def check():
    try:
        response = requests.get(CHECK_URL, headers={"User-Agent": "Mozilla/5.0"},
                                timeout=config.TIMEOUT)
    except requests.RequestException as error:
        return False, f"koneksi bermasalah ({type(error).__name__})"
    if response.status_code == 200:
        return True, "HTTP 200"
    if response.status_code in (429, 503):
        return False, f"IP masih diblokir (HTTP {response.status_code})"
    return False, f"HTTP {response.status_code}"


def countdown(minutes, blocked_since):
    end = time.monotonic() + minutes * 60
    while (left := end - time.monotonic()) > 0:
        waited = time.monotonic() - blocked_since
        print(f"\r  Sudah menunggu {duration(waited)} | cek lagi dalam {duration(left)}   ",
              end="", flush=True)
        time.sleep(min(1, left))
    print()
