#!/usr/bin/env python3
"""tabel.py - cetak tabel kolom rata spasi, aman untuk terminal dan Telegram.

Terminal dan Telegram TIDAK merender markdown pipa, jadi garis `|` muncul sebagai teks
mentah. Skrip ini menghasilkan kolom rata dengan spasi, dihitung otomatis.

Pakai:
    printf 'Situs\tJumlah\nGitHub\t12\nGitLab\t3\n' | python3 tabel.py
    python3 tabel.py 60 < data.tsv      # batas lebar 60 karakter

Aturan:
  - Baris pertama = header (selalu rata kiri).
  - Kolom dipisah TAB.
  - Kolom yang semua sel isinya angka -> rata kanan (header tetap kiri).
  - Lebar total dijaga <= BATAS (default 72). Kalau lewat, kolom teks terlebar dipotong
    dengan '…' dan peringatan dicetak ke stderr (bukan diam-diam).
"""
import sys
import unicodedata


def lebar(s: str) -> int:
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in s)


def angka(s: str) -> bool:
    t = s.strip().replace("%", "").replace(".", "").replace(",", "").replace("-", "")
    return bool(t) and t.isdigit()


def potong(s: str, lebar_maks: int) -> str:
    out = ""
    for c in s:
        if lebar(out + c) > lebar_maks - 1:
            return out + "\u2026"
        out += c
    return out


def main() -> int:
    batas = int(sys.argv[1]) if len(sys.argv) > 1 else 72
    baris = [l.rstrip("\n").split("\t") for l in sys.stdin if l.strip()]
    if not baris:
        print("tidak ada data", file=sys.stderr)
        return 1

    n = max(len(r) for r in baris)
    baris = [r + [""] * (n - len(r)) for r in baris]
    header, isi = baris[0], baris[1:]

    rata_kanan = []
    for i in range(n):
        nilai = [r[i] for r in isi if r[i].strip()]
        rata_kanan.append(bool(nilai) and all(angka(v) for v in nilai))

    lebar_kol = [max(lebar(r[i]) for r in baris) for i in range(n)]
    jarak = 2
    total = sum(lebar_kol) + jarak * (n - 1)

    if total > batas:
        urut = sorted((i for i in range(n) if not rata_kanan[i]), key=lambda i: -lebar_kol[i])
        for i in urut:
            if total <= batas:
                break
            sisa = total - batas
            ambil = min(sisa, max(0, lebar_kol[i] - 4))
            if ambil > 0:
                lebar_kol[i] -= ambil
                total -= ambil
        baris = [[potong(c, lebar_kol[i]) for i, c in enumerate(r)] for r in baris]
        print(f"[tabel dipotong agar muat {batas} karakter]", file=sys.stderr)

    for k, r in enumerate(baris):
        sel = []
        for i, c in enumerate(r):
            if k > 0 and rata_kanan[i]:
                sel.append(c.rjust(lebar_kol[i]))
            else:
                sel.append(c.ljust(lebar_kol[i]))
        print("  ".join(sel).rstrip())
        if k == 0:
            print("  ".join("-" * w for w in lebar_kol))
    return 0


if __name__ == "__main__":
    sys.exit(main())
