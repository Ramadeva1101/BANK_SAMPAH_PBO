"""Custom exception aplikasi Bank Sampah.

Semua exception mewarisi BankSampahError, sehingga lapisan UI cukup
menangkap BankSampahError untuk menampilkan pesan kesalahan.

Exception khusus fitur ditambahkan oleh pemilik fitur di branch masing-masing:
- SampahSudahTerdaftarError  (Ken)
- NasabahSudahTerdaftarError (Gaga)
- SaldoTidakCukupError       (Rama)
"""


class BankSampahError(Exception):
    """Base exception untuk seluruh kesalahan aplikasi Bank Sampah."""


class DataTidakValidError(BankSampahError):
    """Input tidak memenuhi aturan bisnis, misalnya harga, berat, no HP, nama, atau jumlah."""


class DataTidakDitemukanError(BankSampahError):
    """Data dengan id tertentu tidak ada di database."""

    def __init__(self, entitas, id_data):
        self.entitas = entitas
        self.id_data = id_data
        super().__init__(f"{entitas} dengan id {id_data} tidak ditemukan")


class DataMasihDipakaiError(BankSampahError):
    """Data tidak bisa dihapus karena masih dirujuk oleh riwayat transaksi."""

    def __init__(self, entitas, id_data):
        self.entitas = entitas
        self.id_data = id_data
        super().__init__(
            f"{entitas} dengan id {id_data} tidak bisa dihapus "
            "karena masih dipakai di riwayat transaksi"
        )


class PenyimpananError(BankSampahError):
    """Kesalahan database yang bukan pelanggaran aturan bisnis."""


# ============================================================
# Exception fitur Jenis Sampah (Ken)
# ============================================================

class SampahSudahTerdaftarError(BankSampahError):
    """Nama jenis sampah sudah dipakai (tanpa membedakan huruf besar/kecil)."""

    def __init__(self, nama):
        self.nama = nama
        super().__init__(f"Jenis sampah '{nama}' sudah terdaftar")

# ============================================================
# Exception fitur Nasabah (Gaga)
# ============================================================

class NasabahSudahTerdaftarError(BankSampahError):
    """No HP sudah dipakai nasabah lain."""

    def __init__(self, no_hp):
        self.no_hp = no_hp
        super().__init__(f"Nasabah dengan No HP {no_hp} sudah terdaftar")


# ============================================================
# Exception fitur Transaksi (Rama)
# ============================================================

class SaldoTidakCukupError(BankSampahError):
    """Saldo nasabah tidak cukup untuk penarikan atau pembatalan setoran."""

    def __init__(self, saldo, dibutuhkan):
        self.saldo = saldo
        self.dibutuhkan = dibutuhkan
        saldo_teks = f"{saldo:,}".replace(",", ".")
        dibutuhkan_teks = f"{dibutuhkan:,}".replace(",", ".")
        super().__init__(
            f"Saldo tidak cukup (saldo Rp{saldo_teks}, dibutuhkan Rp{dibutuhkan_teks})"
        )
