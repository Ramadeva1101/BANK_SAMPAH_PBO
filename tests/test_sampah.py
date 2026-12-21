"""Uji fitur Jenis Sampah (Ken): model, repository, service.

Jalankan: python -m unittest tests.test_sampah -v
"""

import unittest

from banksampah.database import buka_koneksi, siapkan_skema
from banksampah.exceptions import (
    DataMasihDipakaiError, DataTidakDitemukanError, DataTidakValidError,
    SampahSudahTerdaftarError,
)
from banksampah.models.sampah import (
    Sampah, SampahLogam, SampahOrganik, SampahPlastik, buat_sampah,
)
from banksampah.repositories.sampah_repo import SampahRepository
from banksampah.services.sampah_service import SampahService


class TestModelSampah(unittest.TestCase):
    def test_sampah_abstrak_tidak_bisa_dibuat(self):
        with self.assertRaises(TypeError):
            Sampah("Apa saja", 1000)

    def test_organik_basah_dihargai_80_persen(self):
        sayur = SampahOrganik("Sayur Basah", 1000, True)
        self.assertEqual(sayur.hitung_nilai(3), 2400)

    def test_organik_kering_harga_penuh(self):
        daun = SampahOrganik("Daun Kering", 1000, False)
        self.assertEqual(daun.hitung_nilai(3), 3000)

    def test_plastik_dapat_bonus_jika_mencapai_berat(self):
        botol = SampahPlastik("Botol", 3000, 5)
        self.assertEqual(botol.hitung_nilai(5), 16500)
        self.assertEqual(botol.hitung_nilai(4), 12000)

    def test_logam_harga_normal(self):
        kaleng = SampahLogam("Kaleng", 8000, "Aluminium")
        self.assertEqual(kaleng.hitung_nilai(1.5), 12000)

    def test_pembulatan_setengah_ke_atas(self):
        kardus = SampahOrganik("Kardus", 1, False)
        self.assertEqual(kardus.hitung_nilai(2.5), 3)   # round(2.5) akan menghasilkan 2

    def test_hasil_selalu_int(self):
        self.assertIsInstance(SampahOrganik("Sayur", 999, True).hitung_nilai(1.3), int)

    def test_polymorphism_tanpa_cek_tipe(self):
        daftar = [SampahOrganik("A", 1000, True), SampahPlastik("B", 1000, 2), SampahLogam("C", 1000, "Besi")]
        self.assertEqual([s.hitung_nilai(2) for s in daftar], [1600, 2200, 2000])

    def test_validasi_harga(self):
        for harga in (0, -500, 1.5, "1000", True):
            with self.assertRaises(DataTidakValidError):
                SampahLogam("Besi", harga, "Besi")

    def test_validasi_berat(self):
        sayur = SampahOrganik("Sayur", 1000, True)
        for berat in (0, -2, "3", float("inf")):
            with self.assertRaises(DataTidakValidError):
                sayur.hitung_nilai(berat)

    def test_validasi_atribut_khusus(self):
        with self.assertRaises(DataTidakValidError):
            SampahOrganik("Sayur", 1000, "ya")
        with self.assertRaises(DataTidakValidError):
            SampahPlastik("Botol", 1000, 0)
        with self.assertRaises(DataTidakValidError):
            SampahLogam("Kaleng", 1000, "  ")

    def test_nama_kosong_ditolak(self):
        with self.assertRaises(DataTidakValidError):
            SampahLogam("   ", 1000, "Besi")

    def test_harga_tersembunyi(self):
        kaleng = SampahLogam("Kaleng", 8000, "Aluminium")
        with self.assertRaises(AttributeError):
            kaleng.__harga_per_kg

    def test_buat_sampah_kategori_salah(self):
        with self.assertRaises(DataTidakValidError):
            buat_sampah("kaca", "Botol Kaca", 1000, None)


class TestRepositoryDanService(unittest.TestCase):
    def setUp(self):
        self.conn = buka_koneksi(":memory:")
        siapkan_skema(self.conn)
        self.repo = SampahRepository(self.conn)
        self.service = SampahService(self.conn, self.repo)

    def tearDown(self):
        self.conn.close()

    def test_tambah_dan_baca_kembali_jadi_subclass_yang_tepat(self):
        self.service.tambah("organik", "Sayur", 1000, True)
        self.service.tambah("plastik", "Botol", 3000, 5)
        self.service.tambah("logam", "Kaleng", 8000, "Aluminium")
        daftar = self.service.daftar()
        self.assertEqual([type(s) for s in daftar], [SampahOrganik, SampahPlastik, SampahLogam])
        self.assertIs(daftar[0].basah, True)
        self.assertEqual(daftar[1].berat_bonus, 5.0)
        self.assertEqual(daftar[2].jenis_logam, "Aluminium")

    def test_nama_duplikat_ditolak_tanpa_beda_huruf(self):
        self.service.tambah("logam", "Kaleng", 8000, "Aluminium")
        with self.assertRaises(SampahSudahTerdaftarError):
            self.service.tambah("logam", "kaleng", 7000, "Besi")

    def test_ubah(self):
        s = self.service.tambah("plastik", "Botol", 3000, 5)
        self.service.ubah(s.id, "Botol PET", 3500, 4)
        baru = self.service.cari(s.id)
        self.assertEqual((baru.nama, baru.harga_per_kg, baru.berat_bonus), ("Botol PET", 3500, 4.0))

    def test_ubah_ke_nama_lain_yang_sudah_ada_ditolak(self):
        self.service.tambah("logam", "Kaleng", 8000, "Aluminium")
        s = self.service.tambah("logam", "Besi", 5000, "Besi")
        with self.assertRaises(SampahSudahTerdaftarError):
            self.service.ubah(s.id, "KALENG", 5000, "Besi")

    def test_ubah_nama_sendiri_boleh(self):
        s = self.service.tambah("logam", "Kaleng", 8000, "Aluminium")
        self.service.ubah(s.id, "Kaleng", 9000, "Aluminium")
        self.assertEqual(self.service.cari(s.id).harga_per_kg, 9000)

    def test_ubah_harga_salah_tidak_menyimpan_apa_pun(self):
        s = self.service.tambah("logam", "Kaleng", 8000, "Aluminium")
        with self.assertRaises(DataTidakValidError):
            self.service.ubah(s.id, "Kaleng", -1, "Aluminium")
        self.assertEqual(self.service.cari(s.id).harga_per_kg, 8000)

    def test_hapus(self):
        s = self.service.tambah("logam", "Kaleng", 8000, "Aluminium")
        self.service.hapus(s.id)
        with self.assertRaises(DataTidakDitemukanError):
            self.service.cari(s.id)

    def test_hapus_id_tidak_ada(self):
        with self.assertRaises(DataTidakDitemukanError):
            self.service.hapus(99)

    def test_hapus_sampah_yang_dipakai_transaksi_ditolak(self):
        s = self.service.tambah("plastik", "Botol", 3000, 5)
        with self.conn:
            self.conn.execute("INSERT INTO nasabah (nama, no_hp) VALUES (?, ?)", ("Budi", "081234567890"))
            self.conn.execute(
                "INSERT INTO transaksi (nasabah_id, sampah_id, jenis, berat, jumlah, tanggal)"
                " VALUES (1, ?, 'setor', 5, 16500, '2026-12-10 09:00:00')", (s.id,)
            )
        with self.assertRaises(DataMasihDipakaiError):
            self.service.hapus(s.id)


if __name__ == "__main__":
    unittest.main()
