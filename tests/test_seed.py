"""Uji seed data (Ken).

Jalankan: python -m unittest tests.test_seed -v
"""

import unittest

from banksampah.database import buka_koneksi, siapkan_skema
from banksampah.repositories.laporan_repo import LaporanRepository
from banksampah.seed import jalankan_seed


class TestSeed(unittest.TestCase):
    def test_seed_mengisi_lalu_tidak_menggandakan(self):
        conn = buka_koneksi(":memory:")
        siapkan_skema(conn)
        self.assertTrue(jalankan_seed(conn))
        self.assertFalse(jalankan_seed(conn))
        r = LaporanRepository(conn).ringkasan()
        self.assertEqual(r["jumlah_nasabah"], 3)
        self.assertEqual(r["total_saldo"], r["total_setor"] - r["total_tarik"])
        conn.close()


if __name__ == "__main__":
    unittest.main()
