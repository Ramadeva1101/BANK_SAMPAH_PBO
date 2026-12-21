"""Uji fitur Transaksi (Rama): model, repository, service, dan seed.

Jalankan: python -m unittest tests.test_transaksi -v
"""

import unittest

from banksampah.database import buka_koneksi, siapkan_skema
from banksampah.exceptions import (
    DataTidakDitemukanError, DataTidakValidError, PenyimpananError, SaldoTidakCukupError,
)
from banksampah.models.transaksi import Setor, Tarik, Transaksi
from banksampah.repositories.nasabah_repo import NasabahRepository
from banksampah.repositories.sampah_repo import SampahRepository
from banksampah.repositories.transaksi_repo import TransaksiRepository
from banksampah.services.nasabah_service import NasabahService
from banksampah.services.sampah_service import SampahService
from banksampah.services.transaksi_service import TransaksiService


class TestModelTransaksi(unittest.TestCase):
    def test_transaksi_abstrak(self):
        with self.assertRaises(TypeError):
            Transaksi(1, 1000)

    def test_polymorphism_perubahan_saldo(self):
        daftar = [Setor(1, 1, 5, 16500), Tarik(1, 10000)]
        self.assertEqual([t.perubahan_saldo() for t in daftar], [16500, -10000])
        self.assertEqual([t.perubahan_saldo_pembatalan() for t in daftar], [-16500, 10000])

    def test_jumlah_harus_bulat_positif(self):
        for jumlah in (0, -1, 1.5, "1000", True):
            with self.assertRaises(DataTidakValidError):
                Tarik(1, jumlah)

    def test_jumlah_tidak_bisa_diubah(self):
        t = Tarik(1, 1000)
        with self.assertRaises(AttributeError):
            t.jumlah = 5

    def test_catatan(self):
        self.assertIsNone(Tarik(1, 1000, catatan="   ").catatan)
        with self.assertRaises(DataTidakValidError):
            Tarik(1, 1000, catatan="x" * 201)

    def test_berat_setor(self):
        with self.assertRaises(DataTidakValidError):
            Setor(1, 1, 0, 1000)

    def test_pastikan_bisa_dibatalkan(self):
        Tarik(1, 1000).pastikan_bisa_dibatalkan()
        with self.assertRaises(DataTidakValidError):
            Tarik(1, 1000, status="batal", dibatalkan_pada="2026-12-10 10:00:00").pastikan_bisa_dibatalkan()


