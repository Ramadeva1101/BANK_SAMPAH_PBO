"""Fungsi tampilan dan input bersama untuk semua menu.

Semua menu memakai fungsi di sini agar gaya tampilan seragam.
Teks dari pengguna di-escape agar karakter [ ] tidak dibaca sebagai markup Rich.
"""

from rich.console import Console
from rich.markup import escape
from rich.panel import Panel
from rich.prompt import Confirm, FloatPrompt, IntPrompt, Prompt
from rich.table import Table

console = Console()


# ---------- pesan ----------
def pesan_sukses(teks):
    console.print(f"[bold green]Berhasil:[/] {escape(str(teks))}")


def pesan_error(teks):
    console.print(Panel(escape(str(teks)), title="Gagal", border_style="red"))


def pesan_info(teks):
    console.print(f"[yellow]{escape(str(teks))}[/]")


# ---------- format ----------
def rupiah(nilai):
    """12500 -> 'Rp12.500'"""
    return "Rp" + f"{nilai:,}".replace(",", ".")


def buat_tabel(judul, kolom):
    """Membuat Table dengan kolom tertentu. Kolom berakhiran '>' rata kanan.

    Contoh: buat_tabel("Daftar", ["ID>", "Nama", "Saldo>"])
    """
    tabel = Table(title=judul, header_style="bold cyan")
    for nama in kolom:
        if nama.endswith(">"):
            tabel.add_column(nama[:-1], justify="right")
        else:
            tabel.add_column(nama)
    return tabel


def sel(nilai):
    """Mengubah nilai menjadi teks aman untuk sel tabel."""
    return escape(str(nilai))


# ---------- input ----------
def tanya_teks(label, default=None):
    if default is None:
        return Prompt.ask(label).strip()
    return Prompt.ask(label, default=str(default)).strip()


def tanya_pilihan(label, pilihan, default=None):
    return Prompt.ask(label, choices=list(pilihan), default=default)


def tanya_bulat(label, default=None):
    if default is None:
        return IntPrompt.ask(label)
    return IntPrompt.ask(label, default=default)


def tanya_desimal(label, default=None):
    if default is None:
        return FloatPrompt.ask(label)
    return FloatPrompt.ask(label, default=default)


def konfirmasi(label, default=False):
    return Confirm.ask(label, default=default)
