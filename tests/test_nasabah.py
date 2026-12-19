"""Uji fitur Nasabah (Gaga): model, repository, service.

Jalankan: python -m unittest tests.test_nasabah -v
"""

import unittest

from banksampah.database import buka_koneksi, siapkan_skema
from banksampah.exceptions import (
    DataMasihDipakaiError, DataTidakDitemukanError, DataTidakValidError,
    NasabahSudahTerdaftarError,
)
from banksampah.models.nasabah import Nasabah
from banksampah.repositories.nasabah_repo import NasabahRepository
from banksampah.services.nasabah_service import NasabahService


class TestModelNasabah(unittest.TestCase):
    def test_no_hp_valid(self):
        for no_hp in ("0812345678", "081234567890", "0812345678901"):
            self.assertTrue(Nasabah.validasi_hp(no_hp))

    def test_no_hp_tidak_valid(self):
        for no_hp in ("081234567", "08123456789012", "6281234567890", "08123abc890", 81234567890, ""):
            with self.assertRaises(DataTidakValidError):
                Nasabah("Budi", no_hp)

    def test_nama_kosong_ditolak(self):
        with self.assertRaises(DataTidakValidError):
            Nasabah("   ", "081234567890")

    def test_saldo_hanya_bisa_dibaca(self):
        n = Nasabah("Budi", "081234567890", 5000)
        self.assertEqual(n.saldo, 5000)
        with self.assertRaises(AttributeError):
            n.saldo = 999999

    def test_saldo_negatif_ditolak(self):
        with self.assertRaises(DataTidakValidError):
            Nasabah("Budi", "081234567890", -1)

    def test_kode_dari_id(self):
        self.assertEqual(Nasabah("Budi", "081234567890", 0, 7).kode, "NSB007")
        self.assertEqual(Nasabah("Budi", "081234567890").kode, "-")


class TestRepositoryDanService(unittest.TestCase):
    def setUp(self):
        self.conn = buka_koneksi(":memory:")
        siapkan_skema(self.conn)
        self.repo = NasabahRepository(self.conn)
        self.service = NasabahService(self.conn, self.repo)

    def tearDown(self):
        self.conn.close()

    def test_tambah_mulai_saldo_nol(self):
        n = self.service.tambah("Budi", "081234567890")
        self.assertEqual((n.id, n.kode, n.saldo), (1, "NSB001", 0))

    def test_no_hp_duplikat_ditolak(self):
        self.service.tambah("Budi", "081234567890")
        with self.assertRaises(NasabahSudahTerdaftarError):
            self.service.tambah("Budi Palsu", "081234567890")

    def test_cari_nama_tanpa_beda_huruf(self):
        self.service.tambah("Budi Santoso", "081234567890")
        self.service.tambah("Sari", "085711112222")
        hasil = self.service.cari_nama("budi")
        self.assertEqual([n.nama for n in hasil], ["Budi Santoso"])

    def test_cari_nama_kosong_ditolak(self):
        with self.assertRaises(DataTidakValidError):
            self.service.cari_nama("  ")

    def test_cari_nama_tidak_bisa_disuntik_sql(self):
        self.service.tambah("Budi", "081234567890")
        self.assertEqual(self.service.cari_nama("' OR '1'='1"), [])

    def test_ubah_tidak_mengubah_saldo(self):
        n = self.service.tambah("Budi", "081234567890")
        with self.conn:
            self.repo.ubah_saldo(n.id, 10000)
        self.service.ubah(n.id, "Budi S", "081299998888")
        baru = self.service.cari(n.id)
        self.assertEqual((baru.nama, baru.no_hp, baru.saldo), ("Budi S", "081299998888", 10000))

    def test_ubah_ke_no_hp_milik_orang_lain_ditolak(self):
        self.service.tambah("Budi", "081234567890")
        sari = self.service.tambah("Sari", "085711112222")
        with self.assertRaises(NasabahSudahTerdaftarError):
            self.service.ubah(sari.id, "Sari", "081234567890")

    def test_ubah_saldo_tambah_dan_kurang(self):
        n = self.service.tambah("Budi", "081234567890")
        with self.conn:
            self.repo.ubah_saldo(n.id, 20000)
            self.repo.ubah_saldo(n.id, -5000)
        self.assertEqual(self.service.cari(n.id).saldo, 15000)

    def test_ubah_saldo_tidak_commit_sendiri(self):
        n = self.service.tambah("Budi", "081234567890")
        try:
            with self.conn:
                self.repo.ubah_saldo(n.id, 20000)
                raise RuntimeError("gagal di tengah transaksi")
        except RuntimeError:
            pass
        self.assertEqual(self.service.cari(n.id).saldo, 0)  # di-rollback

    def test_ubah_saldo_nasabah_tidak_ada(self):
        with self.assertRaises(DataTidakDitemukanError):
            self.repo.ubah_saldo(99, 1000)

    def test_hapus(self):
        n = self.service.tambah("Budi", "081234567890")
        self.service.hapus(n.id)
        with self.assertRaises(DataTidakDitemukanError):
            self.service.cari(n.id)

    def test_hapus_nasabah_yang_punya_transaksi_ditolak(self):
        n = self.service.tambah("Budi", "081234567890")
        with self.conn:
            self.conn.execute(
                "INSERT INTO transaksi (nasabah_id, jenis, jumlah, tanggal)"
                " VALUES (?, 'tarik', 1000, '2026-12-10 09:00:00')", (n.id,)
            )
        with self.assertRaises(DataMasihDipakaiError):
            self.service.hapus(n.id)


if __name__ == "__main__":
    unittest.main()
