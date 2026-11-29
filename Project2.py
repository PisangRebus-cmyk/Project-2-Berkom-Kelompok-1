from datetime import datetime, timedelta
import locale
import json
from pathlib import Path
# from data.daftar_kegiatan import (kegiatan, daftar_kegiatan)
import tkinter as tk
locale.setlocale(locale.LC_TIME, 'id_ID.UTF-8')

data_path = Path(__file__).resolve().parent / "data" / "daftar_kegiatan.json"
with data_path.open("r", encoding="utf-8") as file:
    data_kelas = json.load(file)
hari_ini = datetime.now() #waktu hari ini
Hari = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]

#uhhhh database? save file?
user_info = {

#header
def header():
    print("—"*50)
    print(f"""
    PROGRAM PENGINGAT DAN PENJADWALAN KEGIATAN
    Hai, {USER_INFO['nama']}
    Hari/Tanggal: {hari_ini.strftime("%A, %d/%m/%Y")}
    Waktu       : {hari_ini.strftime("%H:%M:%S")}
    """)
    print("—"*50)

#tampilkan daftar kegiatan yang akan datang pada hari ini
def coming_up_activities():
    print("Kegiatan yang akan datang:")
    pass



def cekwaktu():
    pass

#idfk
def kegiatan(): 
    pass

#menu maybe
def menu():
    try:
        while True:
            print("\n--- MENU UTAMA ---")
            print("1. Lihat jadwal seminggu")
            print("2. Cek pengingat kuliah")
            print("3. Navigasi kampus")
            print("0. Keluar")
            pilihan = input("Pilih menu: ").strip()

            if pilihan == "1":
                tampilkan_jadwal(jadwal)
            elif pilihan == "2":
                cek_pengingat(jadwal)
            elif pilihan == "3":
                navigasi(graf)
            elif pilihan == "0":
                break
            else:
                print("  Menu tidak valid.")
    except (EOFError, KeyboardInterrupt):
        print()