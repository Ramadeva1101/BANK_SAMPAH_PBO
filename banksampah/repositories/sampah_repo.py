"""Repository jenis sampah: semua query tabel jenis_sampah."""

from banksampah.exceptions import DataMasihDipakaiError, DataTidakDitemukanError
from banksampah.models.sampah import buat_sampah
from banksampah.repositories.base import CrudRepository

# Kolom database yang menyimpan atribut khusus tiap kategori.
KOLOM_KHUSUS = {
    "organik": "basah",
    "plastik": "berat_bonus",
    "logam": "jenis_logam",
}


class SampahRepository(CrudRepository):
    def tambah(self, sampah):
        basah, berat_bonus, jenis_logam = self.__kolom_khusus(sampah)
        cur = self._jalankan(
            "INSERT INTO jenis_sampah (nama, kategori, harga_per_kg, basah, berat_bonus, jenis_logam)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            (sampah.nama, sampah.kategori, sampah.harga_per_kg, basah, berat_bonus, jenis_logam),
        )
        return cur.lastrowid

    def cari(self, id_sampah):
        baris = self._jalankan(
            "SELECT id, nama, kategori, harga_per_kg, basah, berat_bonus, jenis_logam"
            " FROM jenis_sampah WHERE id = ?", (id_sampah,)
        ).fetchone()
        if baris is None:
            raise DataTidakDitemukanError("Jenis sampah", id_sampah)
        return self._ke_objek(baris)

    def cari_nama(self, nama):
        """Mencari berdasarkan nama tanpa membedakan huruf besar/kecil. None jika tidak ada."""
        baris = self._jalankan(
            "SELECT id, nama, kategori, harga_per_kg, basah, berat_bonus, jenis_logam"
            " FROM jenis_sampah WHERE lower(nama) = lower(?)", (nama,)
        ).fetchone()
        return None if baris is None else self._ke_objek(baris)

    def semua(self):
        hasil = self._jalankan(
            "SELECT id, nama, kategori, harga_per_kg, basah, berat_bonus, jenis_logam"
            " FROM jenis_sampah ORDER BY id"
        ).fetchall()
        return [self._ke_objek(baris) for baris in hasil]

    def ubah(self, sampah):
        """Kategori tidak ikut diubah karena menentukan class objeknya."""
        basah, berat_bonus, jenis_logam = self.__kolom_khusus(sampah)
        cur = self._jalankan(
            "UPDATE jenis_sampah SET nama = ?, harga_per_kg = ?, basah = ?, berat_bonus = ?,"
            " jenis_logam = ? WHERE id = ?",
            (sampah.nama, sampah.harga_per_kg, basah, berat_bonus, jenis_logam, sampah.id),
        )
        if cur.rowcount == 0:
            raise DataTidakDitemukanError("Jenis sampah", sampah.id)

    def hapus(self, id_sampah):
        self.cari(id_sampah)  # raise DataTidakDitemukanError jika tidak ada
        if self._dipakai_transaksi(id_sampah):
            raise DataMasihDipakaiError("Jenis sampah", id_sampah)
        self._jalankan("DELETE FROM jenis_sampah WHERE id = ?", (id_sampah,))

    def _dipakai_transaksi(self, id_sampah):
        baris = self._jalankan(
            "SELECT 1 FROM transaksi WHERE sampah_id = ? LIMIT 1", (id_sampah,)
        ).fetchone()
        return baris is not None

    def _ke_objek(self, baris):
        kategori = baris["kategori"]
        nilai = baris[KOLOM_KHUSUS[kategori]]
        if kategori == "organik":
            nilai = bool(nilai)  # SQLite menyimpan boolean sebagai 0/1
        return buat_sampah(kategori, baris["nama"], baris["harga_per_kg"], nilai, baris["id"])

    @staticmethod
    def __kolom_khusus(sampah):
        """Mengembalikan (basah, berat_bonus, jenis_logam); kolom yang tidak dipakai berisi None."""
        kolom = {"basah": None, "berat_bonus": None, "jenis_logam": None}
        nilai = sampah.atribut_khusus
        if sampah.kategori == "organik":
            nilai = int(nilai)
        kolom[KOLOM_KHUSUS[sampah.kategori]] = nilai
        return kolom["basah"], kolom["berat_bonus"], kolom["jenis_logam"]
