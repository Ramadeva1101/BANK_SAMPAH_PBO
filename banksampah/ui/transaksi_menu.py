"""Menu Transaksi: setor, tarik, riwayat, ubah catatan, batalkan."""

from banksampah.ui.menu_base import Menu
from banksampah.ui.tampilan import (
    buat_tabel, console, konfirmasi, pesan_info, pesan_sukses, rupiah, sel,
    tanya_bulat, tanya_desimal, tanya_teks,
)


class TransaksiMenu(Menu):
    def __init__(self, service):
        super().__init__("Transaksi")
        self._service = service

    def opsi(self):
        return [
            ("1", "Setor sampah"),
            ("2", "Tarik saldo"),
            ("3", "Riwayat transaksi nasabah"),
            ("4", "Ubah catatan transaksi"),
            ("5", "Batalkan transaksi"),
        ]

    def proses(self, pilihan):
        aksi = {
            "1": self._setor,
            "2": self._tarik,
            "3": self._riwayat,
            "4": self._ubah_catatan,
            "5": self._batalkan,
        }
        aksi[pilihan]()

    # ---------- aksi ----------
    def _setor(self):
        if not self._tampilkan_nasabah():
            return
        id_nasabah = tanya_bulat("ID nasabah")
        nasabah = self._service.cari_nasabah(id_nasabah)

        daftar_sampah = self._service.daftar_sampah()
        if not daftar_sampah:
            pesan_info("Belum ada jenis sampah. Tambahkan dulu di menu Jenis Sampah.")
            return
        tabel = buat_tabel("Jenis Sampah", ["ID>", "Nama", "Harga/kg>", "Keterangan"])
        for s in daftar_sampah:
            tabel.add_row(str(s.id), sel(s.nama), rupiah(s.harga_per_kg), sel(s.keterangan()))
        console.print(tabel)

        id_sampah = tanya_bulat("ID jenis sampah")
        berat = tanya_desimal("Berat (kg)")
        sampah, jumlah = self._service.hitung_setoran(id_sampah, berat)
        console.print(f"{sel(nasabah.nama)} menyetor {sel(sampah.nama)} {berat:g} kg = [bold]{rupiah(jumlah)}[/]")
        if not konfirmasi("Simpan setoran?", default=True):
            pesan_info("Setoran dibatalkan.")
            return
        catatan = tanya_teks("Catatan (boleh kosong)", default="")
        setor, nasabah = self._service.setor(nasabah.id, sampah.id, berat, catatan)
        pesan_sukses(f"{setor.keterangan()} = {rupiah(setor.jumlah)}. Saldo {nasabah.nama}: {rupiah(nasabah.saldo)}")

    def _tarik(self):
        if not self._tampilkan_nasabah():
            return
        nasabah = self._service.cari_nasabah(tanya_bulat("ID nasabah"))
        console.print(f"Saldo {sel(nasabah.nama)}: [bold]{rupiah(nasabah.saldo)}[/]")
        jumlah = tanya_bulat("Jumlah penarikan (Rp)")
        self._service.periksa_tarik(nasabah.id, jumlah)  # saldo kurang langsung ditolak
        if not konfirmasi(f"Tarik {rupiah(jumlah)}?", default=True):
            pesan_info("Penarikan dibatalkan.")
            return
        catatan = tanya_teks("Catatan (boleh kosong)", default="")
        tarik, nasabah = self._service.tarik(nasabah.id, jumlah, catatan)
        pesan_sukses(f"Tarik {rupiah(tarik.jumlah)}. Saldo {nasabah.nama}: {rupiah(nasabah.saldo)}")

    def _riwayat(self):
        if not self._tampilkan_nasabah():
            return
        nasabah, daftar = self._service.riwayat(tanya_bulat("ID nasabah"))
        if not daftar:
            pesan_info(f"{nasabah.nama} belum punya transaksi.")
            return
        console.print(self._tabel_riwayat(daftar, f"Riwayat {nasabah.kode} {nasabah.nama}"))
        console.print(f"Saldo sekarang: [bold]{rupiah(nasabah.saldo)}[/]")

    def _ubah_catatan(self):
        transaksi = self._service.cari(tanya_bulat("ID transaksi"))
        console.print(self._tabel_riwayat([transaksi], "Transaksi"))
        pesan_info("Hanya catatan yang bisa diubah. Jumlah dan berat tetap, demi keamanan data keuangan.")
        console.print(f"Catatan sekarang: {sel(transaksi.catatan or '-')}")
        # Tanpa default: Enter kosong benar-benar menghapus catatan.
        catatan = tanya_teks("Catatan baru (Enter kosong = hapus catatan)", default="")
        self._service.ubah_catatan(transaksi.id, catatan)
        pesan_sukses(f"Catatan transaksi {transaksi.id} diperbarui")

    def _batalkan(self):
        transaksi = self._service.cari(tanya_bulat("ID transaksi"))
        console.print(self._tabel_riwayat([transaksi], "Transaksi"))
        self._service.periksa_batal(transaksi.id)  # sudah batal / saldo kurang langsung ditolak
        arah = "mengurangi" if transaksi.perubahan_saldo() > 0 else "menambah"
        pesan_info(f"Pembatalan akan {arah} saldo sebesar {rupiah(transaksi.jumlah)}. "
                   "Transaksi tetap tercatat dengan status batal.")
        if not konfirmasi("Yakin membatalkan transaksi ini?"):
            pesan_info("Tidak jadi dibatalkan.")
            return
        transaksi, nasabah = self._service.batalkan(transaksi.id)
        pesan_sukses(f"Transaksi {transaksi.id} dibatalkan. Saldo {nasabah.nama}: {rupiah(nasabah.saldo)}")

    # ---------- bantuan ----------
    def _tampilkan_nasabah(self):
        daftar = self._service.daftar_nasabah()
        if not daftar:
            pesan_info("Belum ada nasabah. Tambahkan dulu di menu Nasabah.")
            return False
        tabel = buat_tabel("Nasabah", ["ID>", "Kode", "Nama", "Saldo>"])
        for n in daftar:
            tabel.add_row(str(n.id), n.kode, sel(n.nama), rupiah(n.saldo))
        console.print(tabel)
        return True

    @staticmethod
    def _tabel_riwayat(daftar, judul):
        tabel = buat_tabel(judul, ["ID>", "Tanggal", "Keterangan", "Masuk>", "Keluar>", "Status", "Catatan"])
        for t in daftar:
            # perubahan_saldo() milik Setor positif, milik Tarik negatif (polymorphism)
            masuk = rupiah(t.jumlah) if t.perubahan_saldo() > 0 else ""
            keluar = rupiah(t.jumlah) if t.perubahan_saldo() < 0 else ""
            status = "aktif" if t.aktif else "[red]batal[/]"
            tabel.add_row(str(t.id), t.tanggal, sel(t.keterangan()), masuk, keluar, status, sel(t.catatan or ""))
        return tabel
