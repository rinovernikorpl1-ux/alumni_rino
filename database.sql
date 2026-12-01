-- =====================================================
-- Database Aplikasi Manajemen Data Alumni
-- Jalankan di MySQL / phpMyAdmin / MySQL Workbench
-- =====================================================
CREATE DATABASE IF NOT EXISTS db_alumni
    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE db_alumni;

SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS tracer_study;
DROP TABLE IF EXISTS pendidikan_lanjutan;
DROP TABLE IF EXISTS pekerjaan;
DROP TABLE IF EXISTS alumni;
DROP TABLE IF EXISTS users;
SET FOREIGN_KEY_CHECKS = 1;

-- -----------------------------------------------------
-- Tabel users (untuk login & hak akses)
-- Isi akan dibuat otomatis oleh aplikasi saat pertama dijalankan
-- admin / admin123  dan  operator / operator123
-- -----------------------------------------------------
CREATE TABLE users (
    id_user       INT AUTO_INCREMENT PRIMARY KEY,
    username      VARCHAR(50)  NOT NULL UNIQUE,
    password      VARCHAR(200) NOT NULL,
    nama_lengkap  VARCHAR(100) NOT NULL,
    role          ENUM('admin','operator') NOT NULL DEFAULT 'operator',
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- -----------------------------------------------------
-- Tabel alumni (data induk + tahun kelulusan)
-- -----------------------------------------------------
CREATE TABLE alumni (
    id_alumni      INT AUTO_INCREMENT PRIMARY KEY,
    nis            VARCHAR(20)  NOT NULL UNIQUE,
    nama           VARCHAR(100) NOT NULL,
    jenis_kelamin  ENUM('Laki-laki','Perempuan') NOT NULL,
    tempat_lahir   VARCHAR(50),
    tanggal_lahir  DATE,
    alamat         TEXT,
    no_hp          VARCHAR(20),
    email          VARCHAR(100),
    jurusan        VARCHAR(50)  NOT NULL,
    tahun_lulus    SMALLINT UNSIGNED NOT NULL,
    created_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_alumni_tahun (tahun_lulus),
    INDEX idx_alumni_nama (nama)
) ENGINE=InnoDB;

-- -----------------------------------------------------
-- Tabel pekerjaan (1 alumni bisa punya banyak riwayat kerja)
-- -----------------------------------------------------
CREATE TABLE pekerjaan (
    id_pekerjaan       INT AUTO_INCREMENT PRIMARY KEY,
    id_alumni          INT NOT NULL,
    nama_perusahaan    VARCHAR(100) NOT NULL,
    jabatan            VARCHAR(100) NOT NULL,
    bidang_usaha       VARCHAR(100),
    kota               VARCHAR(50),
    tahun_mulai        SMALLINT UNSIGNED,
    tahun_selesai      SMALLINT UNSIGNED,
    status_kerja       ENUM('Aktif','Selesai') NOT NULL DEFAULT 'Aktif',
    kesesuaian_bidang  ENUM('Sangat Sesuai','Sesuai','Kurang Sesuai','Tidak Sesuai') NULL,
    CONSTRAINT fk_pekerjaan_alumni FOREIGN KEY (id_alumni)
        REFERENCES alumni(id_alumni) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

-- -----------------------------------------------------
-- Tabel pendidikan_lanjutan (kuliah / kursus setelah lulus)
-- -----------------------------------------------------
CREATE TABLE pendidikan_lanjutan (
    id_pendidikan   INT AUTO_INCREMENT PRIMARY KEY,
    id_alumni       INT NOT NULL,
    nama_institusi  VARCHAR(100) NOT NULL,
    program_studi   VARCHAR(100) NOT NULL,
    jenjang         ENUM('D3','D4','S1','S2','S3','Kursus/Pelatihan') NOT NULL,
    tahun_masuk     SMALLINT UNSIGNED,
    tahun_lulus     SMALLINT UNSIGNED,
    status          ENUM('Aktif','Lulus','Berhenti') NOT NULL DEFAULT 'Aktif',
    CONSTRAINT fk_pendidikan_alumni FOREIGN KEY (id_alumni)
        REFERENCES alumni(id_alumni) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

-- -----------------------------------------------------
-- Tabel tracer_study (survei keberadaan alumni per tahun)
-- -----------------------------------------------------
CREATE TABLE tracer_study (
    id_tracer           INT AUTO_INCREMENT PRIMARY KEY,
    id_alumni           INT NOT NULL,
    tahun_survei        SMALLINT UNSIGNED NOT NULL,
    status_saat_ini     ENUM('Bekerja','Kuliah','Wirausaha','Mencari Kerja','Lainnya') NOT NULL,
    waktu_tunggu_bulan  TINYINT UNSIGNED,
    relevansi_jurusan   ENUM('Sangat Erat','Erat','Cukup Erat','Kurang Erat','Tidak Erat') NULL,
    kepuasan            TINYINT UNSIGNED,
    saran               TEXT,
    UNIQUE KEY uq_tracer (id_alumni, tahun_survei),
    CONSTRAINT fk_tracer_alumni FOREIGN KEY (id_alumni)
        REFERENCES alumni(id_alumni) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

-- -----------------------------------------------------
-- Data contoh
-- -----------------------------------------------------
INSERT INTO alumni (nis, nama, jenis_kelamin, tempat_lahir, tanggal_lahir, alamat, no_hp, email, jurusan, tahun_lulus) VALUES
('2101001','Andi Pratama','Laki-laki','Bandung','2003-02-14','Jl. Merdeka No. 10, Bandung','081234567801','andi@example.com','Teknik Komputer Jaringan',2021),
('2101002','Siti Rahmawati','Perempuan','Sukabumi','2003-05-21','Jl. Melati No. 5, Sukabumi','081234567802','siti@example.com','Rekayasa Perangkat Lunak',2021),
('2201001','Budi Santoso','Laki-laki','Cianjur','2004-01-09','Jl. Mawar No. 3, Cianjur','081234567803','budi@example.com','Teknik Komputer Jaringan',2022),
('2201002','Dewi Lestari','Perempuan','Bogor','2004-07-30','Jl. Kenanga No. 8, Bogor','081234567804','dewi@example.com','Akuntansi',2022),
('2301001','Rizky Maulana','Laki-laki','Bandung','2005-03-17','Jl. Cemara No. 12, Bandung','081234567805','rizky@example.com','Rekayasa Perangkat Lunak',2023);

INSERT INTO pekerjaan (id_alumni, nama_perusahaan, jabatan, bidang_usaha, kota, tahun_mulai, tahun_selesai, status_kerja, kesesuaian_bidang) VALUES
(1,'PT Jaringan Nusantara','Teknisi Jaringan','Telekomunikasi','Bandung',2021,NULL,'Aktif','Sangat Sesuai'),
(2,'PT Kreasi Digital','Junior Web Developer','Teknologi Informasi','Jakarta',2022,NULL,'Aktif','Sangat Sesuai'),
(4,'CV Maju Jaya','Staf Administrasi Keuangan','Perdagangan','Bogor',2022,NULL,'Aktif','Sesuai');

INSERT INTO pendidikan_lanjutan (id_alumni, nama_institusi, program_studi, jenjang, tahun_masuk, tahun_lulus, status) VALUES
(3,'Politeknik Negeri Bandung','Teknik Informatika','D4',2022,NULL,'Aktif'),
(5,'Universitas Pendidikan Indonesia','Ilmu Komputer','S1',2023,NULL,'Aktif'),
(1,'Kursus Mikrotik Academy','Mikrotik MTCNA','Kursus/Pelatihan',2021,2021,'Lulus');

INSERT INTO tracer_study (id_alumni, tahun_survei, status_saat_ini, waktu_tunggu_bulan, relevansi_jurusan, kepuasan, saran) VALUES
(1,2023,'Bekerja',2,'Sangat Erat',5,'Perbanyak praktik jaringan.'),
(2,2023,'Bekerja',3,'Sangat Erat',4,'Tambah materi framework web.'),
(3,2023,'Kuliah',0,'Erat',4,NULL),
(4,2023,'Bekerja',5,'Cukup Erat',3,'Tambah pelatihan software akuntansi.'),
(5,2024,'Kuliah',0,'Erat',5,NULL);
