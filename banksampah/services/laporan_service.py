"""Service laporan: mengolah hasil query menjadi data siap tampil."""


class LaporanService:
    def __init__(self, repo):
        self._repo = repo

    def rekap_setoran(self):
        """Setoran per jenis sampah, ditambah persentase terhadap total nilai setoran."""
        data = self._repo.setoran_per_jenis()
        total = sum(baris["total_nilai"] for baris in data)
        for baris in data:
            baris["persen"] = 0.0 if total == 0 else round(baris["total_nilai"] * 100 / total, 1)
        return data, total

    def saldo_nasabah(self):
        return self._repo.saldo_nasabah()

    def ringkasan(self):
        return self._repo.ringkasan()
