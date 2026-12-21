"""Model jenis sampah.

Sampah adalah class abstrak. Setiap jenis sampah menghitung nilainya
dengan aturan sendiri (method overriding):
- Organik: harga x berat; jika basah hanya dihargai 80%.
- Plastik: harga x berat; jika berat >= berat_bonus mendapat 110%.
- Logam:   harga x berat (harga normal).
"""

import math
from abc import ABC, abstractmethod

from banksampah.exceptions import DataTidakValidError


class Sampah(ABC):
    def __init__(self, nama, harga_per_kg, id_sampah=None):
        self._id = id_sampah
        self.nama = nama                  # lewat setter, langsung divalidasi
        self.harga_per_kg = harga_per_kg  # lewat setter, langsung divalidasi

    # ---------- encapsulation ----------
    @property
    def id(self):
        return self._id

    @property
    def nama(self):
        return self._nama

    @nama.setter
    def nama(self, nilai):
        if not isinstance(nilai, str) or not nilai.strip():
            raise DataTidakValidError("Nama jenis sampah tidak boleh kosong")
        self._nama = nilai.strip()

    @property
    def harga_per_kg(self):
        return self.__harga_per_kg

    @harga_per_kg.setter
    def harga_per_kg(self, nilai):
        # bool adalah turunan int di Python, jadi True/False ditolak secara khusus
        if isinstance(nilai, bool) or not isinstance(nilai, int) or nilai <= 0:
            raise DataTidakValidError(
                f"Harga per kg harus bilangan bulat lebih dari 0, diterima: {nilai}"
            )
        self.__harga_per_kg = nilai

    # ---------- abstraksi: wajib diisi subclass ----------
    @property
    @abstractmethod
    def kategori(self):
        """'organik', 'plastik', atau 'logam'."""

    @property
    @abstractmethod
    def atribut_khusus(self):
        """Nilai atribut khas subclass: basah, berat_bonus, atau jenis_logam."""

    @abstractmethod
    def keterangan(self):
        """Teks singkat aturan harga untuk ditampilkan di tabel."""

    @abstractmethod
    def hitung_nilai(self, berat):
        """Mengembalikan nilai setoran dalam rupiah (int)."""

    # ---------- bantuan untuk subclass ----------
    def _nilai_dasar(self, berat):
        Sampah._cek_berat(berat)
        return berat * self.harga_per_kg

    @staticmethod
    def _cek_berat(berat):
        if (isinstance(berat, bool) or not isinstance(berat, (int, float))
                or not math.isfinite(berat) or berat <= 0):
            raise DataTidakValidError(f"Berat harus lebih dari 0 kg, diterima: {berat}")

    @staticmethod
    def _bulatkan(nilai):
        """Pembulatan rupiah setengah ke atas. round() Python membulatkan 2.5 menjadi 2."""
        return math.floor(nilai + 0.5)

    def __str__(self):
        return f"{self.nama} ({self.kategori}) Rp{self.harga_per_kg}/kg"


class SampahOrganik(Sampah):
    def __init__(self, nama, harga_per_kg, basah, id_sampah=None):
        super().__init__(nama, harga_per_kg, id_sampah)
        self.basah = basah

    @property
    def basah(self):
        return self.__basah

    @basah.setter
    def basah(self, nilai):
        if not isinstance(nilai, bool):
            raise DataTidakValidError("Status basah harus True atau False")
        self.__basah = nilai

    @property
    def kategori(self):
        return "organik"

    @property
    def atribut_khusus(self):
        return self.basah

    def keterangan(self):
        return "Basah, dihargai 80%" if self.basah else "Kering, harga penuh"

    def hitung_nilai(self, berat):
        nilai = self._nilai_dasar(berat)
        if self.basah:
            nilai = nilai * 80 / 100
        return Sampah._bulatkan(nilai)


class SampahPlastik(Sampah):
    def __init__(self, nama, harga_per_kg, berat_bonus, id_sampah=None):
        super().__init__(nama, harga_per_kg, id_sampah)
        self.berat_bonus = berat_bonus

    @property
    def berat_bonus(self):
        return self.__berat_bonus

    @berat_bonus.setter
    def berat_bonus(self, nilai):
        if (isinstance(nilai, bool) or not isinstance(nilai, (int, float))
                or not math.isfinite(nilai) or nilai <= 0):
            raise DataTidakValidError(f"Berat bonus harus lebih dari 0 kg, diterima: {nilai}")
        self.__berat_bonus = float(nilai)

    @property
    def kategori(self):
        return "plastik"

    @property
    def atribut_khusus(self):
        return self.berat_bonus

    def keterangan(self):
        return f"Bonus 10% jika >= {self.berat_bonus:g} kg"

    def hitung_nilai(self, berat):
        nilai = self._nilai_dasar(berat)
        if berat >= self.berat_bonus:
            nilai = nilai * 110 / 100
        return Sampah._bulatkan(nilai)


class SampahLogam(Sampah):
    def __init__(self, nama, harga_per_kg, jenis_logam, id_sampah=None):
        super().__init__(nama, harga_per_kg, id_sampah)
        self.jenis_logam = jenis_logam

    @property
    def jenis_logam(self):
        return self.__jenis_logam

    @jenis_logam.setter
    def jenis_logam(self, nilai):
        if not isinstance(nilai, str) or not nilai.strip():
            raise DataTidakValidError("Jenis logam tidak boleh kosong")
        self.__jenis_logam = nilai.strip()

    @property
    def kategori(self):
        return "logam"

    @property
    def atribut_khusus(self):
        return self.jenis_logam

    def keterangan(self):
        return f"Logam {self.jenis_logam}, harga normal"

    def hitung_nilai(self, berat):
        return Sampah._bulatkan(self._nilai_dasar(berat))

    def __str__(self):
        return super().__str__() + f" [{self.jenis_logam}]"


# Kategori -> class. Dipakai oleh buat_sampah() dan menu.
KELAS_SAMPAH = {
    "organik": SampahOrganik,
    "plastik": SampahPlastik,
    "logam": SampahLogam,
}


def buat_sampah(kategori, nama, harga_per_kg, atribut_khusus, id_sampah=None):
    """Membuat objek subclass yang sesuai dengan kategori."""
    kelas = KELAS_SAMPAH.get(kategori)
    if kelas is None:
        raise DataTidakValidError(f"Kategori sampah tidak dikenal: {kategori}")
    return kelas(nama, harga_per_kg, atribut_khusus, id_sampah)
