"""Repository transaksi: semua query tabel transaksi.

Transaksi keuangan tidak pernah dihapus secara fisik:
- ubah()  hanya mengubah catatan.
- hapus() berarti pembatalan: status menjadi 'batal' dan waktu pembatalan dicatat.
Perubahan saldo akibat pembatalan diatur TransaksiService.
"""

from banksampah.exceptions import DataTidakDitemukanError
from banksampah.models.transaksi import Setor, Tarik, waktu_sekarang
from banksampah.repositories.base import CrudRepository

SELECT_TRANSAKSI = (
    "SELECT t.id, t.nasabah_id, t.sampah_id, t.jenis, t.berat, t.jumlah, t.tanggal,"
    " t.catatan, t.status, t.dibatalkan_pada, j.nama AS nama_sampah"
    " FROM transaksi t LEFT JOIN jenis_sampah j ON j.id = t.sampah_id"
)


class TransaksiRepository(CrudRepository):
    def tambah(self, transaksi):
        cur = self._jalankan(
            "INSERT INTO transaksi (nasabah_id, sampah_id, jenis, berat, jumlah, tanggal, catatan)"
            " VALUES (?, ?, ?, ?, ?, ?, ?)",
            (transaksi.nasabah_id, transaksi.sampah_id, transaksi.jenis, transaksi.berat,
             transaksi.jumlah, transaksi.tanggal, transaksi.catatan),
        )
        return cur.lastrowid

    def cari(self, id_transaksi):
        baris = self._jalankan(SELECT_TRANSAKSI + " WHERE t.id = ?", (id_transaksi,)).fetchone()
        if baris is None:
            raise DataTidakDitemukanError("Transaksi", id_transaksi)
        return self._ke_objek(baris)

    def semua(self):
        hasil = self._jalankan(SELECT_TRANSAKSI + " ORDER BY t.id").fetchall()
        return [self._ke_objek(baris) for baris in hasil]

    def riwayat(self, id_nasabah):
        hasil = self._jalankan(
            SELECT_TRANSAKSI + " WHERE t.nasabah_id = ? ORDER BY t.tanggal, t.id", (id_nasabah,)
        ).fetchall()
        return [self._ke_objek(baris) for baris in hasil]

    def ubah(self, transaksi):
        """Hanya catatan yang boleh diubah. Jumlah, berat, dan nasabah tetap."""
        cur = self._jalankan(
            "UPDATE transaksi SET catatan = ? WHERE id = ?", (transaksi.catatan, transaksi.id)
        )
        if cur.rowcount == 0:
            raise DataTidakDitemukanError("Transaksi", transaksi.id)

    def hapus(self, id_transaksi):
        """Pembatalan (soft delete): baris tetap ada sebagai riwayat."""
        cur = self._jalankan(
            "UPDATE transaksi SET status = 'batal', dibatalkan_pada = ?"
            " WHERE id = ? AND status = 'aktif'",
            (waktu_sekarang(), id_transaksi),
        )
        if cur.rowcount == 0:
            raise DataTidakDitemukanError("Transaksi aktif", id_transaksi)

    def _ke_objek(self, baris):
        umum = {
            "tanggal": baris["tanggal"],
            "catatan": baris["catatan"],
            "status": baris["status"],
            "dibatalkan_pada": baris["dibatalkan_pada"],
            "id_transaksi": baris["id"],
        }
        if baris["jenis"] == "setor":
            return Setor(baris["nasabah_id"], baris["sampah_id"], baris["berat"], baris["jumlah"],
                         nama_sampah=baris["nama_sampah"], **umum)
        return Tarik(baris["nasabah_id"], baris["jumlah"], **umum)
