# Google News Scraper

```bash
python -m venv .venv
source .venv/Scripts/activate      # Git Bash di Windows
pip install -r requirements.txt

python main.py collect             # daftar berita
python main.py content             # link asli + isi berita
python main.py export              # Excel + grafik
```

Tambahkan `--test` untuk uji 1 bulan, `content --retry` untuk mengulang yang gagal.
Semua tahap bisa dihentikan dan dilanjutkan (progres di `data/`).
Kalau KEYWORDS atau EDITIONS diubah, hapus folder `data/` dulu.
