"""Repository laporan: query rekap (hanya membaca).

Tidak mewarisi BaseRepository karena laporan tidak menambah, mencari satu,
atau mengubah data. Memaksakan method tambah() di sini hanya akan membuat
method yang tidak pernah dipakai.
"""

import sqlite3

from banksampah.exceptions import PenyimpananError


class LaporanRepository:
    def __init__(self, conn):
        self._conn = conn

    def setoran_per_jenis(self):
        """Total setoran aktif per jenis sampah, termasuk jenis yang belum pernah disetor."""
        return self.__ambil(
            """
            SELECT j.nama,
                   j.kategori,
                   COUNT(t.id)                AS jumlah_setor,
                   COALESCE(SUM(t.berat), 0)  AS total_berat,
                   COALESCE(SUM(t.jumlah), 0) AS total_nilai
            FROM jenis_sampah j
            LEFT JOIN transaksi t
                   ON t.sampah_id = j.id AND t.jenis = 'setor' AND t.status = 'aktif'
            GROUP BY j.id
            ORDER BY total_nilai DESC, j.nama
            """
        )

    def saldo_nasabah(self):
        return self.__ambil(
            "SELECT id, nama, no_hp, saldo FROM nasabah ORDER BY saldo DESC, nama"
        )

    def ringkasan(self):
        baris = self.__ambil(
            """
            SELECT (SELECT COUNT(*) FROM nasabah)                 AS jumlah_nasabah,
                   (SELECT COALESCE(SUM(saldo), 0) FROM nasabah)  AS total_saldo,
                   (SELECT COALESCE(SUM(jumlah), 0) FROM transaksi
                     WHERE jenis = 'setor' AND status = 'aktif')  AS total_setor,
                   (SELECT COALESCE(SUM(jumlah), 0) FROM transaksi
                     WHERE jenis = 'tarik' AND status = 'aktif')  AS total_tarik
            """
        )
        return baris[0]

    def __ambil(self, sql, parameter=()):
        try:
            return [dict(baris) for baris in self._conn.execute(sql, parameter).fetchall()]
        except sqlite3.Error as e:
            raise PenyimpananError(f"Gagal membaca laporan: {e}") from e
