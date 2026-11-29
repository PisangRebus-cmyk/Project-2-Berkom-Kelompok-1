import heapq
from datetime import datetime

# ---------------------------------------------------------------------------
# DATA (USER_INFO sebagai data pengguna)
# ---------------------------------------------------------------------------
HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
USER_INFO = {
    "nama": "John Doe",
    "nim": "123456789",
}
# jadwal = []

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

# ---------------------------------------------------------------------------
# Jadwal seminggu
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
# Pengingat 15 menit sebelum kuliah
# ---------------------------------------------------------------------------
def tampilkan_popup(hari, jam, matkul, nomor, gedung, ruang, sisa):
    """Cetak 'popup' pengingat di console."""
    print("\n" + "*" * 44)
    print(f"*  PENGINGAT: kuliah mulai {sisa} menit lagi!")
    print(f"*  Mata kuliah : {matkul}")
    print(f"*  Kelas       : {nomor}")
    print(f"*  Lokasi      : {gedung}, ruang {ruang}")
    print(f"*  Waktu       : {hari}, {jam}")
    print("*" * 44)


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


# ---------------------------------------------------------------------------
# Data Pengguna
# ---------------------------------------------------------------------------
def minta_data_pengguna():
    """Nama & ID boleh kosong, fakultas wajib. Lalu pilih nomor kelas tiap matkul.

    Mengembalikan (nama, id, jadwal), jadwal = list of
    (hari, jam, matkul, nomor_kelas, gedung, ruang).
    """
    nama = input("Nama (boleh kosong): ").strip() or "Mahasiswa"
    nim = input("ID   (boleh kosong): ").strip() or "-"

    fakultas = pilih_dari_daftar("Pilih fakultas:", list(DATA_KELAS))

    jadwal = []
    for matkul, kelas_matkul in DATA_KELAS[fakultas].items():
        nomor = pilih_dari_daftar(f"Nomor kelas untuk {matkul}:", list(kelas_matkul))
        hari, jam, gedung, ruang = kelas_matkul[nomor]
        jadwal.append((hari, jam, matkul, nomor, gedung, ruang))
    return nama, nim, jadwal


# ---------------------------------------------------------------------------
# Navigasi (Dijkstra)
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
# PROGRAM UTAMA
# ---------------------------------------------------------------------------
def main():
    graf = bangun_graf(DATA_JALUR)

    print("=== Pengingat Kegiatan Kampus ===")
    nama, nim, jadwal = USER_INFO["nama"], USER_INFO["nim"], []
    print(f"\nHalo, {nama} (ID: {nim})!")
    # tampilkan_jadwal(jadwal)  # jadwal langsung tampil setelah input

    try:
        while True:
            print("\n--- MENU UTAMA ---")
            print("1. Lihat jadwal seminggu")
            print("2. Cek pengingat kuliah")
            print("3. Navigasi kampus")
            print("4. Ubah data pengguna")
            print("0. Keluar")
            print(jadwal)
            cek_pengingat(jadwal)
            pilihan = input("Pilih menu: ").strip()

            if pilihan == "1":
                tampilkan_jadwal(jadwal)
            elif pilihan == "2":
                cek_pengingat(jadwal)
            elif pilihan == "3":
                navigasi(graf)
            elif pilihan == "4":
                minta_data_pengguna()
            elif pilihan == "0":
                break
            else:
                print("  Menu tidak valid.")
    except (EOFError, KeyboardInterrupt):
        print()

    print("Terima kasih, sampai jumpa!")

if __name__ == "__main__":
    main()
    