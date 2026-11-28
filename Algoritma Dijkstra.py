"""
PETA INTERAKTIF KAMPUS - PENCARI JALUR TERPENDEK
================================================
Algoritma : Dijkstra pada graf berbobot tak berarah
Bobot     : jarak antar gedung (meter)
Import    : hanya `heapq` (modul bawaan Python, tidak perlu instalasi)

Dekomposisi masalah (satu langkah = satu fungsi):
  1. bangun_graf           -> ubah data jalur menjadi graf
  2. minta_gedung          -> ambil dan validasi input pengguna
  3. dijkstra              -> hitung jarak terpendek
  4. rekonstruksi_jalur    -> susun urutan gedung yang dilewati
  5. cari_jalur_terpendek  -> gabungan langkah 3 dan 4
  6. tampilkan_hasil       -> cetak rute ke layar
  7. main                  -> atur alur program yang interaktif
"""

import heapq

# Catatan KAMUS: setiap fungsi memuat komentar "KAMUS LOKAL" yang mendaftar
# variabel beserta tipe datanya. Notasi tipe: list[...], dict[kunci, nilai],
# tuple[...]; "X | Y" berarti X atau Y. Jarak bertipe int pada data contoh
# (float jika datamu desimal); float("inf") dipakai sebagai nilai "tak hingga".

# Format: (gedung pertama, gedung kedua, jarak dalam meter).
# Ganti isi daftar ini dengan data yang diberikan pada tugas.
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


# ---------------------------------------------------------------------------
# LANGKAH 1: Membangun graf dari data
# ---------------------------------------------------------------------------
def bangun_graf(data_jalur):
    """Ubah daftar (gedung1, gedung2, jarak) menjadi graf (adjacency list).

    Graf disimpan sebagai dictionary bersarang:
        {"Gedung A": {"Gedung B": 120, "Gedung C": 200}, ...}
    Jalur dianggap bisa dilewati dua arah, jadi dicatat di kedua gedung.
    """

    # KAMUS LOKAL
    #   Parameter:
    #     data_jalur    : list[tuple[str, str, int]]  daftar (gedung1, gedung2, jarak)
    #   Variabel lokal:
    #     graf          : dict[str, dict[str, int]]   hasil: {gedung: {tetangga: jarak}}
    #     gedung1       : str                         gedung pertama pada satu baris data
    #     gedung2       : str                         gedung kedua pada satu baris data
    #     jarak         : int                         jarak kedua gedung (meter)
    #     jarak_terbaik : int                         jarak terpendek yang tercatat
    #   Nilai kembali : dict[str, dict[str, int]]  graf peta kampus

    graf = {}
    for gedung1, gedung2, jarak in data_jalur:
        if jarak < 0:
            raise ValueError(f"Jarak tidak boleh negatif: {gedung1} - {gedung2}")

        graf.setdefault(gedung1, {})
        graf.setdefault(gedung2, {})

        # Jika pasangan gedung yang sama muncul lebih dari sekali,
        # simpan jarak yang paling pendek.
        jarak_terbaik = min(jarak, graf[gedung1].get(gedung2, jarak))
        graf[gedung1][gedung2] = jarak_terbaik
        graf[gedung2][gedung1] = jarak_terbaik

    return graf


# ---------------------------------------------------------------------------
# LANGKAH 2: Mengambil dan memvalidasi input pengguna
# ---------------------------------------------------------------------------
def normalisasi(teks):
    """Huruf kecil + spasi rapi, supaya 'gedung  a' dianggap sama dengan 'Gedung A'."""

    # KAMUS LOKAL
    #   Parameter:
    #     teks : str  teks yang akan dirapikan
    #   Variabel lokal:
    #     (tidak ada)
    #   Nilai kembali : str  huruf kecil dengan spasi rapi

    return " ".join(teks.lower().split())


def cari_gedung(graf, teks):
    """Cocokkan teks dari pengguna dengan nama gedung pada graf.

    Tidak membedakan huruf besar/kecil. Mengembalikan nama gedung resmi
    (sesuai data), atau None jika tidak ditemukan.
    """

    # KAMUS LOKAL
    #   Parameter:
    #     graf   : dict[str, dict[str, int]]  graf peta kampus
    #     teks   : str                        ketikan pengguna
    #   Variabel lokal:
    #     gedung : str                        nama gedung yang sedang dicek
    #   Nilai kembali : str | None  nama gedung resmi, None jika tak ada

    teks = normalisasi(teks)
    for gedung in graf:
        if normalisasi(gedung) == teks:
            return gedung
    return None


