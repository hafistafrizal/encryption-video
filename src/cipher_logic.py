"""
Logika enkripsi & dekripsi file memakai:
1) Vigenere (mod 256)
2) Transposisi kolom per blok

Tambahan: Menerima progress_callback(persen) untuk update status.
"""

import os
import io
import json
import hashlib
import tempfile
from typing import Optional, Callable # Import Callable

# ---------------------------
#   Fungsi helper (Tidak Berubah)
# ---------------------------

def buat_kunci_byte(password: str, minimal: int = 32) -> bytes:
# ... (Fungsi ini tetap sama)
# ... (Fungsi ini tetap sama)
    output = bytearray()
    counter = 0

    while len(output) < minimal:
        h = hashlib.sha256()
        h.update(password.encode('utf-8'))
        h.update(counter.to_bytes(4, 'big'))
        output.extend(h.digest())
        counter += 1

    return bytes(output[:minimal])


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


# ---------------------------------------------------------
#  Operasi Vigenère Chiper (operasi byte mod 256)
# ---------------------------------------------------------

def vig_enkripsi(path_masuk: str, path_keluar: str, password_vig: str, ukuran_chunk: int = 65536, progress_callback: Optional[Callable[[float], None]] = None):
    """
    Enkripsi Vigenère byte.
    Menambahkan progress_callback.
    """
    kunci = buat_kunci_byte(password_vig, minimal=64)
    panjang_kunci = len(kunci)
    
    total_size = os.path.getsize(path_masuk)
    processed_size = 0
    last_reported_percent = 0.0

    with open(path_masuk, 'rb') as fin, open(path_keluar, 'wb') as fout:
        posisi = 0
        while True:
            chunk = fin.read(ukuran_chunk)
            if not chunk:
                break

            # Operasi Enkripsi (tetap sama)
            hasil = bytearray(len(chunk))
            for j, b in enumerate(chunk):
                hasil[j] = (b + kunci[(posisi + j) % panjang_kunci]) & 0xFF

            fout.write(hasil)
            posisi += len(chunk)
            
            # Update Progress (Rate Limited)
            if progress_callback:
                processed_size += len(chunk)
                persen = (processed_size / total_size) * 100
                if persen - last_reported_percent >= 1.0 or processed_size >= total_size:
                    progress_callback(persen)
                    last_reported_percent = persen


def vig_dekripsi(path_masuk: str, path_keluar: str, password_vig: str, ukuran_chunk: int = 65536, progress_callback: Optional[Callable[[float], None]] = None):
    """
    Dekripsi Vigenère.
    Menambahkan progress_callback.
    """
    kunci = buat_kunci_byte(password_vig, minimal=64)
    panjang_kunci = len(kunci)
    
    total_size = os.path.getsize(path_masuk)
    processed_size = 0
    last_reported_percent = 0.0

    with open(path_masuk, 'rb') as fin, open(path_keluar, 'wb') as fout:
        posisi = 0
        while True:
            chunk = fin.read(ukuran_chunk)
            if not chunk:
                break

            # Operasi Dekripsi (tetap sama)
            hasil = bytearray(len(chunk))
            for j, b in enumerate(chunk):
                hasil[j] = (b - kunci[(posisi + j) % panjang_kunci]) & 0xFF

            fout.write(hasil)
            posisi += len(chunk)
            
            # Update Progress (Rate Limited)
            if progress_callback:
                processed_size += len(chunk)
                persen = (processed_size / total_size) * 100
                if persen - last_reported_percent >= 1.0 or processed_size >= total_size:
                    progress_callback(persen)
                    last_reported_percent = persen



# ---------------------------------------------------------
#   Operasi Transposisi Kolom
# ---------------------------------------------------------

def urutan_kolom_dari_kunci(kunci: str):
# ... (Fungsi ini tetap sama)
    pasangan = [(ch, idx) for idx, ch in enumerate(kunci)]
    pasangan_urut = sorted(pasangan, key=lambda x: (x[0], x[1]))
    return [idx for (_, idx) in pasangan_urut]


