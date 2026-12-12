# Manual Pengguna PeribahasaLab

Manual ini untuk **pelajar** (Bahagian A) dan **admin** (Bahagian B).
Gantikan `ALAMAT` dengan alamat aplikasi anda, contohnya `http://192.168.1.10`.

---

## Bahagian A: Panduan Pelajar

### A1. Membuka aplikasi
1. Buka pelayar (Chrome, Edge, Safari atau Firefox) pada telefon atau komputer.
2. Taip `ALAMAT` pada bar alamat.
3. Halaman **Utama** dipaparkan. Pada telefon, menu berada di bahagian bawah skrin. Pada komputer, menu berada di atas.

### A2. Daftar akaun
Anda boleh belajar tanpa akaun, tetapi kemajuan, streak dan simpanan hanya disimpan jika anda log masuk.
1. Ketik **Log masuk** (kanan atas), kemudian pilih pautan **daftar**.
2. Isi nama pengguna dan kata laluan (dua kali). Kata laluan mestilah sekurang-kurangnya 8 aksara dan tidak terlalu mudah.
3. Ketik **Daftar**. Anda akan terus log masuk.

### A3. Log masuk dan log keluar
1. Ketik **Log masuk**, isi nama pengguna dan kata laluan, kemudian ketik **Log masuk**.
2. Untuk keluar, ketik **Log keluar** (pada telefon: tab **Saya**, kemudian **Log keluar**).

### A4. Peribahasa hari ini
1. Pada halaman Utama, lihat kad **Peribahasa hari ini**.
2. **Ketik kad** untuk terbalikkan dan lihat maksud, gambaran dan contoh ayat.
3. Butang di bawah kad: 🔊 sebut, ☆ simpan, ↗ buka butiran penuh.

### A5. Jelajah peribahasa
1. Ketik **Jelajah** (menu).
2. Taip kata pada kotak **Cari**. Keputusan dikemas kini serta-merta.
3. Tapis mengikut **tema** (butang bulat di atas), **jenis** (perumpamaan, pepatah, bidalan, simpulan bahasa) atau **tahap** (mudah hingga sukar).
4. Ketik kad untuk melihat maksud. Tatal ke bawah dan ketik **Muat lagi** jika ada.

### A6. Cari ikut situasi
Gunakan apabila anda tahu situasinya tetapi tidak tahu peribahasanya.
1. Ketik **Situasi** (menu).
2. Taip situasi, contohnya: `kawan malas study`. Atau ketik salah satu contoh yang disediakan.
3. Ketik **Cadangkan**.
4. Peribahasa yang sesuai dipaparkan. Baris **Sebab dicadangkan** menunjukkan kata yang dipadankan.
5. Jika tiada keputusan, cuba kata yang lebih ringkas atau kata lain (contoh: "sombong" dan bukan "bongkak").

### A7. Latihan
Ketik **Latihan** (menu), kemudian pilih mod di bahagian atas.

**Mod 1: Kad ulang kaji**
1. Baca maksud pada kad dan cuba ingat peribahasanya.
2. Ketik kad untuk terbalikkan dan semak.
3. Ketik **Tahu ✓** atau **Belum tahu**.
4. Sistem Leitner menjadualkan kad: kad yang betul diulang lebih lewat, kad yang salah diulang lebih awal.

**Mod 2: Padankan**
1. Seret peribahasa kepada maksud yang betul. Pada telefon, anda boleh **ketik** peribahasa, kemudian **ketik** maksudnya.
2. Skor dipaparkan selepas selesai. Ketik **Ulang lagi** untuk set baharu.

**Mod 3: Lengkapkan**
1. Lihat peribahasa yang ada perkataan hilang.
2. Ketik pilihan jawapan yang betul.
3. Hijau bermakna betul, merah bermakna salah. Maksud dipaparkan. Ketik **Seterusnya**.

**Mod 4: Dalam ayat**
1. Baca ayat yang ada ruang kosong.
2. Pilih peribahasa yang paling sesuai.
3. Ketik **Seterusnya**.

> Jika anda belum log masuk, anda boleh berlatih tetapi kemajuan tidak disimpan.

### A8. Simpan peribahasa
1. Ketik ☆ pada mana-mana kad (anda perlu log masuk).
2. Lihat semua simpanan pada halaman **Simpanan** (pada telefon, melalui tab **Saya**).
3. Ketik ☆ sekali lagi untuk membuang.

### A9. Lihat kemajuan
1. Ketik **Kemajuan** (tab **Saya** pada telefon).
2. Anda akan nampak: hari berturut-turut (streak), bilangan dikuasai, telah dipelajari, perlu diulang kaji, dan ketepatan.
3. Ketik **Berlatih sekarang** untuk teruskan.

