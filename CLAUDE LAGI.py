"""
PENGINGAT KEGIATAN KAMPUS + PEMANDU NAVIGASI
============================================
Alur data : fakultas -> mata kuliah -> nomor kelas -> (hari, jam, gedung, ruang)
Fitur     : 1. jadwal seminggu  2. pengingat 15 menit sebelum kuliah
            3. navigasi jalur terpendek antar gedung (Dijkstra)
Import    : hanya `heapq` dan `datetime` (bawaan Python)
"""

import heapq
import threading
from datetime import datetime

# ---------------------------------------------------------------------------
# DATA (contoh kecil, silakan ganti dengan datamu)
# ---------------------------------------------------------------------------
HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]

# Data pengguna (tidak wajib, hanya untuk sapaan). Ganti sesuai kebutuhan.
USER_INFO = {
    "nama": "John Doe",
    "nim": "123456789",
}

# fakultas -> mata kuliah -> nomor kelas -> (hari, jam, gedung, ruang)
# PENTING: nama gedung harus sama dengan nama gedung di DATA_JALUR
DATA_KELAS = {
    "STEI": {
        "Matematika": {
            "01": ("Senin", "08:00", "Labtek IV", "101"),
            "02": ("Selasa", "10:00", "Labtek IV", "102"),
        },
        "Fisika": {
            "01": ("Senin", "13:00", "GKU 1", "201"),
            "02": ("Rabu", "08:00", "GKU 2", "202"),
        },
        "Algoritma": {
            "01": ("Kamis", "09:30", "Labtek I", "301"),
            "02": ("Jumat", "07:30", "Gedung A", "103"),
        },
    },
    "FTI": {
        "Kimia": {
            "01": ("Senin", "09:00", "Gedung B", "104"),
            "02": ("Rabu", "13:00", "Gedung C", "105"),
        },
        "Statistika": {
            "01": ("Selasa", "08:00", "GKU 3", "101"),
            "02": ("Kamis", "15:00", "GKU 3", "102"),
        },
    },
}

# (gedung 1, gedung 2, jarak meter), jalur bisa dilewati dua arah
DATA_JALUR = [
    ("Gerbang Utama", "Labtek IV", 300),
    ("Labtek IV", "Labtek I C", 250),
    ("GKU 2", "Labtek IV", 190),
    ("GKU 2", "Lab Terpadu", 110),
    ("Labtek I B", "GKU 2", 50),
    ("GKU 1", "Lab Terpadu", 95),
    ("GKU 1", "GKU 2", 110),
    ("Labtek I B", "Labtek I", 50),
    ("GKU 2", "Labtek I C", 120),
    ("GKU 1", "Gedung E", 50),
    ("Gedung D", "GKU 1", 50),
    ("GKU 1", "Musholla Al-Wassath", 110),
    ("Musholla Al-Wassath", "Labtek I", 105),
    ("Labtek I", "Labtek I C", 80),
    ("Musholla Al-Wassath", "Gedung C", 60),
    ("Musholla Al-Wassath", "Gedung A", 60),
    ("Musholla Al-Wassath", "Gedung B", 80),
    ("Musholla Al-Wassath", "Gedung KOICA", 140),
    ("Gedung KOICA", "GKU 3", 50),
    ("Gedung KOICA", "GSG", 150),
    ("Gedung KOICA", "Gedung Utama", 70),
    ("GKU 1", "Gedung Utama", 135),
    ("GSG", "Gor", 50),
    ("Musholla Al-Wassath", "GKU 3", 180),
]

MENIT_PENGINGAT = 15

# Kunci cetak: mencegah thread pengingat dan menu utama mencetak bersamaan
KUNCI_CETAK = threading.Lock()

# Menyala saat program sedang menunggu pilihan menu (prompt perlu dicetak ulang)
MENU_AKTIF = threading.Event()


# ---------------------------------------------------------------------------
# LANGKAH 1: Input data pengguna
# ---------------------------------------------------------------------------
def pilih_dari_daftar(judul, pilihan):
    """Tampilkan pilihan bernomor, ulangi sampai pengguna memilih yang valid."""
    while True:
        print(f"\n{judul}")
        for i, p in enumerate(pilihan, 1):
            print(f"  {i}. {p}")
        jawab = input("Pilih (nomor/nama): ").strip()
        if jawab.isdigit() and 1 <= int(jawab) <= len(pilihan):
            return pilihan[int(jawab) - 1]
        for p in pilihan:
            if jawab.lower() == p.lower():
                return p
        print("  Pilihan tidak valid, coba lagi.")


def lengkapi_user_info():
    """Jika nama/NIM di USER_INFO kosong (""), minta pengguna mengisinya.

    Boleh dikosongkan lagi: nama jadi "Mahasiswa" dan NIM jadi "-".
    """
    if USER_INFO["nama"] == "":
        USER_INFO["nama"] = input("Nama (boleh kosong): ").strip() or "Mahasiswa"
    if USER_INFO["nim"] == "":
        USER_INFO["nim"] = input("NIM  (boleh kosong): ").strip() or "-"