class TestTransaksiService(unittest.TestCase):
    def setUp(self):
        self.conn = buka_koneksi(":memory:")
        siapkan_skema(self.conn)
        self.nasabah_repo = NasabahRepository(self.conn)
        self.sampah_repo = SampahRepository(self.conn)
        self.repo = TransaksiRepository(self.conn)
        self.service = TransaksiService(self.conn, self.repo, self.nasabah_repo, self.sampah_repo)
        self.budi = NasabahService(self.conn, self.nasabah_repo).tambah("Budi", "081234567890")
        sampah_service = SampahService(self.conn, self.sampah_repo)
        self.botol = sampah_service.tambah("plastik", "Botol", 3000, 5)
        self.sayur = sampah_service.tambah("organik", "Sayur", 1000, True)

    def tearDown(self):
        self.conn.close()

    def saldo(self):
        return self.nasabah_repo.cari(self.budi.id).saldo

    def jumlah_transaksi(self):
        return len(self.repo.semua())

    def test_setor_menambah_saldo_dan_mencatat(self):
        setor, nasabah = self.service.setor(self.budi.id, self.botol.id, 5, "pagi")
        self.assertEqual((setor.jumlah, nasabah.saldo, setor.catatan), (16500, 16500, "pagi"))
        self.assertEqual(setor.keterangan(), "Setor Botol 5 kg")

    def test_setor_memakai_aturan_tiap_jenis_sampah(self):
        self.service.setor(self.budi.id, self.sayur.id, 3)   # basah 80%
        self.assertEqual(self.saldo(), 2400)

    def test_setor_berat_nol_ditolak(self):
        with self.assertRaises(DataTidakValidError):
            self.service.setor(self.budi.id, self.botol.id, 0)
        self.assertEqual((self.saldo(), self.jumlah_transaksi()), (0, 0))

    def test_setor_nilai_nol_ditolak(self):
        with self.assertRaises(DataTidakValidError):
            self.service.setor(self.budi.id, self.botol.id, 0.0001)

    def test_setor_nasabah_atau_sampah_tidak_ada(self):
        with self.assertRaises(DataTidakDitemukanError):
            self.service.setor(99, self.botol.id, 1)
        with self.assertRaises(DataTidakDitemukanError):
            self.service.setor(self.budi.id, 99, 1)

    def test_tarik(self):
        self.service.setor(self.budi.id, self.botol.id, 5)
        tarik, nasabah = self.service.tarik(self.budi.id, 10000, "SPP")
        self.assertEqual((tarik.jumlah, nasabah.saldo), (10000, 6500))

    def test_tarik_melebihi_saldo(self):
        self.service.setor(self.budi.id, self.sayur.id, 3)
        with self.assertRaises(SaldoTidakCukupError):
            self.service.tarik(self.budi.id, 5000)
        self.assertEqual((self.saldo(), self.jumlah_transaksi()), (2400, 1))

    def test_tarik_nol_ditolak(self):
        with self.assertRaises(DataTidakValidError):
            self.service.tarik(self.budi.id, 0)

    def test_atomic_jika_ubah_saldo_gagal_transaksi_ikut_batal(self):
        def gagal(id_nasabah, selisih):
            raise PenyimpananError("simulasi gagal")
        self.nasabah_repo.ubah_saldo = gagal
        with self.assertRaises(PenyimpananError):
            self.service.setor(self.budi.id, self.botol.id, 5)
        self.assertEqual(self.jumlah_transaksi(), 0)  # INSERT ikut di-rollback

    def test_riwayat_berurutan(self):
        self.service.setor(self.budi.id, self.botol.id, 5)
        self.service.tarik(self.budi.id, 1000)
        nasabah, daftar = self.service.riwayat(self.budi.id)
        self.assertEqual([t.jenis for t in daftar], ["setor", "tarik"])
        self.assertEqual(nasabah.saldo, 15500)

    def test_ubah_catatan(self):
        setor, _ = self.service.setor(self.budi.id, self.botol.id, 5)
        self.service.ubah_catatan(setor.id, "koreksi catatan")
        baru = self.service.cari(setor.id)
        self.assertEqual((baru.catatan, baru.jumlah), ("koreksi catatan", 16500))

    def test_batalkan_tarik_mengembalikan_saldo(self):
        self.service.setor(self.budi.id, self.botol.id, 5)
        tarik, _ = self.service.tarik(self.budi.id, 10000)
        batal, nasabah = self.service.batalkan(tarik.id)
        self.assertEqual((batal.status, nasabah.saldo), ("batal", 16500))
        self.assertIsNotNone(batal.dibatalkan_pada)
        self.assertEqual(self.jumlah_transaksi(), 2)  # tidak dihapus fisik

    def test_batalkan_setor_mengurangi_saldo(self):
        setor, _ = self.service.setor(self.budi.id, self.botol.id, 5)
        _, nasabah = self.service.batalkan(setor.id)
        self.assertEqual(nasabah.saldo, 0)

    def test_batalkan_setor_yang_saldonya_sudah_ditarik_ditolak(self):
        setor, _ = self.service.setor(self.budi.id, self.botol.id, 5)   # +16500
        tarik, _ = self.service.tarik(self.budi.id, 15000)              # sisa 1500
        with self.assertRaises(SaldoTidakCukupError):
            self.service.batalkan(setor.id)
        self.assertEqual(self.saldo(), 1500)
        self.assertTrue(self.service.cari(setor.id).aktif)
        self.assertTrue(self.service.cari(tarik.id).aktif)

    def test_batalkan_dua_kali_ditolak(self):
        tarik_setor, _ = self.service.setor(self.budi.id, self.botol.id, 5)
        self.service.batalkan(tarik_setor.id)
        with self.assertRaises(DataTidakValidError):
            self.service.batalkan(tarik_setor.id)
        self.assertEqual(self.saldo(), 0)


if __name__ == "__main__":
    unittest.main()
