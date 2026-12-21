"""Service transaksi: setor, tarik, riwayat, ubah catatan, dan pembatalan.

Setiap operasi yang mengubah saldo dibungkus SATU `with self._conn:`.
Jika salah satu query gagal, semua perubahan di blok itu di-rollback,
sehingga saldo dan riwayat transaksi selalu konsisten.
"""

from banksampah.exceptions import DataTidakValidError, SaldoTidakCukupError
from banksampah.models.transaksi import Setor, Tarik


class TransaksiService:
    def __init__(self, conn, transaksi_repo, nasabah_repo, sampah_repo):
        self._conn = conn
        self._repo = transaksi_repo
        self._nasabah_repo = nasabah_repo
        self._sampah_repo = sampah_repo

    # ---------- data pendukung untuk menu ----------
    def daftar_nasabah(self):
        return self._nasabah_repo.semua()

    def daftar_sampah(self):
        return self._sampah_repo.semua()

    def cari(self, id_transaksi):
        return self._repo.cari(id_transaksi)

    def cari_nasabah(self, id_nasabah):
        return self._nasabah_repo.cari(id_nasabah)

    # ---------- setor ----------
    def hitung_setoran(self, id_sampah, berat):
        """Pratinjau nilai setoran sebelum disimpan."""
        sampah = self._sampah_repo.cari(id_sampah)
        jumlah = sampah.hitung_nilai(berat)  # polymorphism: aturan tiap jenis sampah
        if jumlah <= 0:
            raise DataTidakValidError("Nilai setoran Rp0. Berat terlalu kecil untuk dicatat")
        return sampah, jumlah

    def setor(self, id_nasabah, id_sampah, berat, catatan=None):
        nasabah = self._nasabah_repo.cari(id_nasabah)
        sampah, jumlah = self.hitung_setoran(id_sampah, berat)
        setor = Setor(nasabah.id, sampah.id, berat, jumlah, nama_sampah=sampah.nama, catatan=catatan)
        return self.__simpan(setor)

    # ---------- tarik ----------
    def periksa_tarik(self, id_nasabah, jumlah, catatan=None):
        """Validasi penarikan tanpa menyimpan. Dipakai menu sebelum konfirmasi."""
        nasabah = self._nasabah_repo.cari(id_nasabah)
        tarik = Tarik(nasabah.id, jumlah, catatan=catatan)  # validasi jumlah > 0
        if tarik.jumlah > nasabah.saldo:
            raise SaldoTidakCukupError(nasabah.saldo, tarik.jumlah)
        return tarik

    def tarik(self, id_nasabah, jumlah, catatan=None):
        return self.__simpan(self.periksa_tarik(id_nasabah, jumlah, catatan))

    def __simpan(self, transaksi):
        with self._conn:
            id_baru = self._repo.tambah(transaksi)
            self._nasabah_repo.ubah_saldo(transaksi.nasabah_id, transaksi.perubahan_saldo())
        return self._repo.cari(id_baru), self._nasabah_repo.cari(transaksi.nasabah_id)

    # ---------- riwayat ----------
    def riwayat(self, id_nasabah):
        nasabah = self._nasabah_repo.cari(id_nasabah)
        return nasabah, self._repo.riwayat(id_nasabah)

    # ---------- update: catatan ----------
    def ubah_catatan(self, id_transaksi, catatan):
        transaksi = self._repo.cari(id_transaksi)
        transaksi.catatan = catatan  # setter memvalidasi panjang
        with self._conn:
            self._repo.ubah(transaksi)
        return transaksi

    # ---------- delete: pembatalan ----------
    def periksa_batal(self, id_transaksi):
        """Validasi pembatalan tanpa menyimpan. Dipakai menu sebelum konfirmasi."""
        transaksi = self._repo.cari(id_transaksi)
        transaksi.pastikan_bisa_dibatalkan()
        nasabah = self._nasabah_repo.cari(transaksi.nasabah_id)
        selisih = transaksi.perubahan_saldo_pembatalan()
        # Membatalkan setor mengurangi saldo; tolak jika saldonya sudah ditarik.
        if nasabah.saldo + selisih < 0:
            raise SaldoTidakCukupError(nasabah.saldo, -selisih)
        return transaksi, nasabah, selisih

    def batalkan(self, id_transaksi):
        transaksi, nasabah, selisih = self.periksa_batal(id_transaksi)
        with self._conn:
            self._repo.hapus(transaksi.id)
            self._nasabah_repo.ubah_saldo(nasabah.id, selisih)
        # Objek dibaca ulang dari database setelah commit, jadi status di memori selalu sama dengan database.
        return self._repo.cari(transaksi.id), self._nasabah_repo.cari(nasabah.id)
