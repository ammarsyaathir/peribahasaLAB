# PeribahasaLab

**Live:** https://peribahasalab.com

Aplikasi web interaktif untuk mempelajari peribahasa Melayu. Projek kumpulan ITT588 Front End Technology (UiTM).

- **Backend (MVC):** Django 5.2 + Django REST Framework
- **Frontend:** HTML, CSS tersuai (responsif, mod gelap) dan JavaScript (ES modules, fetch/AJAX) tanpa framework
- **Rasa aplikasi:** PWA (boleh dipasang, ada manifest dan service worker), bottom navigation pada telefon
- **Pangkalan data:** PostgreSQL (Docker) atau SQLite (pembangunan tempatan)
- **Deploy:** Docker Compose (web + db + nginx) pada Linux/Ubuntu Server
- **SDG:** SDG 4 (Pendidikan Berkualiti, sasaran 4.7) dan SDG 11 (sasaran 11.4, warisan budaya)

## Ciri utama

| Ciri | Penerangan |
|---|---|
| Jelajah | Carian langsung, tapis ikut tema, jenis dan tahap; kad boleh diterbalikkan untuk lihat maksud |
| Ikut situasi | Taip situasi (contoh: "kawan malas study") dan sistem cadangkan peribahasa beserta sebab |
| Latihan | 4 mod: Kad ulang kaji (Leitner), Padankan (seret atau ketik), Lengkapkan, Dalam ayat |
| Kemajuan | Streak harian, ketepatan, kotak Leitner, peribahasa dikuasai |
| Simpanan | Penanda buku peribahasa kegemaran |
| Cadang | Pengguna cadangkan peribahasa; admin lulus atau tolak |
| Sebutan | Web Speech API (ms-MY / id-ID) |
| Offline | Aset statik di-cache; halaman offline khas |

## Pantas: jalankan secara tempatan (tanpa Docker)

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_peribahasa  # 111 peribahasa + 10 tema
python manage.py createsuperuser  # untuk /admin/
python manage.py runserver
```

Buka http://127.0.0.1:8000. Tanpa pembolehubah `POSTGRES_DB`, SQLite digunakan (`db.sqlite3`).
Mod pembangunan: tetapkan `DJANGO_DEBUG=True`.

## Deploy dengan Docker

```bash
cp .env.example .env
nano .env       # tukar SECRET_KEY, kata laluan DB, kata laluan admin, ALLOWED_HOSTS, CSRF_TRUSTED_ORIGINS
docker compose up -d --build
docker compose logs -f web
```

Aplikasi tersedia di `http://IP_PELAYAN/` (port `HTTP_PORT`, lalai 80). Pada permulaan pertama,
`docker/entrypoint.sh` akan: menunggu PostgreSQL, menjalankan `migrate`, memuatkan data awal
(`seed_peribahasa --if-empty`) dan mencipta akaun admin daripada `.env`.

Arahan berguna:

```bash
docker compose ps
docker compose exec web python manage.py createsuperuser
docker compose exec web python manage.py test
docker compose exec db pg_dump -U peribahasa peribahasalab > sandaran.sql
docker compose down            # henti (data kekal dalam volume pgdata)
docker compose down -v         # henti DAN padam data
```

### Deploy pada Ubuntu Server

```bash
# 1. Pasang Docker (Ubuntu 22.04/24.04)
curl -fsSL https://get.docker.com | sudo sh
sudo usermod -aG docker $USER && newgrp docker

# 2. Dapatkan kod
git clone URL_REPO_GITHUB peribahasalab && cd peribahasalab

# 3. Konfigurasi dan jalankan (lihat bahagian di atas)
cp .env.example .env && nano .env
docker compose up -d --build

# 4. Buka port 80 jika firewall aktif
sudo ufw allow 80/tcp
```

### Pilihan hosting percuma

| Pilihan | Catatan |
|---|---|
| Ubuntu dalam WSL2 atau VirtualBox pada laptop | Percuma sepenuhnya, sesuai untuk demo dan rakaman video |
| Oracle Cloud Always Free | VM Ubuntu percuma; kadangkala "Out of capacity"; pilih imej yang serasi ARM jika menggunakan Ampere. Buka port 80 dalam Security List dan `ufw`/iptables |
| Pelayan UiTM atau pensyarah | Tanya jika ada VM Ubuntu untuk kursus |
| Hostinger | Pelan Web/Cloud kongsi **tidak** menyokong Python/Django. Hanya VPS (berbayar) yang boleh menjalankan Docker |

## Rujukan API

Asas: `/api/`. Pengesahan sesi (kuki) + CSRF untuk POST. Respons JSON.

