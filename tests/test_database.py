"""Uji skema database: data benar diterima, data salah ditolak SQLite.

Jalankan dari folder proyek:  python -m unittest -v
Semua uji memakai database ":memory:", jadi data/banksampah.db tidak tersentuh.
"""

import sqlite3
import unittest

from banksampah.database import DB_PATH, buka_koneksi, siapkan_skema

TANGGAL = "2026-12-03 10:00:00"


class TestSkema(unittest.TestCase):
    def setUp(self):
        self.conn = buka_koneksi(":memory:")
        siapkan_skema(self.conn)

    def tearDown(self):
        self.conn.close()

    # ---------- bantuan ----------
    def sampah(self, nama, kategori, harga=1000, basah=None, berat_bonus=None, jenis_logam=None):
        cur = self.conn.execute(
            "INSERT INTO jenis_sampah (nama, kategori, harga_per_kg, basah, berat_bonus, jenis_logam)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            (nama, kategori, harga, basah, berat_bonus, jenis_logam),
        )
        return cur.lastrowid

    def nasabah(self, nama="Budi", no_hp="081234567890", saldo=0):
        cur = self.conn.execute(
            "INSERT INTO nasabah (nama, no_hp, saldo) VALUES (?, ?, ?)",
            (nama, no_hp, saldo),
        )
        return cur.lastrowid

    def transaksi(self, nasabah_id, jenis, jumlah, sampah_id=None, berat=None,
                  status="aktif", dibatalkan_pada=None, catatan=None):
        self.conn.execute(
            "INSERT INTO transaksi (nasabah_id, sampah_id, jenis, berat, jumlah, tanggal,"
            " catatan, status, dibatalkan_pada) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (nasabah_id, sampah_id, jenis, berat, jumlah, TANGGAL, catatan, status, dibatalkan_pada),
        )

    def ditolak(self, fungsi, *args, **kwargs):
        with self.assertRaises(sqlite3.IntegrityError):
            fungsi(*args, **kwargs)

    # ---------- umum ----------
    def test_skema_aman_dipanggil_ulang(self):
        siapkan_skema(self.conn)

    def test_foreign_key_aktif(self):
        self.assertEqual(self.conn.execute("PRAGMA foreign_keys").fetchone()[0], 1)

    def test_lokasi_database_di_folder_data(self):
        self.assertEqual(DB_PATH.parent.name, "data")
        self.assertEqual(DB_PATH.name, "banksampah.db")

    # ---------- jenis_sampah ----------
    def test_jenis_sampah_valid_diterima(self):
        self.sampah("Sayur", "organik", basah=1)
        self.sampah("Botol", "plastik", berat_bonus=5)
        self.sampah("Kaleng", "logam", jenis_logam="Aluminium")

    def test_organik_basah_null_ditolak(self):
        self.ditolak(self.sampah, "Sayur", "organik")

    def test_organik_basah_bukan_0_1_ditolak(self):
        self.ditolak(self.sampah, "Sayur", "organik", basah=2)

    def test_organik_dengan_berat_bonus_ditolak(self):
        self.ditolak(self.sampah, "Sayur", "organik", basah=1, berat_bonus=5)

    def test_plastik_berat_bonus_null_ditolak(self):
        self.ditolak(self.sampah, "Botol", "plastik")

    def test_plastik_berat_bonus_nol_ditolak(self):
        self.ditolak(self.sampah, "Botol", "plastik", berat_bonus=0)

    def test_logam_jenis_kosong_ditolak(self):
        self.ditolak(self.sampah, "Kaleng", "logam", jenis_logam="   ")

    def test_logam_jenis_null_ditolak(self):
        self.ditolak(self.sampah, "Kaleng", "logam")

    def test_kategori_tidak_dikenal_ditolak(self):
        self.ditolak(self.sampah, "Kaca", "kaca")

    def test_harga_nol_ditolak(self):
        self.ditolak(self.sampah, "Kaleng", "logam", harga=0, jenis_logam="Besi")

    def test_nama_sampah_duplikat_ditolak(self):
        self.sampah("Kaleng", "logam", jenis_logam="Besi")
        self.ditolak(self.sampah, "Kaleng", "logam", jenis_logam="Besi")

    # ---------- nasabah ----------
    def test_no_hp_terlalu_pendek_ditolak(self):
        self.ditolak(self.nasabah, no_hp="081234567")

    def test_no_hp_terlalu_panjang_ditolak(self):
        self.ditolak(self.nasabah, no_hp="08123456789012")

    def test_no_hp_duplikat_ditolak(self):
        self.nasabah()
        self.ditolak(self.nasabah, nama="Budi Palsu")

    def test_nama_nasabah_kosong_ditolak(self):
        self.ditolak(self.nasabah, nama="  ")

    def test_saldo_negatif_ditolak(self):
        self.ditolak(self.nasabah, saldo=-1)

    # ---------- transaksi ----------
    def test_setor_dan_tarik_valid_diterima(self):
        n = self.nasabah()
        s = self.sampah("Botol", "plastik", berat_bonus=5)
        self.transaksi(n, "setor", 16500, sampah_id=s, berat=5)
        self.transaksi(n, "tarik", 10000, catatan="biaya sekolah")

    def test_setor_berat_null_ditolak(self):
        n = self.nasabah()
        s = self.sampah("Botol", "plastik", berat_bonus=5)
        self.ditolak(self.transaksi, n, "setor", 1000, sampah_id=s)

    def test_setor_tanpa_sampah_ditolak(self):
        n = self.nasabah()
        self.ditolak(self.transaksi, n, "setor", 1000, berat=2)

    def test_tarik_dengan_sampah_ditolak(self):
        n = self.nasabah()
        s = self.sampah("Botol", "plastik", berat_bonus=5)
        self.ditolak(self.transaksi, n, "tarik", 1000, sampah_id=s)

    def test_jumlah_nol_ditolak(self):
        n = self.nasabah()
        self.ditolak(self.transaksi, n, "tarik", 0)

    def test_batal_tanpa_waktu_ditolak(self):
        n = self.nasabah()
        self.ditolak(self.transaksi, n, "tarik", 1000, status="batal")

    def test_aktif_dengan_waktu_batal_ditolak(self):
        n = self.nasabah()
        self.ditolak(self.transaksi, n, "tarik", 1000, dibatalkan_pada=TANGGAL)

    def test_batal_dengan_waktu_diterima(self):
        n = self.nasabah()
        self.transaksi(n, "tarik", 1000, status="batal", dibatalkan_pada=TANGGAL)

    def test_catatan_lebih_200_karakter_ditolak(self):
        n = self.nasabah()
        self.ditolak(self.transaksi, n, "tarik", 1000, catatan="x" * 201)

    def test_nasabah_tidak_ada_ditolak(self):
        self.ditolak(self.transaksi, 999, "tarik", 1000)

    def test_hapus_nasabah_yang_punya_transaksi_ditolak(self):
        n = self.nasabah()
        self.transaksi(n, "tarik", 1000)
        with self.assertRaises(sqlite3.IntegrityError):
            self.conn.execute("DELETE FROM nasabah WHERE id = ?", (n,))

    def test_hapus_sampah_yang_dipakai_transaksi_ditolak(self):
        n = self.nasabah()
        s = self.sampah("Botol", "plastik", berat_bonus=5)
        self.transaksi(n, "setor", 1000, sampah_id=s, berat=1)
        with self.assertRaises(sqlite3.IntegrityError):
            self.conn.execute("DELETE FROM jenis_sampah WHERE id = ?", (s,))


class TestPenyimpananPermanen(unittest.TestCase):
    """Data yang di-commit tetap ada setelah koneksi ditutup dan dibuka lagi."""

    def test_data_tetap_ada_setelah_dibuka_ulang(self):
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "data" / "uji.db"

            conn = buka_koneksi(path)
            siapkan_skema(conn)
            with conn:
                conn.execute(
                    "INSERT INTO nasabah (nama, no_hp) VALUES (?, ?)", ("Sari", "085711112222")
                )
            conn.close()

            conn = buka_koneksi(path)
            siapkan_skema(conn)
            baris = conn.execute("SELECT nama FROM nasabah").fetchone()
            conn.close()
            self.assertEqual(baris["nama"], "Sari")


if __name__ == "__main__":
    unittest.main()
