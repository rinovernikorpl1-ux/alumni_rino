"""Konfigurasi aplikasi. Sesuaikan dengan MySQL di komputer Anda."""

APP_NAME = "Sistem Informasi Alumni"

DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "",          # isi jika MySQL Anda memakai password
    "database": "db_alumni",    "use_pure": True,
}

# Folder bin MySQL (untuk fitur backup/restore), contoh Windows XAMPP:
# MYSQL_BIN_DIR = r"C:\xampp\mysql\bin"
# Kosongkan jika mysqldump & mysql sudah ada di PATH.
MYSQL_BIN_DIR = ""
