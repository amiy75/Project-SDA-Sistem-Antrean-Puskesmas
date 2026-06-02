import csv                      #membaca dan menulis file CSV, dan menyimpan data pasien
import os                       #membuat folder, mengecek file, menghapus file, melihat isi folder, dan menjalankan path/direktori, mengelola file sistem #melihat dan mengecek file
import shutil                   #copy file dari data awal ke data pasien, pindah file, hapus folder beserta isi, dan backup data #menyalin file csv awal ke csv pasien
from collections import deque   #mengatur queue termasuk menambah pasien, menghapus pasien, dan dan mengatur jumlah max antrean

#Membuat prioritas keluhan dan bobotnya
PRIORITAS = {
    "pendarahan": 1,
    "kejang": 2, 
    "demam tinggi": 3
}

def generate_nomor_antrean(poli): #membuat fungsi untuk menghasilkan nomor antrean otomatis berdasarkan jenis poli yang dipilih pasien
    prefix = {                    #menentukan awalan nomor antrean berdasarkan polinya
        "umum": "U",
        "gigi": "G",
        "anak": "A"
    }
    huruf = prefix[poli] #mengambil awalan huruf poli
    nomor_terbesar = 0   #digunakan untuk menyimpan nomor antrean terbesar yang sudah ada

    if os.path.exists(FILE_AKTIF): #mengecek apakah file data_pasien.csv ada, jika ada maka baca isinya
        with open(FILE_AKTIF,
                  mode="r",
                  encoding="utf-8") as file:
            reader = csv.DictReader(file)       #membaca isi file CSV dan menjadikan dictionary
            for row in reader:                  #membaca satu per satu data pasien yang sudah disimpan dalam variabel reader
                nomor = row["Nomor Antrean"]    #mengambil nomor antrean

                if nomor.startswith(huruf):     #memeriksa nomor antrean yang memiliki awalan huruf yang sama
                    angka = int(nomor[1:])      #mengambil bagian angka dari nomor antrean
                    if angka > nomor_terbesar:  #mencari nomor terbesar
                        nomor_terbesar = angka  #menyimpan nomor terbesar

    nomor_baru = nomor_terbesar + 1             #membuat nomor baru
    return f"{huruf}{nomor_baru:03}"

'''Jadi fungsi ini memastikan bahwa setiap poli memiliki urutan antreannya sendiri dan tidak ada nomor
antrean yang saka (duplikat)'''

FILE_AWAL = "data_awal.csv"
FILE_AKTIF = "data_pasien.csv"

class Pasien:
    def __init__(self, nomor, nama, umur,
                 gender, poli, keluhan,
                 status="Menunggu"):
        self.nomor = nomor                  #setiap pasien akan memiliki nomor antrean, nama, umur, gender, poli, keluhan, status, prioritas
        self.nama = nama
        self.umur = umur
        self.gender = gender
        self.poli = poli.lower()            #mengubah poli menjadi huruf kecil agar konsistes
        self.keluhan = keluhan.lower()      #mengubah keluhan menjadi huruf kecil
        self.status = status                #menyimpan status pasien, secara default nilai status = "Menunggu"
        self.prioritas = PRIORITAS.get(     #menetukan prioritas pasien
            self.keluhan,
            999                             #pasien dengan keluhan yang tidak termasuk darurat mendapat prioritas paling rendah
        )
    def __str__(self): #fungsi menentukan bagaimana objek ditampilkan saat dicetak
        return (
            f"{self.nomor} | "
            f"{self.nama} | "
            f"{self.umur} tahun | "
            f"{self.gender} | "
            f"{self.keluhan}"
        )

