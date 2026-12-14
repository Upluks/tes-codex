"""Catatan terminal dengan penyimpanan JSON."""

import argparse
import json
from pathlib import Path
from tempfile import NamedTemporaryFile


DATA = Path(__file__).resolve().with_name("catatan.json")


def baca():
    try:
        isi = DATA.read_text(encoding="utf-8")
    except FileNotFoundError:
        return []
    daftar = json.loads(isi)
    if not isinstance(daftar, list) or not all(isinstance(c, str) for c in daftar):
        raise ValueError("Format data harus berupa daftar teks.")
    return daftar


def simpan(daftar):
    # Ganti file lama hanya setelah penulisan data baru selesai.
    f = NamedTemporaryFile("w", dir=DATA.parent, encoding="utf-8", delete=False)
    sementara = Path(f.name)
    try:
        with f:
            json.dump(daftar, f, ensure_ascii=False, indent=2)
            f.write("\n")
        sementara.replace(DATA)
    finally:
        sementara.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    aksi = parser.add_subparsers(dest="aksi", required=True)
    tambah = aksi.add_parser("tambah", help="Tambah catatan baru")
    tambah.add_argument("teks", nargs="+")
    aksi.add_parser("lihat", help="Lihat semua catatan")
    hapus = aksi.add_parser("hapus", help="Hapus catatan berdasarkan nomor")
    hapus.add_argument("nomor", type=int)
    args = parser.parse_args()

    try:
        daftar = baca()
        if args.aksi == "lihat":
            if not daftar:
                print("Belum ada catatan.")
            for nomor, teks in enumerate(daftar, 1):
                print(f"{nomor}. {teks}")
        elif args.aksi == "tambah":
            teks = " ".join(args.teks).strip()
            if not teks:
                parser.error("Catatan tidak boleh kosong.")
            daftar.append(teks)
            simpan(daftar)
            print("Catatan ditambahkan.")
        elif args.aksi == "hapus":
            if not 1 <= args.nomor <= len(daftar):
                parser.error("Nomor catatan tidak ditemukan.")
            daftar.pop(args.nomor - 1)
            simpan(daftar)
            print("Catatan dihapus.")
    except (ValueError, OSError) as exc:
        parser.exit(1, f"Gagal memproses catatan.json — {exc}\n")


if __name__ == "__main__":
    main()
