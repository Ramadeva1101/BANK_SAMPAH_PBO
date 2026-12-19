"""Koneksi dan skema database SQLite.

Hanya file ini yang boleh memanggil sqlite3.connect. Koneksi dibuat sekali
di __main__.py, lalu diberikan ke semua repository dan service.
"""

import sqlite3
from pathlib import Path

from banksampah.exceptions import PenyimpananError

# Lokasi database dihitung dari lokasi file ini, bukan dari folder tempat
# program dijalankan. Hasilnya selalu <root proyek>/data/banksampah.db.
DB_PATH = Path(__file__).resolve().parent.parent / "data" / "banksampah.db"

# Catatan CHECK: di SQLite, CHECK yang bernilai NULL dianggap lolos.
# Karena itu kolom nullable yang wajib terisi diperiksa dengan IS NOT NULL.
SKEMA = """
CREATE TABLE IF NOT EXISTS jenis_sampah (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    nama         TEXT    NOT NULL UNIQUE CHECK (length(trim(nama)) > 0),
    kategori     TEXT    NOT NULL CHECK (kategori IN ('organik', 'plastik', 'logam')),
    harga_per_kg INTEGER NOT NULL CHECK (harga_per_kg > 0),
    basah        INTEGER,
    berat_bonus  REAL,
    jenis_logam  TEXT,
    CHECK (
        (kategori = 'organik'
            AND basah IS NOT NULL AND basah IN (0, 1)
            AND berat_bonus IS NULL AND jenis_logam IS NULL)
     OR (kategori = 'plastik'
            AND basah IS NULL
            AND berat_bonus IS NOT NULL AND berat_bonus > 0
            AND jenis_logam IS NULL)
     OR (kategori = 'logam'
            AND basah IS NULL AND berat_bonus IS NULL
            AND jenis_logam IS NOT NULL AND length(trim(jenis_logam)) > 0)
    )
);

CREATE TABLE IF NOT EXISTS nasabah (
    id    INTEGER PRIMARY KEY AUTOINCREMENT,
    nama  TEXT    NOT NULL CHECK (length(trim(nama)) > 0),
    no_hp TEXT    NOT NULL UNIQUE CHECK (length(no_hp) BETWEEN 10 AND 13),
    saldo INTEGER NOT NULL DEFAULT 0 CHECK (saldo >= 0)
);

CREATE TABLE IF NOT EXISTS transaksi (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    nasabah_id      INTEGER NOT NULL REFERENCES nasabah(id) ON DELETE RESTRICT,
    sampah_id       INTEGER REFERENCES jenis_sampah(id) ON DELETE RESTRICT,
    jenis           TEXT    NOT NULL CHECK (jenis IN ('setor', 'tarik')),
    berat           REAL,
    jumlah          INTEGER NOT NULL CHECK (jumlah > 0),
    tanggal         TEXT    NOT NULL,
    catatan         TEXT    CHECK (catatan IS NULL OR length(catatan) <= 200),
    status          TEXT    NOT NULL DEFAULT 'aktif' CHECK (status IN ('aktif', 'batal')),
    dibatalkan_pada TEXT,
    CHECK (
        (jenis = 'setor' AND sampah_id IS NOT NULL AND berat IS NOT NULL AND berat > 0)
     OR (jenis = 'tarik' AND sampah_id IS NULL AND berat IS NULL)
    ),
    CHECK (
        (status = 'aktif' AND dibatalkan_pada IS NULL)
     OR (status = 'batal' AND dibatalkan_pada IS NOT NULL)
    )
);
"""


def buka_koneksi(path=DB_PATH):
    """Membuka koneksi SQLite dengan foreign key aktif.

    path dapat diisi ":memory:" untuk pengujian (database di RAM).
    """
    if str(path) != ":memory:":
        Path(path).parent.mkdir(parents=True, exist_ok=True)
    try:
        conn = sqlite3.connect(path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
    except sqlite3.Error as e:
        raise PenyimpananError(f"Gagal membuka database: {e}") from e
    return conn


def siapkan_skema(conn):
    """Membuat tabel jika belum ada. Aman dipanggil setiap program dimulai."""
    try:
        conn.executescript(SKEMA)
    except sqlite3.Error as e:
        raise PenyimpananError(f"Gagal menyiapkan skema database: {e}") from e
