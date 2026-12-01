"""Modul koneksi MySQL, helper query, dan autentikasi pengguna."""
import hashlib
import os

import mysql.connector

from config import DB_CONFIG


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


def fetch_all(sql, params=None):
    """Mengembalikan list of dict."""
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(sql, params or ())
        return cur.fetchall()
    finally:
        conn.close()


def fetch_with_columns(sql, params=None):
    """Mengembalikan (nama_kolom, baris) - dipakai untuk laporan."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(sql, params or ())
        return list(cur.column_names), cur.fetchall()
    finally:
        conn.close()


def execute(sql, params=None):
    """INSERT/UPDATE/DELETE. Mengembalikan lastrowid."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(sql, params or ())
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


# ---------------------- Autentikasi ----------------------
def hash_password(password, salt=None):
    salt = salt or os.urandom(8).hex()
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), salt.encode(), 100_000
    ).hex()
    return f"{salt}${digest}"


def verify_password(password, stored):
    salt = stored.split("$")[0]
    return hash_password(password, salt) == stored


def seed_users():
    """Buat akun bawaan jika tabel users masih kosong."""
    if fetch_all("SELECT COUNT(*) AS n FROM users")[0]["n"] == 0:
        for username, pw, nama, role in [
            ("admin", "admin123", "Administrator", "admin"),
            ("operator", "operator123", "Operator Sekolah", "operator"),
        ]:
            execute(
                "INSERT INTO users (username, password, nama_lengkap, role) "
                "VALUES (%s, %s, %s, %s)",
                (username, hash_password(pw), nama, role),
            )


def authenticate(username, password):
    rows = fetch_all("SELECT * FROM users WHERE username = %s", (username,))
    if rows and verify_password(password, rows[0]["password"]):
        return rows[0]
    return None
