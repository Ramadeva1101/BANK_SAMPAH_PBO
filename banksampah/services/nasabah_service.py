"""Service nasabah: aturan bisnis dan transaksi database."""

from banksampah.exceptions import DataTidakValidError, NasabahSudahTerdaftarError
from banksampah.models.nasabah import Nasabah


class NasabahService:
    def __init__(self, conn, repo):
        self._conn = conn
        self._repo = repo

    def daftar(self):
        return self._repo.semua()

    def cari(self, id_nasabah):
        return self._repo.cari(id_nasabah)

    def cari_nama(self, kata_kunci):
        kata_kunci = kata_kunci.strip()
        if not kata_kunci:
            raise DataTidakValidError("Kata kunci pencarian tidak boleh kosong")
        return self._repo.cari_nama(kata_kunci)

    def tambah(self, nama, no_hp):
        nasabah = Nasabah(nama, no_hp)  # setter memvalidasi nama dan no HP
        self.__pastikan_hp_unik(nasabah.no_hp)
        with self._conn:
            id_baru = self._repo.tambah(nasabah)
        return self._repo.cari(id_baru)

    def ubah(self, id_nasabah, nama, no_hp):
        lama = self._repo.cari(id_nasabah)
        baru = Nasabah(nama, no_hp, lama.saldo, id_nasabah)
        self.__pastikan_hp_unik(baru.no_hp, kecuali_id=id_nasabah)
        with self._conn:
            self._repo.ubah(baru)
        return baru

    def hapus(self, id_nasabah):
        with self._conn:
            self._repo.hapus(id_nasabah)

    def __pastikan_hp_unik(self, no_hp, kecuali_id=None):
        ada = self._repo.cari_no_hp(no_hp)
        if ada is not None and ada.id != kecuali_id:
            raise NasabahSudahTerdaftarError(no_hp)
