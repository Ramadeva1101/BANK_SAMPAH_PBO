"""Menu utama aplikasi."""

from banksampah.ui.menu_base import Menu
from banksampah.ui.tampilan import pesan_info


class MenuUtama(Menu):
    """Menu paling atas. Pilihan 0 berarti keluar dari aplikasi."""

    label_nol = "Keluar"  # override atribut class dari Menu

    DAFTAR = [
        ("1", "Jenis Sampah"),
        ("2", "Nasabah"),
        ("3", "Transaksi"),
        ("4", "Laporan"),
    ]

    def __init__(self, submenu):
        """submenu: dict kode -> objek Menu, misalnya {"1": SampahMenu(...)}."""
        super().__init__("Bank Sampah Sejahtera")
        self.__submenu = submenu

    def opsi(self):
        return MenuUtama.DAFTAR

    def proses(self, pilihan):
        menu = self.__submenu.get(pilihan)
        if menu is None:
            pesan_info("Menu ini belum tersedia.")
            return
        menu.jalankan()  # polymorphism: jalankan() milik submenu apa pun