antrian = { #membuat antrean setiap poli masing-masing maksimal 10 antrean
    "umum": deque(maxlen=10),
    "gigi": deque(maxlen=10),
    "anak": deque(maxlen=10)
}
waiting_list = { #membuat waiting list jika 10 antrian terpenuhi
    "umum": deque(),
    "gigi": deque(),
    "anak": deque()
}
riwayat_selesai = []                             #menyimpan pasien yang sudah selesai dilayani
def inisialisasi_file():                         #fungsi inisialisasi file, fungsi ini dijalankan saat program pertama kali dibuka
    if not os.path.exists(FILE_AKTIF):           #mengecek file, jika data_pasien.csv belum ada maka secara otomatis program akan membuat data_pasien.csv dari file data_awal.csv
        shutil.copy(FILE_AWAL, FILE_AKTIF)
        print("File data_pasien.csv berhasil dibuat.")

def load_csv():                      #fungsi memuat file csv, membaca seluruh data pasien dari CSV lalu memasukkannya kembali ke antrean proogram
    for poli in antrian:
        antrian[poli].clear()        
        waiting_list[poli].clear()
    riwayat_selesai.clear() 

    with open(FILE_AKTIF,             #buka file data_pasien.csv dalam mode baca
              mode="r",
              encoding="utf-8") as file:
        reader = csv.DictReader(file) #membuat setiap baris file csv menjadi dictionary

        for row in reader:                         #membaca setiap baris dari variabel reader (looop membaca satu per satu pasien)
            status = row.get("Status", "").strip() #ex = status = "Menunggu"
            if status == "Selesai":                #mengecek apakah pasien sudah selesai, jika pasien sudah selesai maka lewati lanjut ke pasien berikutnya
                continue
            pasien = Pasien( #buat objek pasien kemudian dimasukan kembalu ke antrean
                row["Nomor Antrean"],
                row["Nama"],
                row["Umur"],
                row["Gender"],
                row["Poli"],
                row["Keluhan"]
            ) 
            poli = pasien.poli

            if len(antrian[poli]) < 10: #jika panjang antrean kurang dari 10 tambahkan pasien pada antrian poli
                antrian[poli].append(pasien)
            else:                       #jika panjang panjang antrean lebih dari 10 maka tambahkan ke waiting list
                waiting_list[poli].append(pasien)

    for poli in antrian: #setiap poli di antrian dan waiting list akan diurutkan
        sort_antrian(poli)
        sort_waiting_list(poli)

'''Bagian inti dati implementasi priority queue untuk mengurutkan pasien berdasarkan tingkat prioritas keluhanya'''
def sort_antrian(poli):
    queue = list(antrian[poli])    #mengubah deque menjadi list karena insertion sort lebih mudah dilakukan pada list
    for i in range(1, len(queue)): #loop dimulai dari indeks ke-1
        key = queue[i]
        j = i - 1
        while j >= 0 and queue[j].prioritas > key.prioritas:
            queue[j + 1] = queue[j]
            j -= 1
        queue[j + 1] = key
    antrian[poli].clear()   #mengosongkan antrean yang lama
    for pasien in queue:    #mengurutkan data dan dimasukkan ke data antrean
        antrian[poli].append(pasien)

def sort_waiting_list(poli):            #mengurutkan pasien pada witing list berdasarkan prioritas keluhan menggunkana Insertion Sort
    waiting = list(waiting_list[poli])  #mengubah deque menjadi list
    for i in range(1, len(waiting)):    #indeks pertama sampai terakhir dilakukan perulangan
        key = waiting[i]                #menyimpan pasien yang akan dicari posisi i nya
        j = i - 1
        while j >= 0 and waiting[j].prioritas > key.prioritas: #membandingkan prioritas pasien
            waiting[j + 1] = waiting[j]
            j -= 1
        waiting[j + 1] = key
    waiting_list[poli].clear()  #untuk mengosongkan waiting list lama
    for pasien in waiting:      #memasukkan kembali data pasien yang sudah terurut
        waiting_list[poli].append(pasien)

