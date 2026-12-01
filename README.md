# Sistem Informasi Alumni (Python + MySQL)

## Cara menjalankan
1. Nyalakan MySQL (XAMPP/Laragon), lalu impor `database.sql`.
2. Sesuaikan `config.py` (user, password, MYSQL_BIN_DIR).
3. `pip install -r requirements.txt`
4. `python main.py`

Login bawaan: `admin / admin123` (akses penuh) dan `operator / operator123` (tidak bisa hapus & backup).

## Membuat .exe
`pyinstaller --onefile --noconsole --name AplikasiAlumni main.py`

## ERD
```mermaid
erDiagram
    alumni ||--o{ pekerjaan : memiliki
    alumni ||--o{ pendidikan_lanjutan : menempuh
    alumni ||--o{ tracer_study : mengisi
    alumni {
        int id_alumni PK
        varchar nis UK
        varchar nama
        enum jenis_kelamin
        varchar tempat_lahir
        date tanggal_lahir
        text alamat
        varchar no_hp
        varchar email
        varchar jurusan
        smallint tahun_lulus
    }
    pekerjaan {
        int id_pekerjaan PK
        int id_alumni FK
        varchar nama_perusahaan
        varchar jabatan
        varchar bidang_usaha
        varchar kota
        smallint tahun_mulai
        smallint tahun_selesai
        enum status_kerja
        enum kesesuaian_bidang
    }
    pendidikan_lanjutan {
        int id_pendidikan PK
        int id_alumni FK
        varchar nama_institusi
        varchar program_studi
        enum jenjang
        smallint tahun_masuk
        smallint tahun_lulus
        enum status
    }
    tracer_study {
        int id_tracer PK
        int id_alumni FK
        smallint tahun_survei
        enum status_saat_ini
        tinyint waktu_tunggu_bulan
        enum relevansi_jurusan
        tinyint kepuasan
        text saran
    }
    users {
        int id_user PK
        varchar username UK
        varchar password
        varchar nama_lengkap
        enum role
    }
```
