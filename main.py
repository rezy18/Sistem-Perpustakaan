import csv
import os
from datetime import datetime

CSV_FILE = "buku.csv"
HEADER = ["id", "judul", "penulis", "tahun", "stok"]

class NodeRiwayat:
    def __init__(self, data):
        self.data = data
        self.next = None


class LinkedListRiwayat:
    """Linked list sederhana (singly linked list) untuk menyimpan log/riwayat."""

    def __init__(self):
        self.head = None
        self.jumlah = 0

    def tambah(self, data):
        node_baru = NodeRiwayat(data)
        if self.head is None:
            self.head = node_baru
        else:
            node = self.head
            while node.next:
                node = node.next
            node.next = node_baru
        self.jumlah += 1

    def tampilkan(self, n=10):
        """Tampilkan n riwayat terbaru (dari belakang)."""
        hasil = []
        node = self.head
        while node:
            hasil.append(node.data)
            node = node.next
        return hasil[-n:][::-1]


class Queue:
    def __init__(self):
        self.items = []

    def enqueue(self, item):
        self.items.append(item)

    def dequeue(self):
        if self.is_empty():
            return None
        return self.items.pop(0)

    def is_empty(self):
        return len(self.items) == 0

    def tampilkan(self):
        return list(self.items)


class Stack:
    def __init__(self):
        self.items = []

    def push(self, item):
        self.items.append(item)

    def pop(self):
        if self.is_empty():
            return None
        return self.items.pop()

    def is_empty(self):
        return len(self.items) == 0

    def peek(self):
        return self.items[-1] if self.items else None

def merge_sort(data, key="judul"):
    if len(data) <= 1:
        return data
    mid = len(data) // 2
    kiri = merge_sort(data[:mid], key)
    kanan = merge_sort(data[mid:], key)
    return _merge(kiri, kanan, key)


def _merge(kiri, kanan, key):
    hasil = []
    i = j = 0
    while i < len(kiri) and j < len(kanan):
        if kiri[i][key].lower() <= kanan[j][key].lower():
            hasil.append(kiri[i])
            i += 1
        else:
            hasil.append(kanan[j])
            j += 1
    hasil.extend(kiri[i:])
    hasil.extend(kanan[j:])
    return hasil


def binary_search_judul(data_terurut, judul_cari):
    """data_terurut WAJIB sudah diurutkan berdasarkan judul (merge_sort)."""
    low, high = 0, len(data_terurut) - 1
    judul_cari = judul_cari.lower()
    hasil = []
    while low <= high:
        mid = (low + high) // 2
        judul_mid = data_terurut[mid]["judul"].lower()
        if judul_cari == judul_mid:
            # cari kemungkinan duplikat di sekitar mid
            hasil.append(data_terurut[mid])
            kiri, kanan = mid - 1, mid + 1
            while kiri >= 0 and data_terurut[kiri]["judul"].lower() == judul_cari:
                hasil.append(data_terurut[kiri]); kiri -= 1
            while kanan < len(data_terurut) and data_terurut[kanan]["judul"].lower() == judul_cari:
                hasil.append(data_terurut[kanan]); kanan += 1
            return hasil
        elif judul_cari < judul_mid:
            high = mid - 1
        else:
            low = mid + 1
    return hasil


def linear_search_id(data, id_cari):
    for row in data:
        if row["id"] == id_cari:
            return row
    return None


