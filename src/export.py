import re
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse

from openpyxl import Workbook
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Font, PatternFill

import config
from src.db import connect

CATEGORIES = ("Nasional", "Internasional")
HEADERS = ["No", "Tanggal", "Keyword", "Judul", "Sumber", "Link", "Isi Berita"]
WIDTHS = [6, 12, 22, 60, 22, 45, 80]
NO_CONTENT = "(isi tidak bisa diambil)"


def category(row):
    link = row["source_url"] or row["url"] or ""
    domain = urlparse(link).netloc.lower().removeprefix("www.")
    national = domain.endswith(".id") or any(
        domain == d or domain.endswith("." + d) for d in config.NATIONAL_DOMAINS
    )
    return "Nasional" if national else "Internasional"


def deduplicate(rows):
    unique, urls, titles = [], {}, {}
    for row in map(dict, rows):
        title_key = (re.sub(r"\W+", "", row["title"].lower()), (row["source"] or "").lower())
        found = urls.get(row["url"]) if row["url"] else None
        found = found or titles.get(title_key)
        if found:
            merged = found["keywords"].split("; ") + row["keywords"].split("; ")
            found["keywords"] = "; ".join(dict.fromkeys(merged))
            continue
        unique.append(row)
        titles[title_key] = row
        if row["url"]:
            urls[row["url"]] = row
    return unique


def clean(value):
    if isinstance(value, str):
        return ILLEGAL_CHARACTERS_RE.sub("", value)[:32767]
    return value


def append_row(ws, values):
    ws.append([clean(v) for v in values])
    for cell in ws[ws.max_row]:
        if isinstance(cell.value, str):
            cell.data_type = "s"


def style_header(ws, widths):
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="1F4E78")
    for index, width in enumerate(widths):
        ws.column_dimensions[chr(65 + index)].width = width
    ws.freeze_panes = "A2"


def data_sheet(wb, name, rows):
    ws = wb.create_sheet(name)
    ws.append(HEADERS)
    for number, row in enumerate(rows, 1):
        link = row["url"] or row["google_url"]
        append_row(ws, [number, row["published"], row["keywords"], row["title"],
                        row["source"], link, row["content"] or NO_CONTENT])
        cell = ws.cell(ws.max_row, 6)
        cell.hyperlink = link
        cell.style = "Hyperlink"
        for item in ws[ws.max_row]:
            item.alignment = Alignment(vertical="top")
    style_header(ws, WIDTHS)
    ws.auto_filter.ref = ws.dimensions


def chart_sheet(wb, name, title, headers, table):
    ws = wb.create_sheet(name)
    ws.append(headers)
    for values in table:
        append_row(ws, values)
    style_header(ws, [30] + [16] * (len(headers) - 1))
    if not table:
        return
    chart = BarChart()
    chart.title = title
    chart.title.overlay = False
    chart.varyColors = False
    chart.x_axis.delete = False
    chart.y_axis.delete = False
    chart.width, chart.height = 24, 12
    last = len(table) + 1
    chart.add_data(Reference(ws, min_col=2, max_col=len(headers), min_row=1, max_row=last),
                   titles_from_data=True)
    chart.set_categories(Reference(ws, min_col=1, min_row=2, max_row=last))
    if len(headers) == 2:
        chart.legend = None
    else:
        chart.legend.position = "b"
        chart.legend.overlay = False
    ws.add_chart(chart, "E2")


def run():
    con = connect()
    rows = deduplicate(con.execute("SELECT * FROM articles ORDER BY published").fetchall())
    con.close()
    if not rows:
        print("Belum ada data. Jalankan: python main.py collect")
        return

    for row in rows:
        row["category"] = category(row)
    years = range(config.START_DATE.year, config.END_DATE.year + 1)

    wb = Workbook()
    wb.remove(wb.active)

    per_year = Counter((r["published"][:4], r["category"]) for r in rows)
    chart_sheet(wb, "Grafik Per Tahun", "Jumlah Berita per Tahun", ["Tahun", *CATEGORIES],
                [[str(y), *(per_year[(str(y), c)] for c in CATEGORIES)] for y in years])

    per_keyword = Counter(k for r in rows for k in r["keywords"].split("; "))
    chart_sheet(wb, "Grafik Per Keyword", "Jumlah Berita per Keyword", ["Keyword", "Jumlah"],
                [[k, per_keyword[k]] for k in config.KEYWORDS])

    per_source = Counter(r["source"] or "(tidak diketahui)" for r in rows)
    chart_sheet(wb, "Grafik Top Sumber", "Top 10 Sumber Media", ["Sumber", "Jumlah"],
                [list(pair) for pair in per_source.most_common(10)])

    for year in years:
        for name in CATEGORIES:
            selected = [r for r in rows
                        if r["published"].startswith(str(year)) and r["category"] == name]
            data_sheet(wb, f"{name} {year}", selected)

    Path(config.OUTPUT_PATH).parent.mkdir(parents=True, exist_ok=True)
    wb.save(config.OUTPUT_PATH)
    print(f"Selesai: {config.OUTPUT_PATH} ({len(rows)} berita unik)")