def simpan_csv():        #bertugas menyimpan seluruh data antrean yang ada di memori ke dalam file CSV, menentukan status pasien, dan menghitung estimasi waktu tunggu
    data = []            #menyiapkan list kosong untuk menampung seluruh data pasien sebelum ditulis ke CSV
    for poli in antrian: #mengunjungi semua poli
        queue = list(antrian[poli])         #mengubah menjadi list
        for i, pasien in enumerate(queue):  #memberikan nomor urut pasien
            if i == 0:                      #apakah pasien berada di posisi pertama?
                pasien.status = "Diproses"  #jika iya maka berstatus diproses dan estimasi sedang diproses
                estimasi = "Sedang Diproses"
            else:
                pasien.status = "Menunggu"   #pasien selain posisi pertama berstatus menunggu
                estimasi = f"{i * 15} menit" #dengan estimasi 1 pasien = 15 menit layanan (tinggal dikalikan indexnya)
            data.append([                    #setiap pasien akan ditambahkan ke list data
                pasien.nomor,
                pasien.nama,
                pasien.umur,
                pasien.gender,
                pasien.poli,
                pasien.keluhan,
                pasien.prioritas,
                pasien.status,
                estimasi
            ])
    for poli in waiting_list:               #program akan memeriksa satu per satu waiting list setiap poli
        for pasien in waiting_list[poli]:   #mengambil setiap pasien di waiting list dengan status waiting list karena kapasitas antrean utama penuh
            pasien.status = "Waiting List"
            data.append([                   #setiap pasien akan ditambahkan ke list data
                pasien.nomor,
                pasien.nama,
                pasien.umur,
                pasien.gender,
                pasien.poli,
                pasien.keluhan,
                pasien.prioritas,
                pasien.status,
                "-"
            ])
    for pasien in riwayat_selesai: #setiap pasien yang sudah ditangani akan ditambahkan ke list data
        data.append([ 
            pasien.nomor,
            pasien.nama,
            pasien.umur,
            pasien.gender,
            pasien.poli,
            pasien.keluhan,
            pasien.prioritas,
            "Selesai",
            "-"
        ])
    #bagian akhir dari simpan_csv yaitu menulis seluruh data yang sudah dikumpulkan ke fie data_pasien.csv
    with open(FILE_AKTIF, #membuka FILE_AKTIS yaitu data_pasien.csv dengan mode write (tulis), file lama ditimpa dengan isi baru
              mode="w",
              newline="",
              encoding="utf-8") as file:    #encoding = "utf-8" digunakan agar karaker indonesia dapat tersimpan dengan benar
        writer = csv.writer(file)           #membuat variabel yang digunakan untuk menulis data ke file CSV
        writer.writerow([                   #menulis satu baris berisi dibawah ini
            "Nomor Antrean",
            "Nama",
            "Umur",
            "Gender",
            "Poli",
            "Keluhan",
            "Prioritas",
            "Status",
            "Estimasi"
        ])
        writer.writerows(data)     #menulis banyak baris sekaligus dari list data

def tambah_pasien():               #fungsi yang digunakan ketika ada pasien baru yang mendaftar ke puskesmas
    nama = input("Nama Pasien : ") #inputan data pasien yang baru ditambahkan
    umur = input("Umur : ")
    gender = input("Gender : ")
    poli = input(
        "Pilih Poli (umum/gigi/anak) : "
    ).lower()
    keluhan = input("Keluhan : ")

    if poli not in antrian:                #validasi poli dalam antrian
        print("Poli tidak ditemukan!\n")
        return
    nomor = generate_nomor_antrean(poli)   #membuat nomor antrean untuk pasien baru
    pasien = Pasien(
        nomor,
        nama,
        umur,
        gender,
        poli,
        keluhan
    )

    if len(antrian[poli]) < 10:         #mengecek kapasitas antrian, apakah antrean poli tersebut masing kurang dari 10 pasien?
        antrian[poli].append(pasien)    #jika iya maka tambahkan pasien pada 10 antrean aktif
        sort_antrian(poli)              #mengurutkan antian berdasarkan prioritas
        print(
            f"\nPasien masuk antrean aktif poli {poli}" #menampilkan pesan berhasil
        )
    else:
        waiting_list[poli].append(pasien)   #jika tida maka tambahkan pasien pada waiting list
        sort_waiting_list(poli)             #mengurutkan antrian berdasarkan prioritas di waiting list
        print(                              #menampilkan pesan tersebut
            "\nAntrean penuh!"
        )
        print(
            "Pasien masuk waiting list."
        )
    simpan_csv() #menyimpan pasien baru pada file CSV

