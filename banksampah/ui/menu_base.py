"""Class abstrak Menu: pola menu berulang yang dipakai semua menu."""

from abc import ABC, abstractmethod

from rich.panel import Panel
from rich.prompt import Prompt

from banksampah.exceptions import BankSampahError
from banksampah.ui.tampilan import console, pesan_error


class Menu(ABC):
    """Menu dengan perulangan: tampil -> pilih -> proses, sampai memilih 0.

    Subclass wajib mengisi opsi() dan proses(pilihan).
    Pilihan 0 selalu ada dan hanya menghentikan perulangan menu ini,
    sehingga submenu kembali ke menu pemanggilnya.
    """

    label_nol = "Kembali"

    def __init__(self, judul):
        self._judul = judul

    @property
    def judul(self):
        return self._judul

    @abstractmethod
    def opsi(self):
        """Mengembalikan list (kode, teks), tanpa opsi 0. Contoh: [("1", "Tambah")]."""

    @abstractmethod
    def proses(self, pilihan):
        """Menjalankan aksi untuk kode pilihan dari opsi()."""

    def _tampilkan(self):
        baris = [f"[bold]{kode}[/] {teks}" for kode, teks in self.opsi()]
        baris.append(f"[bold]0[/] {self.label_nol}")
        console.print(Panel("\n".join(baris), title=self.judul, border_style="cyan"))

    def jalankan(self):
        while True:
            self._tampilkan()
            kode_sah = [kode for kode, _ in self.opsi()] + ["0"]
            pilihan = Prompt.ask("Pilih menu", choices=kode_sah, show_choices=False)
            if pilihan == "0":
                break
            try:
                self.proses(pilihan)
            except BankSampahError as e:
                # Semua custom exception ditangkap di sini, lalu menu berulang lagi.
                pesan_error(e)
