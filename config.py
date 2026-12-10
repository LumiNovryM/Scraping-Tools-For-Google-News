from datetime import date

# Ganti dengan 5 keyword dari client
KEYWORDS = [
    "keyword satu",
    "keyword dua",
]

START_DATE = date(2022, 1, 1)
END_DATE = date.today()

EDITIONS = [
    {"hl": "id", "gl": "ID", "ceid": "ID:id"},
    # Aktifkan kalau client minta berita berbahasa Inggris juga:
    # {"hl": "en-US", "gl": "US", "ceid": "US:en"},
]

# Media Indonesia yang domainnya tidak berakhiran .id (tambah sesuai hasil)
NATIONAL_DOMAINS = {
    "kompas.com", "detik.com", "tribunnews.com", "tempo.co", "antaranews.com",
    "cnnindonesia.com", "cnbcindonesia.com", "liputan6.com", "kumparan.com",
    "suara.com", "merdeka.com", "okezone.com", "sindonews.com", "jpnn.com",
    "jawapos.com", "mediaindonesia.com", "bisnis.com", "viva.co.id",
    "tirto.id", "beritasatu.com", "idntimes.com", "pikiran-rakyat.com",
    "inews.id", "idxchannel.com", "katadata.co.id", "tvonenews.com",
}

DB_PATH = "data/news.db"
OUTPUT_PATH = "output/hasil_scraping_berita.xlsx"

DELAY_SECONDS = 2.0   # jeda antar request, jangan terlalu kecil
TIMEOUT = 20