### A10. Cadangkan peribahasa baharu
1. Ketik **Cadang** (pada telefon, melalui tab **Saya**).
2. Isi peribahasa, maksud dan contoh ayat jika ada.
3. Ketik **Hantar cadangan**. Admin akan menyemak sebelum menerbitkannya.

### A11. Mod gelap dan sebutan
- Ketik ikon bulan separuh di atas untuk menukar mod gelap atau cerah.
- Ketik 🔊 untuk mendengar sebutan. Jika tiada bunyi, pastikan volum dipasang dan peranti ada suara bahasa Melayu atau Indonesia.

### A12. Pasang sebagai aplikasi (PWA)
**Android (Chrome):** menu ⋮, kemudian **Tambah ke skrin utama** (atau **Pasang aplikasi**), kemudian **Pasang**.
**iPhone (Safari):** butang Kongsi, kemudian **Tambah ke Skrin Utama**.
**Komputer (Chrome atau Edge):** ikon pasang di hujung bar alamat, kemudian **Pasang**.
Aplikasi akan dibuka tanpa bar pelayar, seperti aplikasi biasa.

### A13. Menyelesaikan masalah (pelajar)
| Masalah | Penyelesaian |
|---|---|
| Tidak dapat log masuk | Semak huruf besar/kecil kata laluan. Daftar akaun baharu jika perlu |
| Bookmark tidak disimpan | Anda mesti log masuk |
| Halaman tidak dikemas kini | Muat semula keras (Ctrl+Shift+R) atau kosongkan cache |
| Tiada bunyi | Naikkan volum, cuba pelayar lain, pasang suara bahasa Melayu/Indonesia |
| "Tiada sambungan" | Periksa internet. Halaman yang pernah dibuka mungkin tersedia secara terhad |

---

## Bahagian B: Panduan Admin

### B1. Log masuk admin
1. Buka `ALAMAT/admin/`.
2. Masukkan nama pengguna dan kata laluan admin (ditetapkan dalam fail `.env` semasa deploy, atau melalui `createsuperuser`).

### B2. Tambah peribahasa
1. Pilih **Peribahasa**, kemudian **Tambah peribahasa**.
2. Isi: teks, jenis, maksud, gambaran (literal), contoh ayat (mesti mengandungi peribahasa), kata kunci (dipisahkan koma, ini digunakan oleh carian situasi), tahap 1-3, emoji dan tema.
3. Tandakan **Diterbitkan** dan klik **Simpan**.

### B3. Terbit atau nyahterbit ramai sekali
1. Pada senarai Peribahasa, tandakan kotak pilihan.
2. Pilih tindakan **Terbitkan peribahasa terpilih** atau **Nyahterbit peribahasa terpilih** dan klik **Pergi**.

### B4. Semak cadangan pengguna
1. Pilih **Cadangan** (Suggestions).
2. Tandakan cadangan, pilih tindakan **Lulus (cipta draf peribahasa, belum diterbitkan)** dan klik **Pergi**. Draf peribahasa (belum diterbitkan) dicipta.
3. Buka draf, semak maksud dan jenis dengan Kamus Dewan atau PRPM, tambah kata kunci, kemudian tandakan **Diterbitkan**.
4. Cadangan yang tidak sesuai: pilih tindakan **Tolak cadangan terpilih**.

### B5. Import peribahasa secara pukal
Di pelayar (Docker):
```bash
docker compose cp peribahasa_baru.json web:/tmp/peribahasa_baru.json
docker compose exec web python manage.py seed_peribahasa --file /tmp/peribahasa_baru.json
```
Rekod dikemas kini mengikut teks peribahasa (tiada pendua). Format JSON atau CSV disokong.

### B6. Sandaran data
```bash
docker compose exec db pg_dump -U peribahasa peribahasalab > sandaran.sql
```

### B7. Menyelesaikan masalah (admin)
| Masalah | Penyelesaian |
|---|---|
| Ralat 400 (Bad Request) | Tambah IP/domain pada `DJANGO_ALLOWED_HOSTS` dalam `.env`, kemudian `docker compose up -d` |
| Ralat 403 CSRF semasa log masuk | Tambah `http://IP_ANDA` pada `DJANGO_CSRF_TRUSTED_ORIGINS` |
| CSS tidak dimuatkan | `docker compose up -d --build` (jalankan semula collectstatic) |
| Web tidak bermula | `docker compose logs web` dan semak sambungan DB serta kata laluan `.env` |
| Lupa kata laluan admin | `docker compose exec web python manage.py changepassword admin` |
