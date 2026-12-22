"""Uji fondasi: kontrak abstrak repository dan menu."""

import unittest

from banksampah.database import buka_koneksi, siapkan_skema
from banksampah.exceptions import DataTidakValidError, PenyimpananError
from banksampah.repositories.base import BaseRepository, CrudRepository
from banksampah.ui.menu_base import Menu
from banksampah.ui.menu_utama import MenuUtama
from banksampah.ui.tampilan import rupiah


class TestKontrakAbstrak(unittest.TestCase):
    def test_base_repository_tidak_bisa_dibuat_langsung(self):
        with self.assertRaises(TypeError):
            BaseRepository(None)

    def test_crud_repository_wajib_ubah_dan_hapus(self):
        class RepoSetengah(CrudRepository):
            def tambah(self, obj): ...
            def cari(self, id_data): ...
            def semua(self): ...
            def _ke_objek(self, baris): ...

        with self.assertRaises(TypeError):
            RepoSetengah(None)

    def test_menu_tidak_bisa_dibuat_langsung(self):
        with self.assertRaises(TypeError):
            Menu("Uji")

    def test_menu_utama_label_keluar(self):
        self.assertEqual(MenuUtama({}).label_nol, "Keluar")
        self.assertEqual(Menu.label_nol, "Kembali")


class TestJalankanQuery(unittest.TestCase):
    def test_error_database_dibungkus_penyimpanan_error(self):
        class RepoUji(BaseRepository):
            def tambah(self, obj): ...
            def cari(self, id_data): ...
            def semua(self): ...
            def _ke_objek(self, baris): ...

        conn = buka_koneksi(":memory:")
        siapkan_skema(conn)
        repo = RepoUji(conn)
        with self.assertRaises(PenyimpananError):
            repo._jalankan("INSERT INTO nasabah (nama, no_hp, saldo) VALUES (?, ?, ?)",
                           ("Budi", "081234567890", -5))
        with self.assertRaises(PenyimpananError):
            repo._jalankan("SELECT * FROM tabel_tidak_ada")
        conn.close()

    def test_angka_terlalu_besar_jadi_data_tidak_valid(self):
        # Angka di luar batas INTEGER SQLite tidak boleh membuat aplikasi crash.
        class RepoUji(BaseRepository):
            def tambah(self, obj): ...
            def cari(self, id_data): ...
            def semua(self): ...
            def _ke_objek(self, baris): ...

        conn = buka_koneksi(":memory:")
        siapkan_skema(conn)
        with self.assertRaises(DataTidakValidError):
            RepoUji(conn)._jalankan("SELECT * FROM nasabah WHERE id = ?", (10 ** 30,))
        conn.close()


class TestFormat(unittest.TestCase):
    def test_rupiah(self):
        self.assertEqual(rupiah(12500), "Rp12.500")
        self.assertEqual(rupiah(0), "Rp0")


if __name__ == "__main__":
    unittest.main()
