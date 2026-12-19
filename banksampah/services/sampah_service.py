"""Service jenis sampah: aturan bisnis dan transaksi database."""

from banksampah.exceptions import SampahSudahTerdaftarError
from banksampah.models.sampah import buat_sampah


class SampahService:
    def __init__(self, conn, repo):
        self._conn = conn
        self._repo = repo

    def daftar(self):
        return self._repo.semua()

    def cari(self, id_sampah):
        return self._repo.cari(id_sampah)

    def tambah(self, kategori, nama, harga_per_kg, atribut_khusus):
        # Objek dibuat dulu: setter model langsung memvalidasi input.
        sampah = buat_sampah(kategori, nama, harga_per_kg, atribut_khusus)
        self.__pastikan_nama_unik(sampah.nama)
        with self._conn:
            id_baru = self._repo.tambah(sampah)
        return self._repo.cari(id_baru)

    def ubah(self, id_sampah, nama, harga_per_kg, atribut_khusus):
        lama = self._repo.cari(id_sampah)
        baru = buat_sampah(lama.kategori, nama, harga_per_kg, atribut_khusus, id_sampah)
        self.__pastikan_nama_unik(baru.nama, kecuali_id=id_sampah)
        with self._conn:
            self._repo.ubah(baru)
        return baru

    def hapus(self, id_sampah):
        with self._conn:
            self._repo.hapus(id_sampah)

    def __pastikan_nama_unik(self, nama, kecuali_id=None):
        ada = self._repo.cari_nama(nama)
        if ada is not None and ada.id != kecuali_id:
            raise SampahSudahTerdaftarError(nama)