def transposisi_enkripsi(path_sementara: str, path_keluar: str, kunci_t: str, baris: int = 1024, progress_callback: Optional[Callable[[float], None]] = None):
    """
    Enkripsi transposisi kolom per blok.
    Menambahkan progress_callback.
    """
    kolom = len(kunci_t)
    if kolom <= 0:
        raise ValueError("Key transposisi tidak boleh kosong")

    urutan = urutan_kolom_dari_kunci(kunci_t)
    ukuran_blok = baris * kolom

    ukuran_asli = os.path.getsize(path_sementara)
    padding = (ukuran_blok - (ukuran_asli % ukuran_blok)) % ukuran_blok

    # Hitung total byte yang akan diproses (ukuran_asli + padding)
    total_to_process = ukuran_asli + padding 
    processed_size = 0
    last_reported_percent = 0.0

    # Header Logic (Tidak Berubah)
    header = {
        "magic": "VIGTRANS",
        "orig_size": ukuran_asli,
        "cols": kolom,
        "rows": baris,
        "padding_len": padding,
        "tkey_hash": sha256_hex(kunci_t.encode('utf-8'))
    }

    header_byte = json.dumps(header).encode('utf-8')
    HEADER_PAD = 4096

    with open(path_sementara, 'rb') as fin, open(path_keluar, 'wb') as fout:

        # simpan header
        fout.write(header_byte)
        fout.write(b' ' * (HEADER_PAD - len(header_byte)))
        
        while True:
            block = fin.read(ukuran_blok)
            if not block:
                break
                
            chunk_len = len(block)
            
            if chunk_len < ukuran_blok:
                block = block + b'\x00' * (ukuran_blok - chunk_len)

            # Operasi Transposisi (tetap sama)
            kolom_data = [bytearray(baris) for _ in range(kolom)]
            for r in range(baris):
                dasar = r * kolom
                for c in range(kolom):
                    kolom_data[c][r] = block[dasar + c]

            for idx in urutan:
                fout.write(kolom_data[idx])

            # Update Progress (Rate Limited)
            if progress_callback:
                processed_size += chunk_len # Hanya hitung byte asli yang dibaca
                persen = (processed_size / total_to_process) * 100
                if persen - last_reported_percent >= 1.0 or processed_size >= total_to_process:
                     progress_callback(persen)
                     last_reported_percent = persen


def transposisi_dekripsi(path_masuk: str, path_sementara: str, kunci_t: str, progress_callback: Optional[Callable[[float], None]] = None):
    """
    Dekripsi transposisi kolom.
    Menambahkan progress_callback.
    """
    kolom = len(kunci_t)
    urutan = urutan_kolom_dari_kunci(kunci_t)
    HEADER_PAD = 4096

    # Hitung total byte yang akan dibaca dari file terenkripsi
    # Ukuran file dikurangi header
    total_file_size = os.path.getsize(path_masuk)
    total_to_process = total_file_size - HEADER_PAD
    processed_size = 0
    last_reported_percent = 0.0
    
    with open(path_masuk, 'rb') as fin:
        # Baca Header (Logic Tetap Sama)
        header_raw = fin.read(HEADER_PAD)
        # ... (Validasi Header) ...
        if len(header_raw) < HEADER_PAD:
            raise ValueError("File input rusak atau terlalu kecil untuk header.")
            
        try:
            header_text = header_raw.rstrip(b' ').decode('utf-8')
            header = json.loads(header_text)
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise ValueError("File ini BUKAN file terenkripsi yang valid (Header rusak/tidak dikenali).")


        if header.get("magic") != "VIGTRANS":
            raise ValueError("File bukan format enkripsi ini (Magic number salah).")

        baris = int(header["rows"])
        kolom_header = int(header["cols"])
        padding = int(header["padding_len"])

        if kolom_header != kolom:
            raise ValueError("Panjang key transposisi tidak cocok dengan file.")

        ukuran_blok = baris * kolom

        with open(path_sementara, 'wb') as fout:

            while True:
                block = fin.read(ukuran_blok)
                if not block:
                    break
                
                chunk_len = len(block)
                if chunk_len < ukuran_blok and block:
                    block = block + b'\x00' * (ukuran_blok - chunk_len)

                # Operasi Dekripsi (Logic Tetap Sama)
                kolom_data = []
                for c in range(kolom):
                    mulai = c * baris
                    kolom_data.append(block[mulai:mulai + baris])

                kolom_asli = [None] * kolom
                for posisi_baru, posisi_asli in enumerate(urutan):
                    kolom_asli[posisi_asli] = kolom_data[posisi_baru]

                hasil = bytearray(ukuran_blok)
                for r in range(baris):
                    dasar = r * kolom
                    for c in range(kolom):
                        hasil[dasar + c] = kolom_asli[c][r]

                fout.write(hasil)
                
                # Update Progress (Rate Limited)
                if progress_callback:
                    processed_size += chunk_len
                    persen = (processed_size / total_to_process) * 100
                    if persen - last_reported_percent >= 1.0 or processed_size >= total_to_process:
                        progress_callback(persen)
                        last_reported_percent = persen


            # hapus padding di akhir (Logic Tetap Sama)
            if padding:
                fout.seek(0, io.SEEK_END)
                total = fout.tell()
                if total >= padding:
                    fout.truncate(total - padding)
                else:
                    pass


