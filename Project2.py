from datetime import datetime, timedelta
import locale
import json
from pathlib import Path
# from data.daftar_kegiatan import (kegiatan, daftar_kegiatan)
import tkinter as tk
locale.setlocale(locale.LC_TIME, 'id_ID.UTF-8')

data = json.load(open("data/daftar_kegiatan.json", encoding="utf-8"))
hari_ini = datetime.now()

#header
def header():
    print("—"*50)
    print(f"""
    PROGRAM PENGINGAT DAN PENJADWALAN KEGIATAN
    Hari/Tanggal: {hari_ini.strftime("%A, %d/%m/%Y")}
    Waktu       : {hari_ini.strftime("%H:%M:%S")}
    """)
    print("—"*50)

#tampilkan daftar kegiatan yang akan datang pada hari ini
def coming_up_activities():
    print("Kegiatan yang akan datang:")
    for kegiatan in data:
        try:
            waktu_kegiatan = datetime.strptime(kegiatan['waktu'], "%d-%m-%Y %H:%M:%S")
        except ValueError:
            waktu_teks = kegiatan['waktu'].replace(".", ":")
            waktu_kegiatan = datetime.strptime(
                f"{hari_ini:%Y-%m-%d} {waktu_teks}",
                "%Y-%m-%d %H:%M"
            )
        if waktu_kegiatan > hari_ini:
            print(f"- {kegiatan['nama']} pada {waktu_kegiatan.strftime('%A, %d/%m/%Y %H:%M:%S')}")

def cekwaktu():
    for kegiatan in data:
        try:
            waktu_kegiatan = datetime.strptime(kegiatan['waktu'], "%d-%m-%Y %H:%M:%S")
        except ValueError:
            waktu_teks = kegiatan['waktu'].replace(".", ":")
#idfk
def kegiatan():
    print(f"""
    Nama Kegiatan: {kegiatan['nama']}
    Waktu Kegiatan: {kegiatan['waktu']}
    Lokasi Kegiatan: {kegiatan['lokasi']}
    """)

#menu maybe
def input():
    print("1. Tambah Kegiatan")
    print("2. Lihat Kegiatan")
    print("3. Hapus Kegiatan")
    print("4. Keluar")
