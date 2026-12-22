"""Titik masuk aplikasi: python -m banksampah"""

from banksampah.database import buka_koneksi, siapkan_skema
from banksampah.exceptions import BankSampahError
from banksampah.ui.menu_utama import MenuUtama
from banksampah.ui.tampilan import console, pesan_error


def susun_menu(conn):
    """Membuat semua repository, service, dan menu dengan satu koneksi yang sama.

    Setiap anggota mengisi bagiannya sendiri di bawah judulnya masing-masing.
    Import ditulis di dalam bagian masing-masing agar perubahan tiap anggota
    tidak bertabrakan saat merge.
    """
    submenu = {}

    # --- Menu 1: Jenis Sampah (Ken) ---  
    from banksampah.repositories.sampah_repo import SampahRepository
    from banksampah.services.sampah_service import SampahService
    from banksampah.ui.sampah_menu import SampahMenu

    submenu["1"] = SampahMenu(SampahService(conn, SampahRepository(conn)))

    # --- Menu 2: Nasabah (Gaga) ---
    from banksampah.repositories.nasabah_repo import NasabahRepository
    from banksampah.services.nasabah_service import NasabahService
    from banksampah.ui.nasabah_menu import NasabahMenu

    submenu["2"] = NasabahMenu(NasabahService(conn, NasabahRepository(conn)))

    # --- Menu 3: Transaksi (Rama) ---
    from banksampah.repositories.nasabah_repo import NasabahRepository
    from banksampah.repositories.sampah_repo import SampahRepository
    from banksampah.repositories.transaksi_repo import TransaksiRepository
    from banksampah.services.transaksi_service import TransaksiService
    from banksampah.ui.transaksi_menu import TransaksiMenu

    submenu["3"] = TransaksiMenu(TransaksiService(
        conn, TransaksiRepository(conn), NasabahRepository(conn), SampahRepository(conn)
    ))

    # --- Menu 4: Laporan (Gaga) ---
    from banksampah.repositories.laporan_repo import LaporanRepository
    from banksampah.services.laporan_service import LaporanService
    from banksampah.ui.laporan_menu import LaporanMenu

    submenu["4"] = LaporanMenu(LaporanService(LaporanRepository(conn)))
    
    return MenuUtama(submenu)


def main():
    try:
        conn = buka_koneksi()
        siapkan_skema(conn)
    except BankSampahError as e:
        pesan_error(e)
        return

    try:
        susun_menu(conn).jalankan()
    except (KeyboardInterrupt, EOFError):
        console.print("\nProgram dihentikan.")
    finally:
        conn.close()
        console.print("Sampai jumpa!")


if __name__ == "__main__":
    main()