def tampilkan_antrian(): #fungsi untuk menampilkan seluruh antrean pasien
    for poli in antrian: #loop akan berjalan berdasarkan poli (umum,gigi,anak)
        print("\n================================") #menampilkan judul poli
        print(f"POLI {poli.upper()}")               #mengubah huruf menjadi kapital
        print("================================")
        queue = list(antrian[poli]) #mengubah dequeue menjadi list
        if len(queue) == 0:         #mengecek apakah antrean kosong
            print("Antrean kosong") #jika iya menampilkan pesan "antrean kosong"
        else:                       #jika tidak program akan menampilkan setiao pasien
            for i, pasien in enumerate(queue):
                if i == 0:                       #jika pasien pada index pertama maka berstatus diproses dan estimasi sedang diproses
                    status = "DIPROSES"
                    estimasi = "Sedang Diproses"
                else:                            #selain pada index pertama maka bertatus menunggu dan estimasi waktu 1 pasien = 15 menit (dikalikan indexnya)
                    status = "MENUNGGU"
                    estimasi = f"{i * 15} menit"
                print(                           #menampilkan informasi pasien seperti nomor, nama, keluhan, status, dan estimasi 
                    f"[{pasien.nomor}] "
                    f"{pasien.nama} | "
                    f"{pasien.keluhan} | "
                    f"{status} | "
                    f"Estimasi: {estimasi}"
                )
        if len(waiting_list[poli]) > 0:         #jika waiting list poli tidak kosong maka menampilkan juduk Waiting List
            print("\n--- WAITING LIST ---")
            for pasien in waiting_list[poli]:   #menampilkan semua pasien pada waiting list dengan data nomor, nama, keluhan
                print(
                    f"[{pasien.nomor}] "
                    f"{pasien.nama} | "
                    f"{pasien.keluhan}"
                )

def selesaikan_pasien():    #fungsi menyelesaikan pasien/menangani pasien
    poli = input(           #memilih poli mana yang akan diselesaikan/ditangani
        "Pilih poli (umum/gigi/anak) : "
    ).lower()
    if poli not in antrian:             #jika nama poli tidak ada dalam antrian (umum, gigi, anak) maka poli tidak ditemukan
        print("Poli tidak ditemukan!\n")
        return
    if len(antrian[poli]) == 0:         #jika antrian kosong maka akan menampilkan antrian kosong
        print("Antrean kosong!\n")
        return
    pasien_selesai = antrian[poli].popleft() #mengeluarkan pasien yang telah diselesaikan dari antrian poli
    pasien_selesai.status = "Selesai"        #memberikan status pada pasien yang telah diselesaikan dengan status "Selesai"
    riwayat_selesai.append(                  #menambahkan pasien yang telah diselesaikan pada riwayat pasien
        pasien_selesai
    )
    print( #menampilkan nama pasien yang telah selesai diproses
        f"\nPasien "
        f"{pasien_selesai.nama} "
        f"selesai diproses."
    )
    if len(waiting_list[poli]) > 0:                 #jika pada waiting list terdapat pasien
        pasien_baru = waiting_list[poli].popleft()  #maka pasien tersebut akan dipop dan ditambahkan pada variabel pasien_baru
        antrian[poli].append(                       #menambahkan pasien baru pada 10 antrian utama poli
            pasien_baru
        )
    #setiap menyelesaikan pasien dan menambahkan pasien dari waiting list ke antrean utama akan disorting kembali berdasarkan bobot prioritasnya 
    sort_antrian(poli) 
    sort_waiting_list(poli) 
    simpan_csv() 
    print("Antrean telah diperbarui.\n")

