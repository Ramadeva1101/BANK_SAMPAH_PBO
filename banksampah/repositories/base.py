"""Kontrak abstrak untuk semua repository.

Aturan untuk semua repository:
- Tidak pernah memanggil commit(). Commit diatur service dengan `with self._conn:`.
- Tidak pernah membuka koneksi sendiri. Koneksi diterima lewat constructor.
- Selalu memakai placeholder `?` untuk nilai dari pengguna.
"""

import sqlite3
from abc import ABC, abstractmethod

from banksampah.exceptions import DataTidakValidError, PenyimpananError


class BaseRepository(ABC):
    """Repository yang bisa menambah, mencari satu data, dan mengambil semua data."""

    def __init__(self, conn):
        self._conn = conn

    @abstractmethod
    def tambah(self, obj):
        """Menyimpan objek baru dan mengembalikan id barunya."""

    @abstractmethod
    def cari(self, id_data):
        """Mengembalikan satu objek, atau raise DataTidakDitemukanError."""

    @abstractmethod
    def semua(self):
        """Mengembalikan list berisi semua objek."""

    @abstractmethod
    def _ke_objek(self, baris):
        """Mengubah satu baris hasil query (sqlite3.Row) menjadi objek model."""

    def _jalankan(self, sql, parameter=()):
        """Menjalankan satu query dan mengubah error sqlite3 menjadi PenyimpananError.

        Aturan bisnis (duplikat, data dipakai, data tidak ada) dicek lebih dulu
        oleh repository atau service, sehingga error di sini hanya muncul jika
        pengaman terakhir (CHECK, UNIQUE, FOREIGN KEY) di database menolak data.
        """
        try:
            return self._conn.execute(sql, parameter)
        except sqlite3.IntegrityError as e:
            raise PenyimpananError(f"Data ditolak database: {e}") from e
        except sqlite3.Error as e:
            raise PenyimpananError(f"Gagal mengakses database: {e}") from e
        except OverflowError as e:
            # SQLite INTEGER maksimal 64-bit; angka input yang lebih besar tidak bisa disimpan.
            raise DataTidakValidError("Angka terlalu besar") from e


class CrudRepository(BaseRepository):
    """Repository dengan CRUD lengkap: ditambah ubah dan hapus."""

    @abstractmethod
    def ubah(self, obj):
        """Menyimpan perubahan objek yang sudah punya id."""

    @abstractmethod
    def hapus(self, id_data):
        """Menghapus data, atau raise DataMasihDipakaiError jika masih dipakai transaksi."""
