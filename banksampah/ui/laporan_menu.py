"""Menu Laporan: rekap setoran per jenis sampah dan saldo nasabah."""

from banksampah.ui.menu_base import Menu
from banksampah.ui.tampilan import buat_tabel, console, pesan_info, rupiah, sel


class LaporanMenu(Menu):
    def __init__(self, service):
        super().__init__("Laporan")
        self._service = service

    def opsi(self):
        return [
            ("1", "Rekap setoran per jenis sampah"),
            ("2", "Saldo nasabah dan ringkasan"),
        ]

    def proses(self, pilihan):
        aksi = {
            "1": self._rekap_setoran,
            "2": self._saldo_nasabah,
        }
        aksi[pilihan]()

    def _rekap_setoran(self):
        data, total = self._service.rekap_setoran()
        if not data:
            pesan_info("Belum ada jenis sampah.")
            return
        tabel = buat_tabel(
            "Rekap Setoran per Jenis Sampah",
            ["Jenis", "Kategori", "Jumlah Setor>", "Total Berat (kg)>", "Total Nilai>", "Persen>"],
        )
        for b in data:
            tabel.add_row(
                sel(b["nama"]), b["kategori"], str(b["jumlah_setor"]),
                f"{b['total_berat']:g}", rupiah(b["total_nilai"]), f"{b['persen']}%",
            )
        console.print(tabel)
        console.print(f"Total nilai setoran: [bold]{rupiah(total)}[/]")

    def _saldo_nasabah(self):
        data = self._service.saldo_nasabah()
        if not data:
            pesan_info("Belum ada nasabah.")
            return
        tabel = buat_tabel("Saldo Nasabah", ["ID>", "Nama", "No HP", "Saldo>"])
        for b in data:
            tabel.add_row(str(b["id"]), sel(b["nama"]), b["no_hp"], rupiah(b["saldo"]))
        console.print(tabel)

        r = self._service.ringkasan()
        console.print(
            f"Jumlah nasabah: [bold]{r['jumlah_nasabah']}[/]  |  "
            f"Total saldo: [bold]{rupiah(r['total_saldo'])}[/]  |  "
            f"Total setor: {rupiah(r['total_setor'])}  |  "
            f"Total tarik: {rupiah(r['total_tarik'])}"
        )
