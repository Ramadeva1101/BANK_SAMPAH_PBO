"""Uji fitur Laporan (Gaga).

Data transaksi dimasukkan langsung dengan SQL karena fitur transaksi milik Rama.
Jalankan: python -m unittest tests.test_laporan -v
"""

import unittest

from banksampah.database import buka_koneksi, siapkan_skema
from banksampah.repositories.laporan_repo import LaporanRepository
from banksampah.services.laporan_service import LaporanService

TANGGAL = "2026-12-10 09:00:00"


class TestLaporan(unittest.TestCase):
    def setUp(self):
        self.conn = buka_koneksi(":memory:")
        siapkan_skema(self.conn)
        self.service = LaporanService(LaporanRepository(self.conn))

    def tearDown(self):
        self.conn.close()

    def isi_data(self):
        with self.conn:
            c = self.conn
            c.execute("INSERT INTO jenis_sampah (nama, kategori, harga_per_kg, berat_bonus)"
                      " VALUES ('Botol', 'plastik', 3000, 5)")
            c.execute("INSERT INTO jenis_sampah (nama, kategori, harga_per_kg, jenis_logam)"
                      " VALUES ('Kaleng', 'logam', 8000, 'Aluminium')")
            c.execute("INSERT INTO jenis_sampah (nama, kategori, harga_per_kg, basah)"
                      " VALUES ('Sayur', 'organik', 1000, 1)")
            c.execute("INSERT INTO nasabah (nama, no_hp, saldo) VALUES ('Budi', '081234567890', 18500)")
            c.execute("INSERT INTO nasabah (nama, no_hp, saldo) VALUES ('Sari', '085711112222', 0)")
            transaksi = [
                (1, 1, "setor", 5, 16500, "aktif", None),
                (1, 2, "setor", 1.5, 12000, "aktif", None),
                (1, None, "tarik", None, 10000, "aktif", None),
                (2, 1, "setor", 2, 6000, "batal", TANGGAL),  # batal: tidak dihitung
            ]
            c.executemany(
                "INSERT INTO transaksi (nasabah_id, sampah_id, jenis, berat, jumlah, tanggal,"
                " status, dibatalkan_pada) VALUES (?, ?, ?, ?, ?, '" + TANGGAL + "', ?, ?)",
                transaksi,
            )

    def test_database_kosong(self):
        data, total = self.service.rekap_setoran()
        self.assertEqual((data, total), ([], 0))
        r = self.service.ringkasan()
        self.assertEqual((r["jumlah_nasabah"], r["total_saldo"]), (0, 0))

    def test_rekap_setoran_per_jenis(self):
        self.isi_data()
        data, total = self.service.rekap_setoran()
        self.assertEqual(total, 28500)
        self.assertEqual([b["nama"] for b in data], ["Botol", "Kaleng", "Sayur"])
        botol = data[0]
        self.assertEqual((botol["jumlah_setor"], botol["total_berat"], botol["total_nilai"]), (1, 5, 16500))
        self.assertEqual(botol["persen"], 57.9)
        self.assertEqual((data[2]["jumlah_setor"], data[2]["persen"]), (0, 0.0))

    def test_saldo_nasabah_urut_terbesar(self):
        self.isi_data()
        self.assertEqual([b["nama"] for b in self.service.saldo_nasabah()], ["Budi", "Sari"])

    def test_ringkasan_mengabaikan_transaksi_batal(self):
        self.isi_data()
        r = self.service.ringkasan()
        self.assertEqual(
            (r["jumlah_nasabah"], r["total_saldo"], r["total_setor"], r["total_tarik"]),
            (2, 18500, 28500, 10000),
        )


if __name__ == "__main__":
    unittest.main()
