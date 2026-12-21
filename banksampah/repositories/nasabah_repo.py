"""Repository nasabah: semua query tabel nasabah."""

from banksampah.exceptions import DataMasihDipakaiError, DataTidakDitemukanError
from banksampah.models.nasabah import Nasabah
from banksampah.repositories.base import CrudRepository


class NasabahRepository(CrudRepository):
    def tambah(self, nasabah):
        """Saldo tidak ikut disimpan: nasabah baru selalu mulai dari saldo 0 (DEFAULT di tabel)."""
        cur = self._jalankan(
            "INSERT INTO nasabah (nama, no_hp) VALUES (?, ?)",
            (nasabah.nama, nasabah.no_hp),
        )
        return cur.lastrowid

    def cari(self, id_nasabah):
        baris = self._jalankan(
            "SELECT id, nama, no_hp, saldo FROM nasabah WHERE id = ?", (id_nasabah,)
        ).fetchone()
        if baris is None:
            raise DataTidakDitemukanError("Nasabah", id_nasabah)
        return self._ke_objek(baris)

    def cari_no_hp(self, no_hp):
        """None jika tidak ada nasabah dengan no HP tersebut."""
        baris = self._jalankan(
            "SELECT id, nama, no_hp, saldo FROM nasabah WHERE no_hp = ?", (no_hp,)
        ).fetchone()
        return None if baris is None else self._ke_objek(baris)

    def cari_nama(self, kata_kunci):
        """Nasabah yang namanya mengandung kata kunci (tanpa beda huruf besar/kecil)."""
        hasil = self._jalankan(
            "SELECT id, nama, no_hp, saldo FROM nasabah WHERE nama LIKE ? ORDER BY nama",
            (f"%{kata_kunci}%",),  # tanda % ada di nilai parameter, bukan di teks SQL
        ).fetchall()
        return [self._ke_objek(baris) for baris in hasil]

    def semua(self):
        hasil = self._jalankan("SELECT id, nama, no_hp, saldo FROM nasabah ORDER BY id").fetchall()
        return [self._ke_objek(baris) for baris in hasil]

    def ubah(self, nasabah):
        """Hanya nama dan no HP. Saldo diubah lewat ubah_saldo()."""
        cur = self._jalankan(
            "UPDATE nasabah SET nama = ?, no_hp = ? WHERE id = ?",
            (nasabah.nama, nasabah.no_hp, nasabah.id),
        )
        if cur.rowcount == 0:
            raise DataTidakDitemukanError("Nasabah", nasabah.id)

    def ubah_saldo(self, id_nasabah, selisih):
        """Menambah (selisih positif) atau mengurangi (negatif) saldo.

        Dipanggil TransaksiService di dalam `with conn:` miliknya, jadi di sini tidak ada commit.
        Pemeriksaan saldo cukup dilakukan TransaksiService sebelum memanggil method ini.
        """
        cur = self._jalankan(
            "UPDATE nasabah SET saldo = saldo + ? WHERE id = ?", (selisih, id_nasabah)
        )
        if cur.rowcount == 0:
            raise DataTidakDitemukanError("Nasabah", id_nasabah)

    def hapus(self, id_nasabah):
        self.cari(id_nasabah)  # raise DataTidakDitemukanError jika tidak ada
        if self._punya_transaksi(id_nasabah):
            raise DataMasihDipakaiError("Nasabah", id_nasabah)
        self._jalankan("DELETE FROM nasabah WHERE id = ?", (id_nasabah,))

    def _punya_transaksi(self, id_nasabah):
        baris = self._jalankan(
            "SELECT 1 FROM transaksi WHERE nasabah_id = ? LIMIT 1", (id_nasabah,)
        ).fetchone()
        return baris is not None

    def _ke_objek(self, baris):
        return Nasabah(baris["nama"], baris["no_hp"], baris["saldo"], baris["id"])
