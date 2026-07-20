# Endes Video - Aplikasi Enkripsi & Dekripsi Video

Endes Video adalah aplikasi berbasis GUI (Graphical User Interface) yang dirancang untuk mengenkripsi dan mendekripsi file video secara aman menggunakan kombinasi algoritma **Vigenère Cipher** dan **Transposition Cipher**.

Aplikasi ini dibangun menggunakan Python dan library **CustomTkinter** untuk memberikan tampilan modern, *dark mode*, serta pengalaman pengguna yang intuitif.

---

## 📂 Struktur Direktori

```text
Program Kriptografi/
│
├── src/                    # Source code utama aplikasi
│   ├── app_gui.py          # File utama (Main GUI & Application Logic)
│   ├── cipher_logic.py     # Modul yang berisi algoritma enkripsi & dekripsi
│   └── enk.ico             # Icon aplikasi
│
├── bin/                    # File program yang sudah di-compile
│   └── Endes Video.exe     # Aplikasi siap pakai (Executable untuk Windows)
│
├── build_config/           # (Opsional) File konfigurasi build (PyInstaller spec, icon)
└── README.md               # Dokumentasi program (file ini)
```

---

## 🚀 Cara Menjalankan Aplikasi

Anda dapat menjalankan program ini dengan **dua cara**: melalui Terminal (menjalankan *source code* Python) atau langsung membuka aplikasi executable (`.exe`).

### Opsi 1: Menjalankan melalui Terminal / Command Prompt (Source Code)

Gunakan cara ini jika Anda ingin melihat/mengubah kode sumber dan menjalankannya melalui *environment* Python.

1. **Pastikan Python terinstal:**
   Cek apakah Python sudah terinstal di sistem Anda dengan membuka terminal dan menjalankan:
   ```bash
   python --version
   ```

2. **Install dependensi (CustomTkinter):**
   Aplikasi ini memerlukan library `customtkinter`. Install melalui terminal dengan perintah:
   ```bash
   pip install customtkinter
   ```

3. **Jalankan Aplikasi:**
   Buka terminal, arahkan (cd) ke dalam folder `Program Kriptografi`, lalu jalankan file `app_gui.py` yang berada di dalam folder `src`:
   ```bash
   python src/app_gui.py
   ```
   *(Atau Anda bisa masuk ke folder `src` terlebih dahulu dengan `cd src` lalu jalankan `python app_gui.py`)*

### Opsi 2: Menjalankan Langsung via Executable `.exe` (Paling Mudah)

Gunakan cara ini jika Anda hanya ingin langsung memakai aplikasinya tanpa perlu instalasi Python atau *library* pendukung.

1. Buka folder **`bin/`** yang ada di dalam folder proyek ini.
2. Cari file bernama **`Endes Video.exe`**.
3. **Klik dua kali (Double-click)** file tersebut.
4. Aplikasi Endes Video akan langsung terbuka dan siap digunakan.

---

## 🛠 Prosedur / Panduan Penggunaan

1. Buka aplikasi **Endes Video**.
2. **Pilih Mode**: Pada bagian atas aplikasi, terdapat tab untuk memilih **Enkripsi** (mengunci video) atau **Dekripsi** (membuka video yang terkunci).
3. **Pilih File**:
   - Klik tombol **Browse**.
   - Pilih file video target Anda (mendukung `.mp4`, `.mkv`, `.avi`, dll).
4. **Masukkan Kunci (Key)**:
   - **Vigenère Key**: Kunci berbasis teks untuk enkripsi dasar.
   - **Transposition Key**: Kunci berbentuk teks/angka untuk enkripsi lapis kedua.
   *(Pastikan Anda mengingat kedua kunci ini karena akan dibutuhkan saat proses dekripsi)*
5. **Konfigurasi Tambahan (Khusus Enkripsi)**:
   - Anda bisa mengatur nilai **Block Rows** (Default: 1024). Pengaturan ini bersifat opsional (*advanced*).
6. **Eksekusi**:
   - Klik tombol **RUN ENCRYPTION** atau **RUN DECRYPTION** berwarna hijau/biru.
   - Tentukan lokasi penyimpanan file hasil (beserta namanya) lalu klik **Save**.
7. **Tunggu Prosesnya**:
   - Progress bar akan berjalan. Silakan tunggu hingga status menunjukkan 100% dan muncul pop-up pemberitahuan *"Done!"*.

---
*Dibuat dengan rapi dan terstruktur untuk Tugas Kriptografi.*
