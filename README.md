# Bank Sampah Sejahtera

Aplikasi pencatatan bank sampah berbasis terminal (TUI) untuk tugas UAS Pemrograman Berorientasi Objek. Dibuat dengan Python, database SQLite, dan library Rich untuk tampilan tabel dan panel di terminal.

Proyek ini adalah pengembangan dari proyek UTS kelompok kami, [bank-sampah-exception](https://github.com/Ramadeva1101/bank-sampah-exception). Aturan harga sampah diambil dari proyek tersebut, sedangkan struktur kodenya kami bangun ulang dengan pemisahan layer dan penyimpanan di database.

## Anggota Kelompok

| No | Nama | NIM |
|---|---|---|
| 1 | Rama | 2501010025 |
| 2 | Ken | 2501010034 |
| 3 | Gaga | 2501010013 |

## Daftar Isi

1. [Deskripsi dan Studi Kasus](#deskripsi-dan-studi-kasus)
2. [Proses Bisnis](#proses-bisnis)
3. [Rancangan Class](#rancangan-class)
4. [Struktur Basis Data](#struktur-basis-data)
5. [Fitur dan Tangkapan Layar](#fitur-dan-tangkapan-layar)
6. [Pembagian Tugas](#pembagian-tugas)
7. [Instalasi dan Cara Menjalankan](#instalasi-dan-cara-menjalankan)

## Deskripsi dan Studi Kasus

Bank sampah adalah tempat warga menabung dengan cara menyetorkan sampah yang sudah dipilah. Petugas menimbang sampah, menghitung nilainya dalam rupiah, lalu menambahkannya ke saldo tabungan nasabah. Saldo itu nantinya bisa ditarik dalam bentuk uang.

Masalahnya, setiap jenis sampah punya aturan harga yang berbeda. Sampah organik yang basah hanya dihargai 80%, botol plastik mendapat bonus 10% kalau beratnya mencapai batas tertentu, sedangkan logam dihargai normal. Kalau dicatat manual di buku, perhitungan ini mudah salah dan riwayat saldo sulit ditelusuri.

Aplikasi ini membantu petugas bank sampah untuk:

- mengelola daftar jenis sampah beserta harga per kg dan aturannya,
- mendaftarkan nasabah dan mencari data nasabah,
- mencatat setoran sampah dan penarikan saldo, dengan nilai rupiah dihitung otomatis,
- membatalkan transaksi yang salah input tanpa menghapus riwayatnya,
- melihat laporan rekap setoran per jenis sampah dan saldo seluruh nasabah.

## Proses Bisnis

```mermaid
flowchart LR
    A[Nasabah datang<br>membawa sampah] --> B[Petugas memilih<br>nasabah dan jenis sampah]
    B --> C[Petugas menimbang<br>dan memasukkan berat]
    C --> D[Aplikasi menghitung<br>nilai setoran]
    D --> E{Petugas<br>konfirmasi?}
    E -- Ya --> F[Setoran dicatat dan<br>saldo nasabah bertambah]
    E -- Tidak --> G[Setoran dibatalkan]
    F --> H[Nasabah menarik saldo]
    H --> I{Saldo<br>cukup?}
    I -- Ya --> J[Penarikan dicatat dan<br>saldo berkurang]
    I -- Tidak --> K[Penarikan ditolak]
```

1. **Setor sampah.** Petugas memilih nasabah, memilih jenis sampah, lalu memasukkan berat. Aplikasi langsung menampilkan nilai setoran. Setelah petugas mengonfirmasi, setoran dicatat dan saldo nasabah bertambah.
2. **Tarik saldo.** Petugas memasukkan jumlah penarikan. Jika saldo tidak cukup, aplikasi langsung menolak sebelum ada data yang disimpan.
3. **Batalkan transaksi.** Transaksi yang salah tidak dihapus, melainkan diberi status `batal` dan saldo dikembalikan seperti semula. Setoran yang saldonya sudah terlanjur ditarik tidak bisa dibatalkan.
4. **Laporan.** Hanya transaksi berstatus `aktif` yang dihitung dalam laporan.

Pencatatan transaksi dan perubahan saldo selalu disimpan bersamaan dalam satu transaksi database. Jika salah satunya gagal, keduanya dibatalkan (rollback), sehingga saldo tidak pernah berbeda dengan riwayat transaksinya.

### Aturan harga sampah

| Kategori | Aturan | Contoh |
|---|---|---|
| Organik | Harga penuh jika kering, 80% jika basah | Sayur basah 3 kg × Rp1.000 × 80% = Rp2.400 |
| Plastik | Bonus 10% jika berat mencapai batas bonus | Botol 6 kg × Rp3.000 × 110% = Rp19.800 |
| Logam | Berat × harga per kg | Besi 2,5 kg × Rp4.000 = Rp10.000 |

## Rancangan Class

### Arsitektur

Kode dibagi menjadi empat layer. Setiap layer hanya memanggil layer di bawahnya.

```mermaid
flowchart LR
    UI["UI / Menu<br>(ui/)"] --> S["Service<br>(services/)"]
    S --> R["Repository<br>(repositories/)"]
    S --> M["Model<br>(models/)"]
    R --> DB[("SQLite<br>data/banksampah.db")]
```

| Layer | Tugas |
|---|---|
| **UI** | Menampilkan menu dan tabel, membaca input petugas. Tidak berisi aturan bisnis maupun SQL. |
| **Service** | Menjalankan aturan bisnis, misalnya nama sampah tidak boleh ganda atau saldo harus cukup. Mengatur transaksi database dengan `with conn:`. |
| **Repository** | Satu-satunya tempat yang berisi query SQL. Semua query memakai parameter `?`. |
| **Model** | Objek data beserta validasi dan perhitungannya, misalnya `hitung_nilai()`. |

### Diagram class model

```mermaid
classDiagram
    class Sampah {
        <<abstract>>
        #_id
        #_nama
        -__harga_per_kg
        +kategori()*
        +keterangan()*
        +hitung_nilai(berat)*
    }
    class SampahOrganik {
        -__basah
        +hitung_nilai(berat)
    }
    class SampahPlastik {
        -__berat_bonus
        +hitung_nilai(berat)
    }
    class SampahLogam {
        -__jenis_logam
        +hitung_nilai(berat)
    }
    class Nasabah {
        #_id
        #_nama
        -__no_hp
        -__saldo
        +kode
        +saldo
        +validasi_hp(no_hp)$
    }
    class Transaksi {
        <<abstract>>
        #_id
        #_nasabah_id
        -__jumlah
        -__status
        +jenis()*
        +perubahan_saldo()*
        +keterangan()*
        +pastikan_bisa_dibatalkan()
    }
    class Setor {
        #_sampah_id
        #_berat
        +perubahan_saldo()
    }
    class Tarik {
        +perubahan_saldo()
    }
    Sampah <|-- SampahOrganik
    Sampah <|-- SampahPlastik
    Sampah <|-- SampahLogam
    Transaksi <|-- Setor
    Transaksi <|-- Tarik
    Nasabah "1" -- "0..*" Transaksi : memiliki
    Setor "0..*" -- "1" Sampah : jenis sampah
```

Keterangan: `+` publik, `#` protected (`_nama`), `-` private (`__nama`), `*` method abstrak, `$` static method.

### Diagram class repository, menu, dan exception

```mermaid
classDiagram
    class BaseRepository {
        <<abstract>>
        #_conn
        +tambah(obj)*
        +cari(id_data)*
        +semua()*
        #_ke_objek(baris)*
        #_jalankan(sql, parameter)
    }
    class CrudRepository {
        <<abstract>>
        +ubah(obj)*
        +hapus(id_data)*
    }
    class Menu {
        <<abstract>>
        #_judul
        +opsi()*
        +proses(pilihan)*
        +jalankan()
    }
    BaseRepository <|-- CrudRepository
    CrudRepository <|-- SampahRepository
    CrudRepository <|-- NasabahRepository
    CrudRepository <|-- TransaksiRepository
    Menu <|-- MenuUtama
    Menu <|-- SampahMenu
    Menu <|-- NasabahMenu
    Menu <|-- TransaksiMenu
    Menu <|-- LaporanMenu
    BankSampahError <|-- DataTidakValidError
    BankSampahError <|-- DataTidakDitemukanError
    BankSampahError <|-- DataMasihDipakaiError
    BankSampahError <|-- PenyimpananError
    BankSampahError <|-- SampahSudahTerdaftarError
    BankSampahError <|-- NasabahSudahTerdaftarError
    BankSampahError <|-- SaldoTidakCukupError
```

### Daftar class

| Class | File | Tanggung jawab |
|---|---|---|
| `Sampah` (abstrak) | `models/sampah.py` | Data jenis sampah: nama dan harga per kg. Mewajibkan subclass membuat `hitung_nilai()`. |
| `SampahOrganik`, `SampahPlastik`, `SampahLogam` | `models/sampah.py` | Aturan harga masing-masing kategori (override `hitung_nilai()`). |
| `Nasabah` | `models/nasabah.py` | Data nasabah. No HP divalidasi (angka, diawali 08, 10–13 digit). Saldo hanya bisa dibaca dari luar class. |
| `Transaksi` (abstrak) | `models/transaksi.py` | Data transaksi, status, dan catatan. Mewajibkan subclass menentukan arah perubahan saldo. |
| `Setor`, `Tarik` | `models/transaksi.py` | Setor menambah saldo, Tarik mengurangi saldo (override `perubahan_saldo()`). |
| `BaseRepository` (abstrak) | `repositories/base.py` | Kontrak tambah, cari, semua. Mengubah error `sqlite3` menjadi `PenyimpananError`. |
| `CrudRepository` (abstrak) | `repositories/base.py` | Menambah kontrak ubah dan hapus. |
| `SampahRepository`, `NasabahRepository`, `TransaksiRepository` | `repositories/` | Query SQL untuk masing-masing tabel. |
| `LaporanRepository` | `repositories/laporan_repo.py` | Query rekap dengan `JOIN` dan `GROUP BY`. |
| `SampahService`, `NasabahService`, `TransaksiService`, `LaporanService` | `services/` | Aturan bisnis dan transaksi database. |
| `Menu` (abstrak) | `ui/menu_base.py` | Pola menu berulang: tampil, pilih, proses, sampai memilih 0. Menangkap semua `BankSampahError`. |
| `MenuUtama`, `SampahMenu`, `NasabahMenu`, `TransaksiMenu`, `LaporanMenu` | `ui/` | Isi masing-masing menu. |

### Penerapan konsep OOP

| Konsep | Penerapan |
|---|---|
| **Class dan objek** | 32 class (termasuk 8 class exception) yang dipisah per layer. |
| **Encapsulation** | Atribut protected (`_nama`) dan private (`__saldo`, `__harga_per_kg`, `__no_hp`) diakses lewat `@property`. Setter melakukan validasi, misalnya harga harus lebih dari 0. Saldo tidak punya setter, sehingga hanya bisa berubah lewat transaksi. |
| **Inheritance** | `SampahOrganik/Plastik/Logam` mewarisi `Sampah`; `Setor/Tarik` mewarisi `Transaksi`; repository mewarisi `CrudRepository`; menu mewarisi `Menu`; semua exception mewarisi `BankSampahError`. |
| **Polymorphism** | `hitung_nilai()` dan `perubahan_saldo()` di-override setiap subclass. Service cukup memanggil `sampah.hitung_nilai(berat)` tanpa memeriksa jenisnya. `MenuUtama` meng-override label pilihan 0 menjadi "Keluar". |
| **Abstraction** | `Sampah`, `Transaksi`, `BaseRepository`, `CrudRepository`, dan `Menu` mewarisi `ABC` dan memakai `@abstractmethod`. |

## Struktur Basis Data

Database SQLite tersimpan di `data/banksampah.db`. Foreign key diaktifkan dengan `PRAGMA foreign_keys = ON`.

```mermaid
erDiagram
    NASABAH ||--o{ TRANSAKSI : memiliki
    JENIS_SAMPAH |o--o{ TRANSAKSI : disetor
    NASABAH {
        INTEGER id PK
        TEXT nama
        TEXT no_hp UK
        INTEGER saldo
    }
    JENIS_SAMPAH {
        INTEGER id PK
        TEXT nama UK
        TEXT kategori
        INTEGER harga_per_kg
        INTEGER basah
        REAL berat_bonus
        TEXT jenis_logam
    }
    TRANSAKSI {
        INTEGER id PK
        INTEGER nasabah_id FK
        INTEGER sampah_id FK
        TEXT jenis
        REAL berat
        INTEGER jumlah
        TEXT tanggal
        TEXT catatan
        TEXT status
        TEXT dibatalkan_pada
    }
```

### Tabel `jenis_sampah`

| Kolom | Tipe | Keterangan |
|---|---|---|
| `id` | INTEGER | Primary key, auto increment |
| `nama` | TEXT | Wajib, unik |
| `kategori` | TEXT | `organik`, `plastik`, atau `logam` |
| `harga_per_kg` | INTEGER | Rupiah, harus lebih dari 0 |
| `basah` | INTEGER | Khusus organik: 1 basah, 0 kering |
| `berat_bonus` | REAL | Khusus plastik: batas berat untuk bonus 10% |
| `jenis_logam` | TEXT | Khusus logam: misalnya Aluminium, Besi |

`CHECK` memastikan hanya kolom milik kategorinya yang terisi. Contohnya, sampah plastik wajib punya `berat_bonus`, sedangkan `basah` dan `jenis_logam` harus kosong.

### Tabel `nasabah`

| Kolom | Tipe | Keterangan |
|---|---|---|
| `id` | INTEGER | Primary key, auto increment |
| `nama` | TEXT | Wajib |
| `no_hp` | TEXT | Wajib, unik, 10–13 digit |
| `saldo` | INTEGER | Rupiah, default 0, tidak boleh negatif |

### Tabel `transaksi`

| Kolom | Tipe | Keterangan |
|---|---|---|
| `id` | INTEGER | Primary key, auto increment |
| `nasabah_id` | INTEGER | Foreign key ke `nasabah(id)`, `ON DELETE RESTRICT` |
| `sampah_id` | INTEGER | Foreign key ke `jenis_sampah(id)`, hanya diisi untuk setor |
| `jenis` | TEXT | `setor` atau `tarik` |
| `berat` | REAL | Kg, hanya diisi untuk setor |
| `jumlah` | INTEGER | Nilai rupiah, harus lebih dari 0 |
| `tanggal` | TEXT | Waktu transaksi |
| `catatan` | TEXT | Opsional, maksimal 200 karakter |
| `status` | TEXT | `aktif` atau `batal` |
| `dibatalkan_pada` | TEXT | Waktu pembatalan, wajib diisi jika status `batal` |

Relasi:

- Satu nasabah memiliki banyak transaksi (1 : N).
- Satu jenis sampah bisa muncul di banyak setoran (1 : N). Transaksi tarik tidak punya jenis sampah.
- `ON DELETE RESTRICT` membuat nasabah atau jenis sampah yang sudah punya transaksi tidak bisa dihapus. Aplikasi menampilkan pesan `DataMasihDipakaiError`.

Rupiah disimpan sebagai `INTEGER` agar tidak ada selisih pembulatan desimal.

## Fitur dan Tangkapan Layar

### Menu utama

Aplikasi berjalan dalam perulangan menu. Pilihan `0` di submenu kembali ke menu utama, dan `0` di menu utama menutup aplikasi.

![Menu utama](docs/screenshot/01-menu-utama.png)

### 1. Jenis Sampah

Tambah, lihat, ubah, dan hapus jenis sampah. Nama sampah tidak boleh sama (tanpa membedakan huruf besar dan kecil).

![Daftar jenis sampah](docs/screenshot/02-jenis-sampah.png)

### 2. Nasabah

Tambah, lihat, cari berdasarkan nama, ubah, dan hapus nasabah. Setiap nasabah mendapat kode `NSB001`, `NSB002`, dan seterusnya.

![Tambah nasabah](docs/screenshot/03-tambah-nasabah.png)

![Daftar nasabah](docs/screenshot/04-daftar-nasabah.png)

### 3. Transaksi

Setor sampah, tarik saldo, riwayat transaksi per nasabah, ubah catatan transaksi, dan pembatalan transaksi.

Setor sampah: nilai rupiah dihitung otomatis dan ditampilkan sebelum petugas mengonfirmasi.

![Setor sampah](docs/screenshot/05-setor-sampah.png)

Penarikan yang melebihi saldo langsung ditolak dengan `SaldoTidakCukupError`.

![Penarikan ditolak](docs/screenshot/06-tarik-ditolak.png)

![Riwayat transaksi](docs/screenshot/07-riwayat.png)

### 4. Laporan

Rekap setoran per jenis sampah beserta persentasenya, serta saldo seluruh nasabah dan ringkasan total.

![Rekap setoran](docs/screenshot/08-rekap-setoran.png)

![Saldo nasabah](docs/screenshot/09-saldo-nasabah.png)

### Penanganan kesalahan

Semua kesalahan yang bisa diperkirakan memakai custom exception turunan `BankSampahError`. Exception ini ditangkap di `Menu.jalankan()`, ditampilkan sebagai panel "Gagal", lalu menu muncul kembali tanpa aplikasi berhenti.

| Exception | Kapan muncul |
|---|---|
| `DataTidakValidError` | Input tidak sesuai aturan, misalnya berat 0 atau no HP bukan angka |
| `DataTidakDitemukanError` | ID yang dimasukkan tidak ada |
| `DataMasihDipakaiError` | Menghapus data yang sudah punya transaksi |
| `PenyimpananError` | Database gagal dibaca atau ditulis |
| `SampahSudahTerdaftarError` | Nama jenis sampah sudah dipakai |
| `NasabahSudahTerdaftarError` | No HP sudah dipakai nasabah lain |
| `SaldoTidakCukupError` | Penarikan atau pembatalan setoran melebihi saldo |

## Pembagian Tugas

| Anggota | Tugas | Branch |
|---|---|---|
| **Rama** | Struktur proyek, koneksi dan skema database, exception dasar, `BaseRepository` dan `CrudRepository`, class `Menu` dan menu utama, tampilan terminal | `fondasi` |
| | Fitur transaksi: model `Transaksi`, `Setor`, `Tarik`, `TransaksiRepository`, `TransaksiService`, menu transaksi, `SaldoTidakCukupError` | `fitur/transaksi` |
| **Ken** | Fitur jenis sampah: model `Sampah` dan subclass-nya, `SampahRepository`, `SampahService`, menu jenis sampah, `SampahSudahTerdaftarError` | `fitur/sampah` |
| | Data contoh untuk demo (`seed.py`) | `fitur/seed` |
| **Gaga** | Fitur nasabah: model `Nasabah`, `NasabahRepository`, `NasabahService`, menu nasabah, `NasabahSudahTerdaftarError` | `fitur/nasabah` |
| | Fitur laporan: `LaporanRepository`, `LaporanService`, menu laporan | `fitur/laporan` |

Setiap anggota juga menulis unit test untuk fiturnya masing-masing. Setiap branch digabung ke `main` lewat pull request.

Urutan pengerjaan:

1. `fondasi`
2. `fitur/sampah` dan `fitur/nasabah`, dikerjakan bersamaan
3. `fitur/transaksi`, karena membutuhkan data sampah dan nasabah
4. `fitur/laporan` dan `fitur/seed`

## Instalasi dan Cara Menjalankan

Kebutuhan: Python 3.10 atau lebih baru.

```bash
git clone https://github.com/Ramadeva1101/BANK_SAMPAH_PBO.git
cd BANK_SAMPAH_PBO

python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # macOS / Linux

pip install -r requirements.txt
```

Mengisi data contoh (opsional, cukup sekali):

```bash
python -m banksampah.seed
```

Menjalankan aplikasi:

```bash
python -m banksampah
```

Menjalankan unit test (107 test):

```bash
python -m unittest -v
```

Database dibuat otomatis di `data/banksampah.db` saat aplikasi pertama kali dijalankan. Untuk mengulang dari database kosong, tutup aplikasi lalu hapus file tersebut.

### Struktur folder

```
BANK_SAMPAH_PBO/
├── banksampah/
│   ├── __main__.py          # titik masuk aplikasi, menyusun semua menu
│   ├── database.py          # koneksi dan skema SQLite
│   ├── exceptions.py        # custom exception
│   ├── seed.py              # data contoh
│   ├── models/              # Sampah, Nasabah, Transaksi
│   ├── repositories/        # query SQL
│   ├── services/            # aturan bisnis
│   └── ui/                  # menu dan tampilan terminal
├── tests/                   # unit test
├── data/                    # file database (tidak di-commit)
├── docs/screenshot/         # tangkapan layar untuk README
└── requirements.txt
```
