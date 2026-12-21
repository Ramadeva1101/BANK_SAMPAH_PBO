"""Model nasabah bank sampah."""

from banksampah.exceptions import DataTidakValidError


class Nasabah:
    """Nasabah beserta saldonya.

    Saldo hanya bisa dibaca (tidak ada setter). Saldo berubah lewat transaksi
    setor/tarik yang menyimpan perubahan langsung ke database.
    """

    def __init__(self, nama, no_hp, saldo=0, id_nasabah=None):
        self._id = id_nasabah
        self.nama = nama      # lewat setter
        self.no_hp = no_hp    # lewat setter
        if isinstance(saldo, bool) or not isinstance(saldo, int) or saldo < 0:
            raise DataTidakValidError(f"Saldo tidak valid: {saldo}")
        self.__saldo = saldo

    # ---------- encapsulation ----------
    @property
    def id(self):
        return self._id

    @property
    def kode(self):
        """Kode nasabah dari id database, misalnya id 7 -> 'NSB007'."""
        return "-" if self._id is None else f"NSB{self._id:03d}"

    @property
    def nama(self):
        return self._nama

    @nama.setter
    def nama(self, nilai):
        if not isinstance(nilai, str) or not nilai.strip():
            raise DataTidakValidError("Nama nasabah tidak boleh kosong")
        self._nama = nilai.strip()

    @property
    def no_hp(self):
        return self.__no_hp

    @no_hp.setter
    def no_hp(self, nilai):
        if not Nasabah.validasi_hp(nilai):
            raise DataTidakValidError(
                f"No HP tidak valid: {nilai}. Harus angka, diawali 08, panjang 10-13 digit"
            )
        self.__no_hp = nilai

    @property
    def saldo(self):
        return self.__saldo

    @staticmethod
    def validasi_hp(no_hp):
        return (
            isinstance(no_hp, str)
            and no_hp.isdigit()
            and no_hp.startswith("08")
            and 10 <= len(no_hp) <= 13
        )

    def __str__(self):
        return f"{self.kode} | {self.nama} | {self.no_hp} | Saldo Rp{self.saldo}"
