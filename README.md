# Bank Sampah Sejahtera – Aplikasi TUI

Proyek UAS Pemrograman Berorientasi Objek. Aplikasi TUI (Text-based User Interface) berbasis Python, SQLite, dan Rich untuk mengelola bank sampah.

Proyek ini adalah pengembangan dari proyek UTS kelompok: [bank-sampah-exception](https://github.com/Ramadeva1101/bank-sampah-exception). Aturan bisnis perhitungan sampah diambil dari proyek tersebut, sedangkan struktur kode dibangun ulang dengan pemisahan layer dan database.

## Anggota Kelompok

| No | Nama | NIM | Tanggung jawab |
|---|---|---|---|
| 1 | Rama | 2501010025 | Fondasi (database, exception, repository dan menu abstrak), fitur Transaksi |
| 2 | Ken | 2501010034 | Fitur Jenis Sampah, data contoh (seed) |
| 3 | Gaga | 2501010013 | Fitur Nasabah, fitur Laporan |

## Deskripsi Aplikasi dan Studi Kasus

_(diisi Rama)_

## Proses Bisnis

_(diisi Rama)_

## Rancangan: Daftar Class dan Hubungan Antar-Class

_(diisi Gaga: class diagram dan tanggung jawab tiap class)_

## Struktur Basis Data

_(diisi Ken: tabel, kolom, relasi, constraint)_

## Fitur dan Tangkapan Layar

_(diisi masing-masing anggota untuk fiturnya)_

## Pembagian Tugas

_(diisi Rama)_

## Instalasi dan Cara Menjalankan

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # macOS / Linux
pip install -r requirements.txt
python -m banksampah
```

Menjalankan uji:

```bash
python -m unittest -v
```

Database tersimpan di `data/banksampah.db` dan dibuat otomatis saat aplikasi pertama kali dijalankan. Untuk mengulang dari database kosong, tutup aplikasi lalu hapus file tersebut.
