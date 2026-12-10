import argparse

import config
from src import collect, content, export, status


def main():
    parser = argparse.ArgumentParser(description="Scraping berita Google News")
    parser.add_argument("step", choices=["collect", "content", "export", "all", "check"])
    parser.add_argument("--test", action="store_true", help="coba 1 bulan terakhir saja")
    parser.add_argument("--retry", action="store_true", help="ulangi yang gagal (content)")
    args = parser.parse_args()

    if args.step == "check":
        ok, info = status.check()
        print(f"[{status.now()}] {'SUDAH BISA' if ok else 'BELUM BISA'}: {info}")
        return

    if args.test:
        config.START_DATE = config.END_DATE.replace(day=1)
        config.DB_PATH = "data/test.db"
        config.OUTPUT_PATH = "output/test.xlsx"

    if args.step in ("collect", "all"):
        collect.run()
    if args.step in ("content", "all"):
        content.run(args.retry)
    if args.step in ("export", "all"):
        export.run()


if __name__ == "__main__":
    main()
