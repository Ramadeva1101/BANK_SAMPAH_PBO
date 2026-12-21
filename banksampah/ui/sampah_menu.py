"""Menu Jenis Sampah: tambah, lihat, ubah, hapus."""

from banksampah.ui.menu_base import Menu
from banksampah.ui.tampilan import (
    buat_tabel, console, konfirmasi, pesan_info, pesan_sukses, rupiah, sel,
    tanya_bulat, tanya_desimal, tanya_pilihan, tanya_teks,
)


class SampahMenu(Menu):
    def __init__(self, service):
        super().__init__("Jenis Sampah")
        self._service = service

    def opsi(self):
        return [
            ("1", "Tambah jenis sampah"),
            ("2", "Lihat daftar jenis sampah"),
            ("3", "Ubah jenis sampah"),
            ("4", "Hapus jenis sampah"),
        ]

    def proses(self, pilihan):
        aksi = {
            "1": self._tambah,
            "2": self._lihat,
            "3": self._ubah,
            "4": self._hapus,
        }
        aksi[pilihan]()

    # ---------- aksi ----------
    def _tambah(self):
        kategori = tanya_pilihan("Kategori", ["organik", "plastik", "logam"])
        nama = tanya_teks("Nama jenis sampah")
        harga = tanya_bulat("Harga per kg (Rp)")
        atribut = self._tanya_atribut(kategori)
        sampah = self._service.tambah(kategori, nama, harga, atribut)
        pesan_sukses(f"{sampah.nama} tersimpan dengan id {sampah.id}")

    def _lihat(self):
        daftar = self._service.daftar()
        if not daftar:
            pesan_info("Belum ada jenis sampah.")
            return
        console.print(self._tabel(daftar))

    def _ubah(self):
        if not self._tampilkan_jika_ada():
            return
        lama = self._service.cari(tanya_bulat("ID jenis sampah yang diubah"))
        pesan_info("Tekan Enter untuk memakai nilai lama. Kategori tidak bisa diubah.")
        nama = tanya_teks("Nama", default=lama.nama)
        harga = tanya_bulat("Harga per kg (Rp)", default=lama.harga_per_kg)
        atribut = self._tanya_atribut(lama.kategori, default=lama.atribut_khusus)
        baru = self._service.ubah(lama.id, nama, harga, atribut)
        pesan_sukses(f"{baru.nama} berhasil diubah")

    def _hapus(self):
        if not self._tampilkan_jika_ada():
            return
        sampah = self._service.cari(tanya_bulat("ID jenis sampah yang dihapus"))
        if not konfirmasi(f"Yakin menghapus {sampah.nama}?"):
            pesan_info("Penghapusan dibatalkan.")
            return
        self._service.hapus(sampah.id)
        pesan_sukses(f"{sampah.nama} dihapus")

    # ---------- bantuan ----------
    def _tampilkan_jika_ada(self):
        daftar = self._service.daftar()
        if not daftar:
            pesan_info("Belum ada jenis sampah.")
            return False
        console.print(self._tabel(daftar))
        return True

    @staticmethod
    def _tanya_atribut(kategori, default=None):
        """Pertanyaan atribut khusus berbeda untuk tiap kategori."""
        if kategori == "organik":
            return konfirmasi("Sampah basah?", default=bool(default))
        if kategori == "plastik":
            return tanya_desimal("Berat minimal untuk bonus 10% (kg)", default=default)
        return tanya_teks("Jenis logam (misal Aluminium)", default=default)

    @staticmethod
    def _tabel(daftar):
        tabel = buat_tabel("Daftar Jenis Sampah", ["ID>", "Nama", "Kategori", "Harga/kg>", "Keterangan"])
        for s in daftar:
            # s.keterangan() memanggil versi milik subclass masing-masing (polymorphism)
            tabel.add_row(str(s.id), sel(s.nama), s.kategori, rupiah(s.harga_per_kg), sel(s.keterangan()))
        return tabel
