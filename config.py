from datetime import date

KEYWORDS = [
    "Autoimmune disease",
    "autoimun",
    "autoantibodi",
    "Hidden Disabilities Sunflower",
    "systemic lupus erythematosus",
]

START_DATE = date(2022, 1, 1)
END_DATE = date.today()

EDITIONS = [
    {"hl": "id", "gl": "ID", "ceid": "ID:id"},
    {"hl": "en-US", "gl": "US", "ceid": "US:en"},
]

NATIONAL_DOMAINS = {
    "kompas.com", "detik.com", "tribunnews.com", "tempo.co", "antaranews.com",
    "cnnindonesia.com", "cnbcindonesia.com", "liputan6.com", "kumparan.com",
    "suara.com", "merdeka.com", "okezone.com", "sindonews.com", "jpnn.com",
    "jawapos.com", "mediaindonesia.com", "bisnis.com", "viva.co.id",
    "tirto.id", "beritasatu.com", "idntimes.com", "pikiran-rakyat.com",
    "alodokter.com", "halodoc.com", "klikdokter.com", "hellosehat.com",
    "kompasiana.com", "bloombergtechnoz.com",
    "inews.id", "idxchannel.com", "katadata.co.id", "tvonenews.com",
}

DB_PATH = "data/news.db"
OUTPUT_PATH = "output/hasil_scraping_berita.xlsx"

DELAY_SECONDS = 2.0 
TIMEOUT = 20