def minta_data_pengguna():
    """Fakultas wajib dipilih, lalu pilih nomor kelas tiap mata kuliah.

    Nama & ID diambil dari USER_INFO (tidak ditanyakan lagi).
    Mengembalikan jadwal = list of (hari, jam, matkul, nomor_kelas, gedung, ruang).
    """
    fakultas = pilih_dari_daftar("Pilih fakultas:", list(DATA_KELAS))

    jadwal = []
    for matkul, kelas_matkul in DATA_KELAS[fakultas].items():
        nomor = pilih_dari_daftar(f"Nomor kelas untuk {matkul}:", list(kelas_matkul))
        hari, jam, gedung, ruang = kelas_matkul[nomor]
        jadwal.append((hari, jam, matkul, nomor, gedung, ruang))
    return jadwal


# ---------------------------------------------------------------------------
# LANGKAH 2: Jadwal seminggu
# ---------------------------------------------------------------------------
def ke_menit(jam):
    """'08:30' -> 510 (menit sejak 00:00)."""
    h, m = jam.split(":")
    return int(h) * 60 + int(m)


def tampilkan_jadwal(jadwal):
    """Cetak jadwal satu minggu, urut hari lalu jam (berulang tiap minggu)."""
    print("\n=== JADWAL SEMINGGU (berulang tiap minggu) ===")
    urut = sorted(jadwal, key=lambda k: (HARI.index(k[0]), ke_menit(k[1])))
    for hari, jam, matkul, nomor, gedung, ruang in urut:
        print(f"{hari:<7} {jam}  {matkul} (kelas {nomor}) - {gedung}, ruang {ruang}")


# ---------------------------------------------------------------------------
# LANGKAH 3: Pengingat 15 menit sebelum kuliah
# ---------------------------------------------------------------------------
def tampilkan_popup(hari, jam, matkul, nomor, gedung, ruang, sisa, ulang_prompt=False):
    """Cetak 'popup' pengingat di console sebagai satu blok utuh."""
    garis = "*" * 44
    teks = (
        f"\n{garis}\n"
        f"*  PENGINGAT: kuliah mulai {sisa} menit lagi!\n"
        f"*  Mata kuliah : {matkul}\n"
        f"*  Kelas       : {nomor}\n"
        f"*  Lokasi      : {gedung}, ruang {ruang}\n"
        f"*  Waktu       : {hari}, {jam}\n"
        f"{garis}\n"
    )
    with KUNCI_CETAK:
        # dari thread: cetak ulang prompt hanya jika menu sedang menunggu input
        if ulang_prompt and MENU_AKTIF.is_set():
            teks += "Pilih menu: "
        print(teks, end="", flush=True)


def cek_pengingat(jadwal):
    """Cek kuliah yang mulai dalam 15 menit ke depan.

    Pengguna bisa mengetik waktu simulasi (contoh: 'Senin 07:50')
    atau kosongkan untuk memakai waktu sungguhan sekarang.
    """
    teks = input("Waktu simulasi (mis. 'Senin 07:50', kosong = waktu sekarang): ").strip()
    if teks:
        try:
            hari_ini, jam_ini = teks.split()
            hari_ini = hari_ini.capitalize()
            menit_ini = HARI.index(hari_ini) * 1440 + ke_menit(jam_ini)
        except ValueError:
            print("  Format salah. Contoh: Senin 07:50")
            return
    else:
        sekarang = datetime.now()
        hari_ini = HARI[sekarang.weekday()]
        menit_ini = sekarang.weekday() * 1440 + sekarang.hour * 60 + sekarang.minute
        print(f"  Sekarang: {hari_ini} {sekarang:%H:%M}")

    ada = False
    for hari, jam, matkul, nomor, gedung, ruang in jadwal:
        mulai = HARI.index(hari) * 1440 + ke_menit(jam)
        sisa = (mulai - menit_ini) % (7 * 1440)  # % 7 hari: jadwal berulang tiap minggu
        if 0 <= sisa <= MENIT_PENGINGAT:
            tampilkan_popup(hari, jam, matkul, nomor, gedung, ruang, sisa)
            ada = True
    if not ada:
        print(f"  Tidak ada kuliah dalam {MENIT_PENGINGAT} menit ke depan.")


def pengingat_otomatis(jadwal, berhenti):
    """Berjalan di latar belakang (thread): cek jam komputer tiap 30 detik.

    Popup muncul otomatis saat kuliah tinggal <= 15 menit lagi,
    cukup sekali untuk setiap kuliah. `berhenti` = sinyal untuk mengakhiri thread.
    """
    sudah_diingatkan = set()  # (hari, jam, matkul, tanggal) yang sudah dimunculkan

    while not berhenti.is_set():
        sekarang = datetime.now()
        menit_ini = sekarang.weekday() * 1440 + sekarang.hour * 60 + sekarang.minute

        for hari, jam, matkul, nomor, gedung, ruang in jadwal:
            mulai = HARI.index(hari) * 1440 + ke_menit(jam)
            sisa = (mulai - menit_ini) % (7 * 1440)
            kunci = (hari, jam, matkul, sekarang.date())
            if 0 <= sisa <= MENIT_PENGINGAT and kunci not in sudah_diingatkan:
                tampilkan_popup(hari, jam, matkul, nomor, gedung, ruang, sisa, ulang_prompt=True)
                sudah_diingatkan.add(kunci)

        berhenti.wait(30)  # tunggu 30 detik (langsung berhenti jika program ditutup)


