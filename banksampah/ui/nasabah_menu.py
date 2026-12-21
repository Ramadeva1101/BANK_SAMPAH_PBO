"""Menu Nasabah: tambah, lihat, cari, ubah, hapus."""

from banksampah.ui.menu_base import Menu
from banksampah.ui.tampilan import (
    buat_tabel, console, konfirmasi, pesan_info, pesan_sukses, rupiah, sel,
    tanya_bulat, tanya_teks,
)


class NasabahMenu(Menu):
    def __init__(self, service):
        super().__init__("Nasabah")
        self._service = service

    def opsi(self):
        return [
            ("1", "Tambah nasabah"),
            ("2", "Lihat daftar nasabah"),
            ("3", "Cari nasabah berdasarkan nama"),
            ("4", "Ubah data nasabah"),
            ("5", "Hapus nasabah"),
        ]

    def proses(self, pilihan):
        aksi = {
            "1": self._tambah,
            "2": self._lihat,
            "3": self._cari,
            "4": self._ubah,
            "5": self._hapus,
        }
        aksi[pilihan]()

    # ---------- aksi ----------
    def _tambah(self):
        nama = tanya_teks("Nama nasabah")
        no_hp = tanya_teks("No HP (08xxxxxxxxxx)")
        nasabah = self._service.tambah(nama, no_hp)
        pesan_sukses(f"{nasabah.nama} terdaftar dengan kode {nasabah.kode}")

    def _lihat(self):
        self._tampilkan_jika_ada()

    def _cari(self):
        hasil = self._service.cari_nama(tanya_teks("Kata kunci nama"))
        if not hasil:
            pesan_info("Tidak ada nasabah yang cocok.")
            return
        console.print(self._tabel(hasil, "Hasil Pencarian"))

    def _ubah(self):
        if not self._tampilkan_jika_ada():
            return
        lama = self._service.cari(tanya_bulat("ID nasabah yang diubah"))
        pesan_info("Tekan Enter untuk memakai nilai lama. Saldo tidak bisa diubah di sini.")
        nama = tanya_teks("Nama", default=lama.nama)
        no_hp = tanya_teks("No HP", default=lama.no_hp)
        baru = self._service.ubah(lama.id, nama, no_hp)
        pesan_sukses(f"Data {baru.kode} berhasil diubah")

    def _hapus(self):
        if not self._tampilkan_jika_ada():
            return
        nasabah = self._service.cari(tanya_bulat("ID nasabah yang dihapus"))
        if not konfirmasi(f"Yakin menghapus {nasabah.nama} ({nasabah.kode})?"):
            pesan_info("Penghapusan dibatalkan.")
            return
        self._service.hapus(nasabah.id)
        pesan_sukses(f"{nasabah.nama} dihapus")

    # ---------- bantuan ----------
    def _tampilkan_jika_ada(self):
        daftar = self._service.daftar()
        if not daftar:
            pesan_info("Belum ada nasabah.")
            return False
        console.print(self._tabel(daftar, "Daftar Nasabah"))
        return True

    @staticmethod
    def _tabel(daftar, judul):
        tabel = buat_tabel(judul, ["ID>", "Kode", "Nama", "No HP", "Saldo>"])
        for n in daftar:
            tabel.add_row(str(n.id), n.kode, sel(n.nama), n.no_hp, rupiah(n.saldo))
        return tabel