def tampilkan_daftar_gedung(graf):
    """Cetak semua gedung yang ada di peta, urut abjad."""

    # KAMUS LOKAL
    #   Parameter:
    #     graf   : dict[str, dict[str, int]]  graf peta kampus
    #   Variabel lokal:
    #     gedung : str                        nama gedung yang dicetak
    #   Nilai kembali : None  hanya mencetak ke layar

    print("Gedung yang tersedia:")
    for gedung in sorted(graf):
        print(f"  - {gedung}")


def minta_gedung(graf, pertanyaan):
    """Minta input gedung sampai pengguna memasukkan nama yang valid.

    Perintah khusus: 'daftar' menampilkan semua gedung,
                     'keluar' mengakhiri program.
    Mengembalikan nama gedung yang valid, atau None jika pengguna ingin keluar.
    """

    # KAMUS LOKAL
    #   Parameter:
    #     graf       : dict[str, dict[str, int]]  graf peta kampus
    #     pertanyaan : str                        teks prompt untuk pengguna
    #   Variabel lokal:
    #     teks       : str                        ketikan pengguna
    #     gedung     : str | None                 hasil cari_gedung()
    #   Nilai kembali : str | None  gedung valid, None jika pengguna keluar

    while True:
        teks = input(pertanyaan).strip()

        if teks.lower() == "keluar":
            return None
        if teks.lower() == "daftar":
            tampilkan_daftar_gedung(graf)
            continue

        gedung = cari_gedung(graf, teks)
        if gedung is not None:
            return gedung
        print(f"  '{teks}' tidak ada di peta. Ketik 'daftar' untuk melihat pilihan.")


# ---------------------------------------------------------------------------
# LANGKAH 3: Menghitung jarak terpendek (algoritma Dijkstra)
# ---------------------------------------------------------------------------
def dijkstra(graf, asal, tujuan):
    """Cari jarak terpendek dari `asal` ke `tujuan`.

    Mengembalikan dua dictionary:
      jarak     -> {gedung: jarak terpendek yang ditemukan dari asal}
      pendahulu -> {gedung: gedung sebelumnya pada jalur terpendek}
    """

    # KAMUS LOKAL
    #   Parameter:
    #     graf           : dict[str, dict[str, int]]  graf peta kampus
    #     asal           : str                        gedung awal
    #     tujuan         : str                        gedung tujuan
    #   Variabel lokal:
    #     jarak          : dict[str, int | float]     jarak terpendek sementara dari asal
    #     pendahulu      : dict[str, str]             gedung sebelum tiap gedung di jalur
    #     antrean        : list[tuple[int, str]]      min-heap berisi (jarak, gedung)
    #     jarak_sekarang : int                        jarak gedung yang sedang diproses
    #     gedung         : str                        gedung yang sedang diproses
    #     tetangga       : str                        gedung tetangga dari gedung
    #     panjang        : int                        jarak gedung ke tetangga
    #     jarak_baru     : int                        jarak ke tetangga lewat gedung
    #   Nilai kembali : tuple[dict[str, int | float], dict[str, str]]  (jarak, pendahulu)

    # Awalnya semua gedung dianggap tak terjangkau (jarak tak hingga).
    jarak = {gedung: float("inf") for gedung in graf}
    pendahulu = {}
    jarak[asal] = 0

    antrean = [(0, asal)]  # min-heap berisi (jarak, gedung)
    while antrean:
        jarak_sekarang, gedung = heapq.heappop(antrean)

        # Entri usang: gedung ini sudah pernah ditemukan dengan jarak lebih baik.
        if jarak_sekarang > jarak[gedung]:
            continue

        # Tujuan keluar dari antrean -> jaraknya sudah pasti minimum.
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


# ---------------------------------------------------------------------------
# LANGKAH 4: Menyusun jalur dari catatan `pendahulu`
# ---------------------------------------------------------------------------
def rekonstruksi_jalur(pendahulu, asal, tujuan):
    """Telusuri `pendahulu` mundur dari tujuan ke asal, lalu balik urutannya.

    Mengembalikan list gedung berurutan dari asal ke tujuan,
    atau [] jika tujuan tidak bisa dijangkau dari asal.
    """

    # KAMUS LOKAL
    #   Parameter:
    #     pendahulu         : dict[str, str]  gedung sebelum tiap gedung di jalur
    #     asal              : str             gedung awal
    #     tujuan            : str             gedung tujuan
    #   Variabel lokal:
    #     jalur             : list[str]       jalur sementara (urutan terbalik)
    #     gedung_sebelumnya : str | None      pendahulu gedung terakhir di jalur
    #   Nilai kembali : list[str]  jalur asal ke tujuan, [] jika tak ada

    jalur = [tujuan]
    while jalur[-1] != asal:
        gedung_sebelumnya = pendahulu.get(jalur[-1])
        if gedung_sebelumnya is None:  # rantai terputus -> tidak ada jalur
            return []
        jalur.append(gedung_sebelumnya)
    jalur.reverse()
    return jalur


