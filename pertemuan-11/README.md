# Sistem Manajemen Data Mahasiswa (CRUD Andal & Tervalidasi)
**Challenge Pertemuan 12 - Pemrograman Visual (Desktop) - Megatama Setiaji (312410356)**

Aplikasi desktop pengelolaan data mahasiswa berbasis **Python**, **PySide6**, dan **SQLite**. Aplikasi ini dirancang untuk mengimplementasikan validasi input multi-lapis, pencegahan duplikasi data, *live search* dengan *debouncing*, kombinasi a*multi-filter*, serta keandalan transaksi database menggunakan mekanisme `COMMIT` dan `ROLLBACK`.

---

## 📸 Tampilan Antarmuka & Hasil Pengujian

Seluruh tangkapan layar berikut merepresentasikan skenario pengujian aplikasi pada **Mode Gelap** dan **Mode Terang**:

### 1. Tampilan Utama & Daftar Data Mahasiswa (Mode Gelap)
![Tampilan Utama Mode Gelap](images/1.png)

### 2. Pencarian Real-Time / Live Search (Mode Terang)
![Pencarian Real-Time](images/2.png)

### 3. Validasi Input & Penanganan Kesalahan
![Validasi Format NIM](images/3.png)

### 4. Penambahan Data Baru (Create)
![Simpan Data Baru](images/4.png)

### 5. Pembaruan Data Terpilih (Update)
![Ubah Data Mahasiswa](images/5.png)

### 6. Riwayat Log Aktivitas & Transaksi Database
![Log Aktivitas dan Transaksi](images/6.png)

---

## 📁 Struktur Proyek

```text
pertemuan-11/
├── db/
│   └── akademik.db       # File database SQLite lokal
├── images/
│   ├── 1.png             # Screenshot tampilan utama (Mode Gelap)
│   ├── 2.png             # Screenshot live search (Mode Terang)
│   ├── 3.png             # Screenshot validasi input
│   ├── 4.png             # Screenshot simpan data baru
│   ├── 5.png             # Screenshot ubah data
│   ├── 6.png             # Screenshot dialog log transaksi
│   └── logo.png          # Logo aplikasi
├── database.py           # Modul koneksi SQLite, skema tabel, query & transaksi rollback
├── main.py               # Antarmuka desktop PySide6, validasi, search & filter
└── README.md             # Dokumentasi proyek
```

---

## 📋 Prasyarat Sistem
Sebelum menjalankan aplikasi, pastikan perangkat Anda telah terpasang:
* **Python 3.10+**
* Koneksi internet (hanya saat pertama kali menginstal library `PySide6`)

---

## 🚀 Cara Menjalankan Aplikasi

Ikuti langkah-langkah berikut untuk menjalankan aplikasi di dalam *Virtual Environment* agar dependensi proyek tetap terisolasi:

### 1. Buka Terminal & Masuk ke Folder Proyek
Arahkan terminal ke direktori yang berisi file `main.py` dan `database.py`:
```bash
cd "path/ke/folder/pertemuan-11"
```

### 2. Buat Virtual Environment
* **Windows:**
  ```cmd
  python -m venv pvd
  ```
* **Linux / macOS:**
  ```bash
  python3 -m venv pvd
  ```

### 3. Aktifkan Virtual Environment
* **Windows (Command Prompt / CMD):**
  ```cmd
  .\pvd\Scripts\activate.bat
  ```
* **Windows (PowerShell):**
  ```powershell
  .\pvd\Scripts\Activate.ps1
  ```
  *(Catatan: Jika muncul error `UnauthorizedAccess` pada PowerShell Windows, jalankan `Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process` terlebih dahulu, lalu ulangi perintah aktivasi di atas).*
* **Linux / macOS:**
  ```bash
  source pvd/bin/activate
  ```
> **Ciri Virtual Environment Aktif:** Muncul tanda `(pvd)` di awal baris prompt terminal.

### 4. Instal Library PySide6
Dengan *virtual environment* aktif, instal pustaka **PySide6**:
```bash
pip install PySide6
```

### 5. Jalankan Aplikasi
Jalankan file utama aplikasi:
```bash
python main.py
```

---

## 🛠️ Fitur Utama Aplikasi

1. **Sanitization & Validasi Multi-Lapis:**
   * Membersihkan spasi berlebih (`strip()`) dan menyeragamkan penulisan nama menjadi *Title Case*.
   * Memastikan seluruh kolom wajib diisi (tidak boleh kosong).
   * Memvalidasi format **NIM** harus tepat **9 digit angka** menggunakan *Regular Expression* (`re.fullmatch`).
   * Memvalidasi aturan bisnis **Nilai Akhir** pada rentang `0` hingga `100`.
2. **Pencegahan Duplikasi Data:**
   * Pengecekan NIM sebelum proses simpan/ubah yang diperkuat dengan *constraint* `UNIQUE` pada kolom `nim` di tabel SQLite.
3. **Live Search dengan Debouncing (`QTimer`):**
   * Pencarian *real-time* multi-kolom (**NIM**, **Nama Lengkap**, **Program Studi**) dengan jeda `300 ms` setelah pengguna berhenti mengetik.
4. **Kombinasi Multi-Filter & Reset:**
   * Penyaringan data berdasarkan **Program Studi**, **Status Mahasiswa** (*Aktif*, *Cuti*, *Lulus*), dan **Rentang Nilai (Min–Max)** yang dapat dijalankan bersamaan dengan kata kunci pencarian, dilengkapi tombol **Reset Filter**.
5. **Keandalan Transaksi (`ROLLBACK`) & Error Handling:**
   * Seluruh operasi `INSERT`, `UPDATE`, dan `DELETE` berjalan dalam blok transaksi eksplisit (`BEGIN` → `COMMIT`) dengan `ROLLBACK` otomatis apabila terjadi kesalahan agar data tetap konsisten dan aplikasi tidak *crash*.
6. **Log Aktivitas & Tema Dinamis:**
   * Dilengkapi jendela **Lihat Log** untuk memantau riwayat *query* serta transaksi database, serta tombol pergantian tema **Mode Gelap** dan **Mode Terang**.

---
*Aplikasi dibuat oleh AjiThomthom • S1 Teknik Informatika — Universitas Pelita Bangsa*