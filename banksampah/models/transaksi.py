"""Model transaksi: Setor dan Tarik.

Transaksi adalah class abstrak. Setor menambah saldo, Tarik mengurangi saldo.
Service cukup memanggil perubahan_saldo() tanpa peduli jenis objeknya (polymorphism).
"""

from abc import ABC, abstractmethod
from datetime import datetime

from banksampah.exceptions import DataTidakValidError

STATUS_SAH = ("aktif", "batal")


def waktu_sekarang():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


class Transaksi(ABC):
    def __init__(self, nasabah_id, jumlah, tanggal=None, catatan=None,
                 status="aktif", dibatalkan_pada=None, id_transaksi=None):
        if isinstance(jumlah, bool) or not isinstance(jumlah, int) or jumlah <= 0:
            raise DataTidakValidError(f"Jumlah transaksi harus lebih dari 0, diterima: {jumlah}")
        if status not in STATUS_SAH:
            raise DataTidakValidError(f"Status transaksi tidak dikenal: {status}")
        self._id = id_transaksi
        self._nasabah_id = nasabah_id
        self.__jumlah = jumlah
        self.__status = status
        self._tanggal = tanggal or waktu_sekarang()
        self._dibatalkan_pada = dibatalkan_pada
        self.catatan = catatan  # lewat setter

    # ---------- encapsulation ----------
    @property
    def id(self):
        return self._id

    @property
    def nasabah_id(self):
        return self._nasabah_id

    @property
    def jumlah(self):
        return self.__jumlah

    @property
    def status(self):
        return self.__status

    @property
    def aktif(self):
        return self.__status == "aktif"

    @property
    def tanggal(self):
        return self._tanggal

    @property
    def dibatalkan_pada(self):
        return self._dibatalkan_pada

    @property
    def catatan(self):
        return self._catatan

    @catatan.setter
    def catatan(self, nilai):
        """Catatan boleh kosong (None). Teks kosong dianggap tidak ada catatan."""
        if nilai is not None:
            if not isinstance(nilai, str):
                raise DataTidakValidError("Catatan harus berupa teks")
            nilai = nilai.strip() or None
        if nilai is not None and len(nilai) > 200:
            raise DataTidakValidError("Catatan maksimal 200 karakter")
        self._catatan = nilai

    # ---------- abstraksi ----------
    @property
    @abstractmethod
    def jenis(self):
        """'setor' atau 'tarik'."""

    @abstractmethod
    def perubahan_saldo(self):
        """Selisih saldo akibat transaksi ini: positif untuk setor, negatif untuk tarik."""

    @abstractmethod
    def keterangan(self):
        """Teks singkat untuk tabel riwayat."""

    # ---------- pembatalan ----------
    def pastikan_bisa_dibatalkan(self):
        """Hanya memeriksa. Status objek tidak diubah di sini;
        status baru dibaca ulang dari database setelah pembatalan berhasil di-commit."""
        if not self.aktif:
            raise DataTidakValidError(f"Transaksi {self.id} sudah dibatalkan")

    def perubahan_saldo_pembatalan(self):
        """Membatalkan berarti membalik perubahan saldo semula."""
        return -self.perubahan_saldo()


class Setor(Transaksi):
    def __init__(self, nasabah_id, sampah_id, berat, jumlah, nama_sampah=None, **lainnya):
        super().__init__(nasabah_id, jumlah, **lainnya)
        if (isinstance(berat, bool) or not isinstance(berat, (int, float)) or berat <= 0):
            raise DataTidakValidError(f"Berat setoran harus lebih dari 0, diterima: {berat}")
        self._sampah_id = sampah_id
        self._berat = float(berat)
        self._nama_sampah = nama_sampah

    @property
    def sampah_id(self):
        return self._sampah_id

    @property
    def berat(self):
        return self._berat

    @property
    def jenis(self):
        return "setor"

    def perubahan_saldo(self):
        return self.jumlah

    def keterangan(self):
        nama = self._nama_sampah or f"sampah #{self._sampah_id}"
        return f"Setor {nama} {self._berat:g} kg"


class Tarik(Transaksi):
    @property
    def sampah_id(self):
        return None

    @property
    def berat(self):
        return None

    @property
    def jenis(self):
        return "tarik"

    def perubahan_saldo(self):
        return -self.jumlah

    def keterangan(self):
        return "Tarik saldo"
