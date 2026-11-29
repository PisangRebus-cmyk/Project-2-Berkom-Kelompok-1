#import heapq untuk min-heap
import heapq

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

# LANGKAH 1: Membangun graf dari data
def bangun_graf(data_jalur):
    #Inisiasi Graf (Dictionary)
    graf = {}
    for gedung1, gedung2, jarak in data_jalur:
        
        graf.setdefault(gedung1, {})
        graf.setdefault(gedung2, {})

        # Jika pasangan gedung yang sama muncul lebih dari sekali,
        # simpan jarak yang paling pendek.
        jarak_terbaik = min(jarak, graf[gedung1].get(gedung2, jarak))
        graf[gedung1][gedung2] = jarak_terbaik
        graf[gedung2][gedung1] = jarak_terbaik

    return graf

# LANGKAH 2: Mengambil dan memvalidasi input pengguna
def normalisasi(teks):
    return " ".join(teks.lower().split())

def cari_gedung(graf, teks):
    teks = normalisasi(teks)
    for gedung in graf:
        if normalisasi(gedung) == teks:
            return gedung
    return None

def daftar_gedung(graf):
    print("Gedung yang tersedia:")
    for gedung in sorted(graf):
        print(f"  - {gedung}")

def minta_gedung(graf, pertanyaan):
    while True:
        teks = input(pertanyaan).strip()

        if teks.lower() == "keluar":
            return None
        if teks.lower() == "daftar":
            daftar_gedung(graf)
            continue

        gedung = cari_gedung(graf, teks)
        if gedung is not None:
            return gedung
        print(f"  '{teks}' tidak ada di peta. Ketik 'daftar' untuk melihat pilihan.")

# LANGKAH 3: Menghitung jarak terpendek (algoritma Dijkstra)
def dijkstra(graf, asal, tujuan):
    #jarak awal seluruh gedung kecuali gedung asal tak hingga (inf)
    jarak = {gedung: float("inf") for gedung in graf}
    jarak[asal] = 0
    pendahulu = {}
    antrean = [(0, asal)]  # min-heap berisi (jarak, gedung)

    while antrean:
        jarak_sekarang, gedung = heapq.heappop(antrean)

        # Lewati jika pernah ditemukan dengan jarak lebih pendek.
        if jarak_sekarang > jarak[gedung]:
            continue
        # Tujuan keluar dari antrean, jaraknya sudah pasti minimum, pengecekkan dihentikan.
        if gedung == tujuan:
            break

        # Relaksasi: cek apakah lewat gedung ini membuat tetangga lebih dekat.
        for tetangga, panjang in graf[gedung].items():
            jarak_baru = jarak_sekarang + panjang
            if jarak_baru < jarak[tetangga]:
                jarak[tetangga] = jarak_baru
                pendahulu[tetangga] = gedung
                heapq.heappush(antrean, (jarak_baru, tetangga))

    return jarak, pendahulu

# LANGKAH 4: Menyusun jalur dari catatan `pendahulu`
def rekonstruksi_jalur(pendahulu, asal, tujuan):
    jalur = [tujuan]
    #Mencatat dari belakang untuk memastikan rantai terhubung
    while jalur[-1] != asal:
        gedung_sebelumnya = pendahulu.get(jalur[-1])
        if gedung_sebelumnya is None:  # rantai terputus, tidak ada jalur
            return []
        jalur.append(gedung_sebelumnya)
    jalur.reverse()
    return jalur

# LANGKAH 5: Menggabungkan langkah 3 dan 4
def cari_jalur_terpendek(graf, asal, tujuan):
    jarak, pendahulu = dijkstra(graf, asal, tujuan)
    jalur = rekonstruksi_jalur(pendahulu, asal, tujuan)
    return jalur, jarak[tujuan]

# LANGKAH 6: Menampilkan hasil
def tampilkan_hasil(asal, tujuan, jalur, total_jarak):
    if not jalur:
        print(f"-> Tidak ada rute dari {asal} ke {tujuan}.\n")
    else:
        print(f"-> Rute terpendek : {' -> '.join(jalur)}")
        print(f"-> Total jarak : {total_jarak} m")

# LANGKAH 7: Program utama
# Bisa diganti jadi fungsi biasa saat integrasi sistem
def main():
    graf = bangun_graf(DATA_JALUR)
    # isi print bisa diganti sesui kebutuhan
    print("=== Peta Interaktif Kampus ===")
    print("Ketik 'daftar' untuk melihat gedung, atau 'keluar' untuk berhenti.\n")

    try:
        while True:
            asal = minta_gedung(graf, "Posisi saat ini : ")
            if asal is None:
                break
            tujuan = minta_gedung(graf, "Gedung tujuan   : ") #Bisa diubah kalau mau otomatis ngikutin jadwal, atau tetap input manual
            if tujuan is None:
                break

            jalur, total_jarak = cari_jalur_terpendek(graf, asal, tujuan)
            tampilkan_hasil(asal, tujuan, jalur, total_jarak)
    except (EOFError, KeyboardInterrupt):
        print()  # Ctrl+C / Ctrl+D: keluar program

    print("Terima kasih, sampai jumpa!")

# Menjalankan program utama (main); Bisa dihilangkan saat integrasi sistem
if __name__ == "__main__":
    main()