| Kaedah | Laluan | Fungsi |
|---|---|---|
| GET | `/api/` | Indeks API |
| GET | `/api/peribahasa/?q=&theme=&type=&difficulty=&bookmarked=&page=` | Senarai (berhalaman, 12 sehalaman) |
| GET | `/api/peribahasa/<id>/` | Butiran |
| GET | `/api/daily/` | Peribahasa hari ini |
| GET | `/api/themes/` | Senarai tema |
| GET | `/api/situasi/?q=` | Cadangan ikut situasi |
| GET | `/api/practice/<padan\|lengkap\|ayat>/?n=` | Jana soalan latihan |
| POST | `/api/practice/answer/` | Hantar jawapan (log masuk: kemas kini kemajuan) |
| GET | `/api/flashcards/` | Barisan kad ulang kaji |
| POST | `/api/flashcards/review/` | Rekod hasil kad (tahu/lupa) |
| GET | `/api/bookmarks/` | Senarai simpanan |
| POST | `/api/bookmarks/toggle/` | Simpan atau buang |
| GET | `/api/progress/` | Ringkasan kemajuan |
| GET, POST | `/api/suggestions/` | Cadangan pengguna |

Contoh:

```bash
curl "http://localhost/api/situasi/?q=kawan%20malas%20study"
```

## Reka bentuk pangkalan data (ERD)

```
User 1---* Progress *---1 Peribahasa *---* Theme
User 1---* Bookmark *---1 Peribahasa
User 1---* StudyDay
User 1---* Suggestion
```

- **Peribahasa**: text (unik), type (perumpamaan, pepatah, bidalan, simpulan), meaning, literal, example, keywords, difficulty 1-3, emoji, image_url, is_published
- **Progress**: box 1-5, correct_count, wrong_count, last_reviewed, next_due (unik per pengguna dan peribahasa)
- **Leitner**: selang kotak 1:0, 2:1, 3:3, 4:7, 5:14 hari; "dikuasai" = kotak 4 ke atas

## Struktur projek

```
config/            tetapan, urls, wsgi
lab/
  models.py        model data
  services.py      logik: carian situasi, Leitner, penjana latihan
  api_views.py     endpoint REST
  views.py         halaman (template Django)
  templates/lab/   HTML
  static/lab/      css, js (ES modules), ikon
  data/            peribahasa.json, themes.json
  management/commands/seed_peribahasa.py
  tests.py         24 ujian
docker/entrypoint.sh
nginx/default.conf
Dockerfile, docker-compose.yml, .env.example
```

## Pengujian

```bash
python manage.py check
python manage.py test      # 24 ujian: data, servis, API, halaman, PWA, daftar/log keluar
```

Ujian hujung-ke-hujung dengan Playwright (telefon 390x844 dan desktop 1280x860) telah dijalankan
pada halaman utama, jelajah, situasi, keempat-empat mod latihan, simpanan, kemajuan, cadang dan tentang,
tanpa ralat konsol atau limpahan mendatar.

## Pemetaan bab buku teks (Web Technology: Theory and Practice)

| Bab | Digunakan dalam projek |
|---|---|
| 4 HTTP dan kuki | Sesi, CSRF, kod status API |
| 5 Web 2.0 | AJAX, kandungan sumbangan pengguna (cadangan) |
| 6 Information Retrieval | Carian situasi (stemming, pemberat kata kunci) |
| 7 MVC | Model, View, Template dalam Django |
| 8 Client-side | JavaScript, DOM, fetch, CSS responsif |
| 9-10 Server-side dan Django | Django, REST Framework |
| 11 Pangkalan data | PostgreSQL / SQLite, ORM |

## Nota kandungan

Klasifikasi jenis dan maksud peribahasa dalam `lab/data/peribahasa.json` hendaklah disemak
berdasarkan Kamus Dewan atau PRPM (prpm.dbp.gov.my) sebelum penyerahan akhir. Admin boleh
menyunting melalui `/admin/` atau mengimport JSON/CSV baharu dengan `seed_peribahasa --file`.

## Had yang diketahui

- Stack Docker penuh (web + db + nginx) disahkan sintaks dengan `docker compose config`, dan urutan permulaan
  (migrate, seed, gunicorn, fail statik) diuji dengan SQLite tanpa Docker. Build imej dan PostgreSQL sebenar
  perlu dijalankan pada mesin yang ada Docker daemon.
- Sebutan bergantung pada suara bahasa Melayu yang dipasang pada peranti.
- Carian situasi berasaskan kata kunci, bukan model bahasa; kata kunci boleh ditambah melalui admin.

## Audio sebutan Bahasa Melayu sebenar

Aplikasi memainkan fail `lab/static/lab/audio/<slug>.mp3` dahulu, dan hanya jika fail tiada ia guna suara peranti.
Jana semua audio sekali sahaja (perlu internet):

```bash
pip install edge-tts
python scripts/generate_audio.py        # suara Yasmin; --voice ms-MY-OsmanNeural untuk suara lelaki
git add lab/static/lab/audio && git commit -m "Audio sebutan" && git push
docker compose up -d --build            # di pelayan
```