def tampilkan_riwayat(): #fungsi untuk menampilkan seluruh pasien yang berstatus "Selesai"
    print("\n================================") #menampilkan judul
    print("RIWAYAT PASIEN SELESAI")
    print("================================")

    ada_riwayat = False     #pasien dengan riwayat awalnya dianggap belum ada
    with open(FILE_AKTIF,   #membuka file data_pasien.csv dengan mode baca
              mode="r",
              encoding="utf-8") as file:
        reader = csv.DictReader(file)       #membaca file CSV dengan mengubah setiap baris menjadi dictionary
        nomor = 1                           #digunakan untuk memberi nomor pada daftar riwayat
        for row in reader:                  #membaca setiap baris yang sudah disimpan pada variabel reader
            if row["Status"] == "Selesai":  #hanya pasien yang sudah selesai dilayani yang akan ditampilkan
                ada_riwayat = True
                print(
                    f"{nomor}. "
                    f"{row['Nama']} | "
                    f"{row['Poli']} | "
                    f"{row['Keluhan']}"
                )
                nomor += 1
    if not ada_riwayat:
        print("Belum ada pasien selesai.") 

def reset_antrean():    #digunakan untuk menghapus seluruh data antrean dan mengembalikan ke kondisi awal seperti saat program pertama kali dibuat
    konfirmasi = input( #meminta pengguna memastikan tindakan reset
        "\nYakin reset semua antrean? (y/n): "
    ).lower()
    if konfirmasi == "y":               #jika pengguna setuju melakukan reset maka program akan menjalankan proses reset
        if os.path.exists(FILE_AKTIF):  #mengecek apakah file data_pasien.csv ada
            os.remove(FILE_AKTIF)       #jika file ditemukan maka akan dihapus dari komputer
        shutil.copy(FILE_AWAL, FILE_AKTIF) #menyalin file awal dari data_awal.csv disalin ke data_pasien.csv
        load_csv() 
        simpan_csv()
        print(
            "\nAntrean berhasil direset!"
        )
    else: #jika memilih n maka program akan membatalkan reset 
        print("\nReset dibatalkan.")

#memanggil semua fungsi yang menjalankan seluruh antrean puskesmas
inisialisasi_file() #ketiga fungsi ini dijalankan sekali saat program dimulai
load_csv()
simpan_csv()
while True:
    print("\n====================================") #menampilkan menu
    print(" SISTEM ANTREAN PUSKESMAS ")
    print("====================================")
    print("1. Lihat Antrean")   #menampilkan daftar pilihan
    print("2. Tambah Pasien")
    print("3. Selesaikan Pasien")
    print("4. Lihat Riwayat")
    print("5. Reset Antrean")
    print("6. Keluar")
    pilihan = input(            #meminta inputan dari user misal 1
        "Pilih menu : "
    )
    if pilihan == "1":      #jika memilih 1 maka akan memanggil fugsi tampilkan_pasien
        tampilkan_antrian()
    elif pilihan == "2":    #jika memilih 2 maka akan memanggil fungsi tambah_pasien
        tambah_pasien()
        print("\n=== ANTREAN TERBARU ===") #menampilkan antrian terbaru setelah pasien ditambahkan
        tampilkan_antrian()
    elif pilihan == "3":    #jika memilih 3 maka akan memanggil fungsi selesaikan_pasien
        selesaikan_pasien()
        print("\n=== ANTREAN TERBARU ===") #menampilkan antrian terbaru setelah pasien diselesaikan
        tampilkan_antrian()
    elif pilihan == "4":    #jika memilih 4 maka akan memanggil fungsi tampilkan_riwayat
        tampilkan_riwayat()
    elif pilihan == "5":    #jika memilih 5 maka akan memanggil fungsi reset_antrean
        reset_antrean()
    elif pilihan == "6":    #jika memilih 6 maka akan menampilkan "Program Selesai" dan mengakhiri/menghentikan program
        print("\nProgram selesai.")
        break
    else:                   #selain 6 pilihan tersebut maka pilihan tidak valid
        print("\nPilihan tidak valid!")