# ---------------------------------------------------------------------------
# LANGKAH 4: Navigasi (Dijkstra)
# ---------------------------------------------------------------------------
def bangun_graf(data_jalur):
    """Ubah daftar jalur menjadi graf {gedung: {tetangga: jarak}}."""
    graf = {}
    for a, b, jarak in data_jalur:
        graf.setdefault(a, {})[b] = jarak
        graf.setdefault(b, {})[a] = jarak
    return graf


def dijkstra(graf, asal, tujuan):
    """Mengembalikan (jalur, total_jarak). Jalur kosong jika tidak terhubung."""
    jarak = {g: float("inf") for g in graf}
    pendahulu = {}
    jarak[asal] = 0
    antrean = [(0, asal)]

    while antrean:
        d, gedung = heapq.heappop(antrean)
        if d > jarak[gedung]:
            continue
        if gedung == tujuan:
            break
        for tetangga, panjang in graf[gedung].items():
            baru = d + panjang
            if baru < jarak[tetangga]:
                jarak[tetangga] = baru
                pendahulu[tetangga] = gedung
                heapq.heappush(antrean, (baru, tetangga))

    if jarak[tujuan] == float("inf"):
        return [], jarak[tujuan]
    jalur = [tujuan]
    while jalur[-1] != asal:
        jalur.append(pendahulu[jalur[-1]])
    jalur.reverse()
    return jalur, jarak[tujuan]


def minta_gedung(graf, pertanyaan):
    """Minta nama gedung (tanpa peduli huruf besar/kecil). 'daftar' = lihat semua."""
    while True:
        teks = input(pertanyaan).strip()
        if teks.lower() == "daftar":
            print("Gedung:", ", ".join(sorted(graf)))
            continue
        for gedung in graf:
            if gedung.lower() == teks.lower():
                return gedung
        print("  Gedung tidak ada. Ketik 'daftar' untuk melihat pilihan.")


def navigasi(graf):
    """Menu navigasi: bisa dipanggil kapan saja."""
    print("\n=== NAVIGASI KAMPUS === (ketik 'daftar' untuk melihat gedung)")
    asal = minta_gedung(graf, "Posisi saat ini : ")
    tujuan = minta_gedung(graf, "Gedung tujuan   : ")
    jalur, total = dijkstra(graf, asal, tujuan)
    if not jalur:
        print(f"-> Tidak ada rute dari {asal} ke {tujuan}.")
    else:
        print(f"-> Rute terpendek : {' -> '.join(jalur)}")
        print(f"-> Total jarak    : {total} m")


# ---------------------------------------------------------------------------
# LANGKAH 5: Program utama
# ---------------------------------------------------------------------------
def main():
    graf = bangun_graf(DATA_JALUR)

    print("=== Pengingat Kegiatan Kampus ===")
    lengkapi_user_info()  # tanya nama/NIM hanya jika USER_INFO kosong
    # Jika data pengguna kosong (""), minta pengguna mengisinya (boleh dikosongkan lagi)
    if not USER_INFO["nama"]:
        USER_INFO["nama"] = input("Nama: ").strip() or "Mahasiswa"
    if not USER_INFO["nim"]:
        USER_INFO["nim"] = input("NIM : ").strip() or "-"

    print(f"\nHalo, {USER_INFO['nama']} (ID: {USER_INFO['nim']})!")
    jadwal = minta_data_pengguna()  # hanya fakultas & nomor kelas yang ditanyakan
    tampilkan_jadwal(jadwal)  # jadwal langsung tampil setelah input

    print(f"\n[Pengingat otomatis aktif: popup muncul {MENIT_PENGINGAT} menit sebelum kuliah]")

    # Pengingat otomatis jalan di latar belakang selama program terbuka
    berhenti = threading.Event()
    threading.Thread(target=pengingat_otomatis, args=(jadwal, berhenti), daemon=True).start()

    menu = (
        "\n--- MENU UTAMA ---\n"
        "1. Lihat jadwal seminggu\n"
        "2. Simulasi pengingat (tes waktu manual)\n"
        "3. Navigasi kampus\n"
        "0. Keluar\n"
        "Pilih menu: "
    )

    try:
        while True:
            with KUNCI_CETAK:  # menu dicetak utuh, tidak terpotong popup
                print(menu, end="", flush=True)
                MENU_AKTIF.set()
            pilihan = input().strip()
            MENU_AKTIF.clear()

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

    berhenti.set()
    print("Terima kasih, sampai jumpa!")


if __name__ == "__main__":
    main()
