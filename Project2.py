
from datetime import datetime, timedelta
import locale
import json
import tkinter as tk
locale.setlocale(locale.LC_TIME, 'id_ID.UTF-8')

# data = json.load()
hari_ini = datetime.now()

def header():
    print("—"*50)
    print(f"""
    PROGRAM PENGINGAT DAN PENJADWALAN KEGIATAN
    Hari/Tanggal: {hari_ini.strftime("%A, %d/%m/%Y")}
    Waktu       : {hari_ini.strftime("%H:%M:%S")}
    """)
    print("—"*50)

def coming_up_activities():
    print("Kegiatan yang akan datang:")
    for kegiatan in data:
        waktu_kegiatan = datetime.strptime(kegiatan['waktu'], "%Y-%m-%d %H:%M:%S")
        if waktu_kegiatan > hari_ini:
            print(f"- {kegiatan['nama']} pada {waktu_kegiatan.strftime('%A, %d/%m/%Y %H:%M:%S')}")

def main_body():
    print("1. Tambah Kegiatan")
    print("2. Lihat Kegiatan")
    print("3. Hapus Kegiatan")
    print("4. Keluar")
