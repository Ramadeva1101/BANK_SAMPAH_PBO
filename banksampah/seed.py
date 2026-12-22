"""Mengisi data contoh untuk demo: python -m banksampah.seed

Aturan:
- Tidak dipanggil otomatis oleh aplikasi.
- Semua data dimasukkan lewat service, jadi validasi aturan bisnis ikut berjalan.
- Jika database sudah berisi data, seed dilewati agar tidak ada data ganda.
- Seed tidak membungkus service dengan `with conn:`; setiap service mengatur transaksinya sendiri.
"""

from banksampah.database import buka_koneksi, siapkan_skema
from banksampah.exceptions import BankSampahError
from banksampah.repositories.nasabah_repo import NasabahRepository
from banksampah.repositories.sampah_repo import SampahRepository
from banksampah.repositories.transaksi_repo import TransaksiRepository
from banksampah.services.nasabah_service import NasabahService
from banksampah.services.sampah_service import SampahService
from banksampah.services.transaksi_service import TransaksiService
from banksampah.ui.tampilan import console, pesan_error, pesan_info, pesan_sukses

JENIS_SAMPAH = [
    ("organik", "Sayur Basah", 1000, True),
    ("organik", "Daun Kering", 800, False),
    ("plastik", "Botol Plastik", 3000, 5),
    ("plastik", "Gelas Plastik", 2500, 3),
    ("logam", "Kaleng Aluminium", 8000, "Aluminium"),
    ("logam", "Besi Bekas", 4000, "Besi"),
]

NASABAH = [
    ("Budi Santoso", "081234567890"),
    ("Sari Dewi", "085711112222"),
    ("Andi Pratama", "087755554444"),
]

# (indeks nasabah, nama sampah, berat)
SETORAN = [
    (0, "Botol Plastik", 5),
    (0, "Kaleng Aluminium", 1.5),
    (1, "Sayur Basah", 3),
    (1, "Gelas Plastik", 4),
    (2, "Besi Bekas", 2.5),
]

# (indeks nasabah, jumlah, catatan)
PENARIKAN = [
    (0, 10000, "Bayar SPP"),
]


def jalankan_seed(conn):
    """Mengisi data contoh. Mengembalikan False jika database sudah berisi data."""
    sampah_repo = SampahRepository(conn)
    nasabah_repo = NasabahRepository(conn)
    if sampah_repo.semua() or nasabah_repo.semua():
        return False

    sampah_service = SampahService(conn, sampah_repo)
    nasabah_service = NasabahService(conn, nasabah_repo)
    transaksi_service = TransaksiService(conn, TransaksiRepository(conn), nasabah_repo, sampah_repo)

    sampah = {}
    for kategori, nama, harga, atribut in JENIS_SAMPAH:
        sampah[nama] = sampah_service.tambah(kategori, nama, harga, atribut)

    nasabah = [nasabah_service.tambah(nama, no_hp) for nama, no_hp in NASABAH]

    for i, nama_sampah, berat in SETORAN:
        transaksi_service.setor(nasabah[i].id, sampah[nama_sampah].id, berat)

    for i, jumlah, catatan in PENARIKAN:
        transaksi_service.tarik(nasabah[i].id, jumlah, catatan)

    return True


def main():
    conn = buka_koneksi()
    try:
        siapkan_skema(conn)
        if jalankan_seed(conn):
            pesan_sukses(
                f"Data contoh dibuat: {len(JENIS_SAMPAH)} jenis sampah, {len(NASABAH)} nasabah, "
                f"{len(SETORAN)} setoran, {len(PENARIKAN)} penarikan."
            )
        else:
            pesan_info("Database sudah berisi data, seed dilewati.")
    except BankSampahError as e:
        pesan_error(f"Seed gagal: {e}. Hapus data/banksampah.db lalu jalankan seed lagi.")
    finally:
        conn.close()
        console.print("Jalankan aplikasi: python -m banksampah")


if __name__ == "__main__":
    main()