class Perpustakaan:
    def __init__(self, file_csv=CSV_FILE):
        self.file_csv = file_csv
        self.hash_map = {}          # STRUKTUR DATA: Hash Map -> {id: data_buku}
        self.riwayat = LinkedListRiwayat()
        self.antrian = Queue()
        self.undo_stack = Stack()
        self._pastikan_file_ada()
        self.load_data()

    
    def _pastikan_file_ada(self):
        if not os.path.exists(self.file_csv):
            with open(self.file_csv, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=HEADER)
                writer.writeheader()

    def load_data(self):
        """Membaca CSV lalu membangun Hash Map (id -> data buku)."""
        self.hash_map.clear()
        with open(self.file_csv, "r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                self.hash_map[row["id"]] = row

    def simpan_data(self):
        """Menulis ulang seluruh isi Hash Map ke file CSV."""
        with open(self.file_csv, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=HEADER)
            writer.writeheader()
            for row in self.hash_map.values():
                writer.writerow(row)

    def _catat_riwayat(self, aksi):
        waktu = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.riwayat.tambah(f"[{waktu}] {aksi}")

    
    def tambah_buku(self, judul, penulis, tahun, stok):
        id_baru = str(max([int(k) for k in self.hash_map.keys()], default=0) + 1)
        data = {"id": id_baru, "judul": judul, "penulis": penulis,
                "tahun": str(tahun), "stok": str(stok)}
        self.hash_map[id_baru] = data           # O(1) insert ke Hash Map
        self.simpan_data()
        self._catat_riwayat(f"TAMBAH buku '{judul}' (ID {id_baru})")
        return data

    
    def semua_buku(self):
        return list(self.hash_map.values())

    def cari_by_id(self, id_buku):
        return self.hash_map.get(id_buku)       

    def cari_by_judul(self, judul):
        data_terurut = merge_sort(self.semua_buku(), key="judul")
        return binary_search_judul(data_terurut, judul)

    def buku_terurut(self):
        return merge_sort(self.semua_buku(), key="judul")

   
    def update_buku(self, id_buku, judul=None, penulis=None, tahun=None, stok=None):
        if id_buku not in self.hash_map:
            return False
        data = self.hash_map[id_buku]
        if judul:   data["judul"] = judul
        if penulis: data["penulis"] = penulis
        if tahun:   data["tahun"] = str(tahun)
        if stok is not None: data["stok"] = str(stok)
        self.simpan_data()
        self._catat_riwayat(f"UPDATE buku ID {id_buku}")
        return True

    
    def hapus_buku(self, id_buku):
        if id_buku not in self.hash_map:
            return False
        data_terhapus = self.hash_map.pop(id_buku)
        self.undo_stack.push(data_terhapus)      # simpan ke Stack untuk UNDO
        self.simpan_data()
        self._catat_riwayat(f"HAPUS buku '{data_terhapus['judul']}' (ID {id_buku})")
        return True

    def undo_hapus(self):
        data = self.undo_stack.pop()
        if data is None:
            return None
        self.hash_map[data["id"]] = data
        self.simpan_data()
        self._catat_riwayat(f"UNDO hapus buku '{data['judul']}' (ID {data['id']})")
        return data

    
    def pinjam_buku(self, id_buku, nama_peminjam):
        data = self.cari_by_id(id_buku)
        if data is None:
            return "TIDAK_DITEMUKAN"
        stok = int(data["stok"])
        if stok > 0:
            data["stok"] = str(stok - 1)
            self.simpan_data()
            self._catat_riwayat(f"PINJAM '{data['judul']}' oleh {nama_peminjam}")
            return "BERHASIL"
        else:
            self.antrian.enqueue({"id": id_buku, "judul": data["judul"], "peminjam": nama_peminjam})
            self._catat_riwayat(f"ANTRI '{data['judul']}' oleh {nama_peminjam} (stok kosong)")
            return "MASUK_ANTRIAN"

    def kembalikan_buku(self, id_buku):
        data = self.cari_by_id(id_buku)
        if data is None:
            return "TIDAK_DITEMUKAN"
        data["stok"] = str(int(data["stok"]) + 1)
        self.simpan_data()
        self._catat_riwayat(f"KEMBALI '{data['judul']}'")
        
        sisa_antrian = []
        diproses = None
        while not self.antrian.is_empty():
            item = self.antrian.dequeue()
            if item["id"] == id_buku and diproses is None:
                diproses = item
            else:
                sisa_antrian.append(item)
        self.antrian.items = sisa_antrian
        if diproses:
            self.pinjam_buku(id_buku, diproses["peminjam"])
            return f"DIBERIKAN_KE_ANTRIAN:{diproses['peminjam']}"
        return "BERHASIL"


def cetak_tabel(data_list):
    if not data_list:
        print("(Tidak ada data)")
        return
    print(f"{'ID':<5}{'Judul':<30}{'Penulis':<20}{'Tahun':<8}{'Stok':<6}")
    print("-" * 70)
    for d in data_list:
        print(f"{d['id']:<5}{d['judul']:<30}{d['penulis']:<20}{d['tahun']:<8}{d['stok']:<6}")


def menu():
    lib = Perpustakaan()
    while True:
        print("\n=========== MENU PERPUSTAKAAN ===========")
        print("1. Tambah Buku (Create)")
        print("2. Lihat Semua Buku (Read)")
        print("3. Cari Buku by ID (Linear Search via Hash Map)")
        print("4. Cari Buku by Judul (Binary Search)")
        print("5. Update Buku")
        print("6. Hapus Buku")
        print("7. Undo Hapus Buku Terakhir (Stack)")
        print("8. Pinjam Buku (Queue jika stok kosong)")
        print("9. Kembalikan Buku")
        print("10. Lihat Antrian Peminjaman")
        print("11. Lihat Riwayat Transaksi (Linked List)")
        print("12. Lihat Buku Terurut A-Z (Merge Sort)")
        print("0. Keluar")
        pilih = input("Pilih menu: ").strip()

        if pilih == "1":
            judul = input("Judul   : ")
            penulis = input("Penulis : ")
            tahun = input("Tahun   : ")
            stok = input("Stok    : ")
            data = lib.tambah_buku(judul, penulis, tahun, stok)
            print(f">> Buku ditambahkan dengan ID {data['id']}")

        elif pilih == "2":
            cetak_tabel(lib.semua_buku())

        elif pilih == "3":
            id_buku = input("Masukkan ID buku: ")
            data = lib.cari_by_id(id_buku)
            cetak_tabel([data] if data else [])

        elif pilih == "4":
            judul = input("Masukkan judul (boleh sebagian tidak berlaku, harus exact): ")
            hasil = lib.cari_by_judul(judul)
            cetak_tabel(hasil)

        elif pilih == "5":
            id_buku = input("ID buku yang diupdate: ")
            judul = input("Judul baru (enter utk skip)  : ") or None
            penulis = input("Penulis baru (enter utk skip): ") or None
            tahun = input("Tahun baru (enter utk skip)  : ") or None
            stok = input("Stok baru (enter utk skip)   : ") or None
            ok = lib.update_buku(id_buku, judul, penulis, tahun, stok)
            print(">> Berhasil diupdate" if ok else ">> ID tidak ditemukan")

        elif pilih == "6":
            id_buku = input("ID buku yang dihapus: ")
            ok = lib.hapus_buku(id_buku)
            print(">> Buku dihapus" if ok else ">> ID tidak ditemukan")

        elif pilih == "7":
            data = lib.undo_hapus()
            print(f">> Buku '{data['judul']}' dikembalikan" if data else ">> Tidak ada riwayat hapus untuk di-undo")

        elif pilih == "8":
            id_buku = input("ID buku yang dipinjam: ")
            nama = input("Nama peminjam: ")
            status = lib.pinjam_buku(id_buku, nama)
            if status == "BERHASIL":
                print(">> Peminjaman berhasil")
            elif status == "MASUK_ANTRIAN":
                print(">> Stok kosong, Anda masuk antrian (Queue)")
            else:
                print(">> ID buku tidak ditemukan")

        elif pilih == "9":
            id_buku = input("ID buku yang dikembalikan: ")
            status = lib.kembalikan_buku(id_buku)
            print(f">> Status: {status}")

        elif pilih == "10":
            antrian = lib.antrian.tampilkan()
            if not antrian:
                print("(Antrian kosong)")
            else:
                for i, a in enumerate(antrian, 1):
                    print(f"{i}. {a['peminjam']} menunggu buku '{a['judul']}'")

        elif pilih == "11":
            for r in lib.riwayat.tampilkan(15):
                print(r)

        elif pilih == "12":
            cetak_tabel(lib.buku_terurut())

        elif pilih == "0":
            print("Terima kasih, sampai jumpa!")
            break
        else:
            print(">> Pilihan tidak valid")


if __name__ == "__main__":
    menu()