# ---------------------------------------------------------------------------
# LANGKAH 5: Menggabungkan langkah 3 dan 4
# ---------------------------------------------------------------------------
def cari_jalur_terpendek(graf, asal, tujuan):
    """Mengembalikan (jalur, total_jarak).

    Jika tidak ada jalur: jalur = [] dan total_jarak = tak hingga.
    """

    # KAMUS LOKAL
    #   Parameter:
    #     graf      : dict[str, dict[str, int]]  graf peta kampus
    #     asal      : str                        gedung awal
    #     tujuan    : str                        gedung tujuan
    #   Variabel lokal:
    #     jarak     : dict[str, int | float]     jarak terpendek ke tiap gedung
    #     pendahulu : dict[str, str]             gedung sebelum tiap gedung di jalur
    #     jalur     : list[str]                  urutan gedung dari asal ke tujuan
    #   Nilai kembali : tuple[list[str], int | float]  (jalur, total jarak)

    jarak, pendahulu = dijkstra(graf, asal, tujuan)
    jalur = rekonstruksi_jalur(pendahulu, asal, tujuan)
    return jalur, jarak[tujuan]


# ---------------------------------------------------------------------------
# LANGKAH 6: Menampilkan hasil
# ---------------------------------------------------------------------------
def tampilkan_hasil(graf, asal, tujuan, jalur, total_jarak):
    """Cetak rute terpendek dan total jaraknya."""

    # KAMUS LOKAL
    #   Parameter:
    #     graf        : dict[str, dict[str, int]]  graf peta (dipakai kode lama)
    #     asal        : str                        gedung awal
    #     tujuan      : str                        gedung tujuan
    #     jalur       : list[str]                  urutan gedung yang dilewati
    #     total_jarak : int | float                total jarak (meter); inf = tak ada jalur
    #   Variabel lokal:
    #     i           : int                        kode lama (di-comment): nomor ruas
    #     dari        : str                        kode lama (di-comment): gedung awal ruas
    #     ke          : str                        kode lama (di-comment): gedung akhir ruas
    #   Nilai kembali : None  hanya mencetak ke layar

    # --- Format output LAMA (dinonaktifkan, disimpan sebagai comment) ---
    # print()
    # if not jalur:
    #     print(f"Tidak ada jalur yang menghubungkan {asal} dan {tujuan}.")
    # elif asal == tujuan:
    #     print(f"Kamu sudah berada di {tujuan}. Jarak: 0 meter.")
    # else:
    #     print(f"Rute terpendek dari {asal} ke {tujuan}:")
    #     for i in range(len(jalur) - 1):
    #         dari, ke = jalur[i], jalur[i + 1]
    #         print(f"  {i + 1}. {dari} -> {ke} ({graf[dari][ke]} m)")
    #     print(f"Total jarak: {total_jarak} meter")
    # print()

    # --- Format output BARU ---
    if not jalur:
        print(f"-> Tidak ada rute dari {asal} ke {tujuan}.\n")
    else:
        print(f"-> Rute terpendek : {' -> '.join(jalur)}")
        print(f"-> Total jarak : {total_jarak} m")


# ---------------------------------------------------------------------------
# LANGKAH 7: Program utama (alur interaktif)
# ---------------------------------------------------------------------------
def main():
    # KAMUS LOKAL
    #   Parameter:
    #     (tidak ada)
    #   Variabel global:
    #     DATA_JALUR  : list[tuple[str, str, int]]  data jalur contoh (di luar fungsi)
    #   Variabel lokal:
    #     graf        : dict[str, dict[str, int]]   graf peta kampus
    #     asal        : str | None                  gedung awal, None jika keluar
    #     tujuan      : str | None                  gedung tujuan, None jika keluar
    #     jalur       : list[str]                   rute terpendek ([] jika tak ada)
    #     total_jarak : int | float                 total jarak (meter)
    #   Nilai kembali : None  program berakhir

    graf = bangun_graf(DATA_JALUR)

    print("=== Peta Interaktif Kampus ===")
    print("Ketik 'daftar' untuk melihat gedung, atau 'keluar' untuk berhenti.\n")

    try:
        while True:
            asal = minta_gedung(graf, "Posisi saat ini : ")
            if asal is None:
                break
            tujuan = minta_gedung(graf, "Gedung tujuan   : ")
            if tujuan is None:
                break

            jalur, total_jarak = cari_jalur_terpendek(graf, asal, tujuan)
            tampilkan_hasil(graf, asal, tujuan, jalur, total_jarak)
    except (EOFError, KeyboardInterrupt):
        print()  # Ctrl+C / Ctrl+D: keluar dengan rapi

    print("Terima kasih, sampai jumpa!")


if __name__ == "__main__":
    main()