# ---------------------------------------------------------
#  Fungsi Utama (Digunakan oleh GUI)
# ---------------------------------------------------------

def enkripsi_file(input_file: str, output_file: str, password_vig: str, password_trans: str, baris: int = 1024, progress_callback: Optional[Callable[[float, str], None]] = None):
    """
    Enkripsi lengkap:
    1. Vigenere → file sementara
    2. Transposisi → file final
    Menambahkan progress_callback untuk GUI.
    """
    if not password_vig or not password_trans:
         raise ValueError("Password Vigenere dan Transposisi tidak boleh kosong.")
         
    with tempfile.NamedTemporaryFile(delete=False) as t:
        nama_temp = t.name

    try:
        # Callback untuk Vigenere
        def vig_cb(persen):
            if progress_callback:
                # Tahap 1 dari 2 (progres 0% hingga 50%)
                progress_callback(persen * 0.5, "Vigenere") 

        # Callback untuk Transposisi
        def trans_cb(persen):
            if progress_callback:
                # Tahap 2 dari 2 (progres 50% hingga 100%)
                progress_callback(50.0 + (persen * 0.5), "Transposisi")
                
        # 1. Vigenere Enkripsi (0% - 50%)
        vig_enkripsi(input_file, nama_temp, password_vig, progress_callback=vig_cb)
        
        # 2. Transposisi Enkripsi (50% - 100%)
        transposisi_enkripsi(nama_temp, output_file, password_trans, baris=baris, progress_callback=trans_cb)
        
        if progress_callback:
             progress_callback(100.0, "Selesai")

    finally:
        if os.path.exists(nama_temp):
            os.remove(nama_temp)


def dekripsi_file(input_file: str, output_file: str, password_vig: str, password_trans: str, progress_callback: Optional[Callable[[float, str], None]] = None):
    """
    Dekripsi lengkap:
    1. Transposisi → file sementara
    2. Vigenere → file final
    Menambahkan progress_callback untuk GUI.
    """
    if not password_vig or not password_trans:
         raise ValueError("Password Vigenere dan Transposisi tidak boleh kosong.")
         
    with tempfile.NamedTemporaryFile(delete=False) as t:
        nama_temp = t.name

    try:
        # Callback untuk Transposisi
        def trans_cb(persen):
            if progress_callback:
                # Tahap 1 dari 2 (progres 0% hingga 50%)
                progress_callback(persen * 0.5, "Transposisi") 

        # Callback untuk Vigenere
        def vig_cb(persen):
            if progress_callback:
                # Tahap 2 dari 2 (progres 50% hingga 100%)
                progress_callback(50.0 + (persen * 0.5), "Vigenere")
        
        # 1. Transposisi Dekripsi (0% - 50%)
        transposisi_dekripsi(input_file, nama_temp, password_trans, progress_callback=trans_cb)
        
        # 2. Vigenere Dekripsi (50% - 100%)
        vig_dekripsi(nama_temp, output_file, password_vig, progress_callback=vig_cb)
        
        if progress_callback:
             progress_callback(100.0, "Selesai")
             
    finally:
        if os.path.exists(nama_temp):
            os.remove(nama_temp)