"""Aplikasi Sistem Informasi Alumni - jalankan dengan: python main.py"""
import os
import subprocess
import tkinter as tk
from datetime import datetime
from tkinter import filedialog, messagebox, ttk

import mysql.connector
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

import config
import theme
import database as db
import reports
from widgets import CrudTab

STATUS_KERJA = ["Aktif", "Selesai"]
KESESUAIAN = ["Sangat Sesuai", "Sesuai", "Kurang Sesuai", "Tidak Sesuai"]
JENJANG = ["D3", "D4", "S1", "S2", "S3", "Kursus/Pelatihan"]
STATUS_STUDI = ["Aktif", "Lulus", "Berhenti"]
STATUS_TRACER = ["Bekerja", "Kuliah", "Wirausaha", "Mencari Kerja", "Lainnya"]
RELEVANSI = ["Sangat Erat", "Erat", "Cukup Erat", "Kurang Erat", "Tidak Erat"]

# ------------------------------------------------------------------
# Definisi field + query tampilan tiap tabel
# ------------------------------------------------------------------
ALUMNI_FIELDS = [
    dict(col="nis", label="NIS", required=True),
    dict(col="nama", label="Nama Lengkap", required=True),
    dict(col="jenis_kelamin", label="Jenis Kelamin", type="combo",
         options=["Laki-laki", "Perempuan"], required=True),
    dict(col="tempat_lahir", label="Tempat Lahir"),
    dict(col="tanggal_lahir", label="Tanggal Lahir", type="date"),
    dict(col="alamat", label="Alamat"),
    dict(col="no_hp", label="No. HP"),
    dict(col="email", label="Email"),
    dict(col="jurusan", label="Jurusan", required=True),
    dict(col="tahun_lulus", label="Tahun Lulus", type="int", required=True),
]
ALUMNI_SQL = ("SELECT id_alumni AS id, nis, nama, jenis_kelamin AS jk, jurusan, "
              "tahun_lulus AS lulus, no_hp, email FROM alumni")
ALUMNI_COLS = [("nis", "NIS", 90), ("nama", "Nama", 180), ("jk", "JK", 90),
               ("jurusan", "Jurusan", 190), ("lulus", "Tahun Lulus", 90),
               ("no_hp", "No. HP", 120), ("email", "Email", 170)]

PEKERJAAN_FIELDS = [
    dict(col="id_alumni", label="Alumni", type="alumni", required=True),
    dict(col="nama_perusahaan", label="Perusahaan", required=True),
    dict(col="jabatan", label="Jabatan", required=True),
    dict(col="bidang_usaha", label="Bidang Usaha"),
    dict(col="kota", label="Kota"),
    dict(col="tahun_mulai", label="Tahun Mulai", type="int"),
    dict(col="tahun_selesai", label="Tahun Selesai", type="int"),
    dict(col="status_kerja", label="Status Kerja", type="combo",
         options=STATUS_KERJA, required=True),
    dict(col="kesesuaian_bidang", label="Kesesuaian Bidang", type="combo",
         options=KESESUAIAN),
]
PEKERJAAN_SQL = (
    "SELECT p.id_pekerjaan AS id, a.nama AS alumni, p.nama_perusahaan AS perusahaan, "
    "p.jabatan, p.bidang_usaha AS bidang, p.kota, p.tahun_mulai AS mulai, "
    "p.status_kerja AS status FROM pekerjaan p JOIN alumni a ON a.id_alumni = p.id_alumni")
PEKERJAAN_COLS = [("alumni", "Alumni", 160), ("perusahaan", "Perusahaan", 170),
                  ("jabatan", "Jabatan", 150), ("bidang", "Bidang", 130),
                  ("kota", "Kota", 90), ("mulai", "Mulai", 60), ("status", "Status", 70)]

PENDIDIKAN_FIELDS = [
    dict(col="id_alumni", label="Alumni", type="alumni", required=True),
    dict(col="nama_institusi", label="Institusi", required=True),
    dict(col="program_studi", label="Program Studi", required=True),
    dict(col="jenjang", label="Jenjang", type="combo", options=JENJANG, required=True),
    dict(col="tahun_masuk", label="Tahun Masuk", type="int"),
    dict(col="tahun_lulus", label="Tahun Lulus", type="int"),
    dict(col="status", label="Status", type="combo", options=STATUS_STUDI, required=True),
]
PENDIDIKAN_SQL = (
    "SELECT d.id_pendidikan AS id, a.nama AS alumni, d.nama_institusi AS institusi, "
    "d.program_studi AS prodi, d.jenjang, d.tahun_masuk AS masuk, d.status "
    "FROM pendidikan_lanjutan d JOIN alumni a ON a.id_alumni = d.id_alumni")
PENDIDIKAN_COLS = [("alumni", "Alumni", 160), ("institusi", "Institusi", 210),
                   ("prodi", "Program Studi", 170), ("jenjang", "Jenjang", 110),
                   ("masuk", "Masuk", 70), ("status", "Status", 80)]

TRACER_FIELDS = [
    dict(col="id_alumni", label="Alumni", type="alumni", required=True),
    dict(col="tahun_survei", label="Tahun Survei", type="int", required=True),
    dict(col="status_saat_ini", label="Status Saat Ini", type="combo",
         options=STATUS_TRACER, required=True),
    dict(col="waktu_tunggu_bulan", label="Waktu Tunggu (bulan)", type="int"),
    dict(col="relevansi_jurusan", label="Relevansi Jurusan", type="combo", options=RELEVANSI),
    dict(col="kepuasan", label="Kepuasan (1-5)", type="combo",
         options=["1", "2", "3", "4", "5"]),
    dict(col="saran", label="Saran untuk Sekolah"),
]
TRACER_SQL = (
    "SELECT t.id_tracer AS id, a.nama AS alumni, t.tahun_survei AS tahun, "
    "t.status_saat_ini AS status, t.waktu_tunggu_bulan AS tunggu, "
    "t.relevansi_jurusan AS relevansi, t.kepuasan FROM tracer_study t "
    "JOIN alumni a ON a.id_alumni = t.id_alumni")
TRACER_COLS = [("alumni", "Alumni", 170), ("tahun", "Tahun", 70), ("status", "Status", 120),
               ("tunggu", "Tunggu (bln)", 90), ("relevansi", "Relevansi", 120),
               ("kepuasan", "Kepuasan", 80)]


# ------------------------------------------------------------------
# Dashboard
# ------------------------------------------------------------------
class Dashboard(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent, padding=10)
        self.cards = {}
        row = ttk.Frame(self)
        row.pack(fill="x")
        for key, label, color in [("total", "Total Alumni", "#2563eb"),
                                  ("kerja", "Sedang Bekerja", "#16a34a"),
                                  ("kuliah", "Sedang Kuliah", "#f59e0b"),
                                  ("tracer", "Respon Tracer Study", "#7c3aed")]:
            box = tk.Frame(row, bg=color, padx=18, pady=12)
            box.pack(side="left", expand=True, fill="x", padx=6)
            tk.Label(box, text=label, bg=color, fg="white",
                     font=(theme.FONT, 10)).pack(anchor="w")
            lbl = tk.Label(box, text="0", bg=color, fg="white",
                           font=(theme.FONT, 28, "bold"))
            lbl.pack(anchor="w")
            self.cards[key] = lbl
        self.fig = Figure(figsize=(9, 4), dpi=100, facecolor=theme.BG)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, pady=10)
        self.refresh()

    @staticmethod
    def _count(sql):
        return db.fetch_all(sql)[0]["n"]

    def refresh(self):
        try:
            self.cards["total"].config(text=self._count("SELECT COUNT(*) AS n FROM alumni"))
            self.cards["kerja"].config(text=self._count(
                "SELECT COUNT(DISTINCT id_alumni) AS n FROM pekerjaan WHERE status_kerja='Aktif'"))
            self.cards["kuliah"].config(text=self._count(
                "SELECT COUNT(DISTINCT id_alumni) AS n FROM pendidikan_lanjutan WHERE status='Aktif'"))
            self.cards["tracer"].config(text=self._count("SELECT COUNT(*) AS n FROM tracer_study"))
            per_year = db.fetch_all(
                "SELECT tahun_lulus, COUNT(*) AS n FROM alumni "
                "GROUP BY tahun_lulus ORDER BY tahun_lulus")
            status = db.fetch_all(
                "SELECT status_saat_ini AS s, COUNT(*) AS n FROM tracer_study "
                "GROUP BY status_saat_ini")
        except mysql.connector.Error as e:
            messagebox.showerror("Database", f"Gagal memuat dashboard:\n{e}")
            return
        self.fig.clear()
        ax1 = self.fig.add_subplot(121)
        ax2 = self.fig.add_subplot(122)
        for ax in (ax1, ax2):
            ax.set_facecolor(theme.BG)
        if per_year:
            ax1.bar([str(r["tahun_lulus"]) for r in per_year], [r["n"] for r in per_year],
                    color=theme.ACCENT)
        ax1.set_title("Alumni per Tahun Lulus")
        ax1.set_ylabel("Jumlah")
        for side in ("top", "right"):
            ax1.spines[side].set_visible(False)
        if status:
            ax2.pie([r["n"] for r in status], labels=[r["s"] for r in status],
                    autopct="%1.0f%%", colors=theme.CHART_COLORS)
        else:
            ax2.text(0.5, 0.5, "Belum ada data", ha="center")
            ax2.axis("off")
        ax2.set_title("Status Alumni (Tracer Study)")
        self.fig.tight_layout()
        self.canvas.draw()


# ------------------------------------------------------------------
# Laporan
# ------------------------------------------------------------------
class ReportTab(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent, padding=10)
        self.cols, self.rows = [], []
        bar = ttk.Frame(self)
        bar.pack(fill="x", pady=(0, 8))
        ttk.Label(bar, text="Laporan:").pack(side="left")
        self.cb_report = ttk.Combobox(bar, values=list(reports.REPORTS),
                                      state="readonly", width=34)
        self.cb_report.current(0)
        self.cb_report.pack(side="left", padx=6)
        ttk.Label(bar, text="Tahun lulus:").pack(side="left")
        self.cb_year = ttk.Combobox(bar, state="readonly", width=8, values=["Semua"])
        self.cb_year.current(0)
        self.cb_year.pack(side="left", padx=6)
        ttk.Button(bar, text="Tampilkan", command=self.show).pack(side="left", padx=3)
        ttk.Button(bar, text="Export Excel",
                   command=lambda: self.export("xlsx")).pack(side="left", padx=3)
        ttk.Button(bar, text="Export PDF",
                   command=lambda: self.export("pdf")).pack(side="left", padx=3)

        frame = ttk.Frame(self)
        frame.pack(fill="both", expand=True)
        self.tree = ttk.Treeview(frame, show="headings")
        vs = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        hs = ttk.Scrollbar(self, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vs.set, xscrollcommand=hs.set)
        self.tree.pack(side="left", fill="both", expand=True)
        vs.pack(side="right", fill="y")
        hs.pack(fill="x")
        self.refresh()

    def refresh(self):
        try:
            years = [str(r["tahun_lulus"]) for r in db.fetch_all(
                "SELECT DISTINCT tahun_lulus FROM alumni ORDER BY tahun_lulus DESC")]
        except mysql.connector.Error:
            years = []
        self.cb_year["values"] = ["Semua"] + years

    def show(self):
        year = self.cb_year.get()
        year = int(year) if year.isdigit() else None
        try:
            self.cols, self.rows = reports.run_report(self.cb_report.get(), year)
        except mysql.connector.Error as e:
            messagebox.showerror("Database", f"Gagal membuat laporan:\n{e}")
            return
        ids = [str(i) for i in range(len(self.cols))]
        self.tree["columns"] = ids
        for i, name in zip(ids, self.cols):
            self.tree.heading(i, text=name)
            self.tree.column(i, width=130, anchor="w")
        self.tree.delete(*self.tree.get_children())
        for r in self.rows:
            self.tree.insert("", "end", values=["" if v is None else v for v in r])

    def export(self, kind):
        if not self.rows:
            messagebox.showwarning("Export", "Tampilkan laporan terlebih dahulu.")
            return
        title = self.cb_report.get()
        path = filedialog.asksaveasfilename(
            defaultextension=f".{kind}",
            initialfile=f"{title.replace(' ', '_')}_{datetime.now():%Y%m%d}.{kind}",
            filetypes=[("Excel" if kind == "xlsx" else "PDF", f"*.{kind}")])
        if not path:
            return
        try:
            if kind == "xlsx":
                reports.export_excel(path, title, self.cols, self.rows)
            else:
                reports.export_pdf(path, title, self.cols, self.rows)
        except Exception as e:  # noqa: BLE001
            messagebox.showerror("Export", f"Gagal export:\n{e}")
            return
        messagebox.showinfo("Export", f"Berhasil disimpan:\n{path}")


# ------------------------------------------------------------------
# Backup & Restore (khusus admin)
# ------------------------------------------------------------------
class BackupTab(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent, padding=20)
        ttk.Label(self, text="Backup & Restore Database",
                  font=("Segoe UI", 13, "bold")).pack(anchor="w")
        ttk.Label(self, text="Membutuhkan mysqldump dan mysql (atur MYSQL_BIN_DIR di config.py "
                             "bila belum ada di PATH).").pack(anchor="w", pady=(4, 14))
        ttk.Button(self, text="Backup Database ke File .sql",
                   command=self.backup).pack(anchor="w", pady=4)
        ttk.Button(self, text="Restore Database dari File .sql",
                   command=self.restore).pack(anchor="w", pady=4)

    @staticmethod
    def _bin(name):
        return os.path.join(config.MYSQL_BIN_DIR, name) if config.MYSQL_BIN_DIR else name

    @staticmethod
    def _conn_args():
        c = config.DB_CONFIG
        args = ["-h", c["host"], "-P", str(c["port"]), "-u", c["user"]]
        if c["password"]:
            args.append(f"--password={c['password']}")
        return args

    def backup(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".sql", filetypes=[("SQL", "*.sql")],
            initialfile=f"backup_alumni_{datetime.now():%Y%m%d_%H%M}.sql")
        if not path:
            return
        cmd = [self._bin("mysqldump"), *self._conn_args(), "--routines",
               "--result-file", path, config.DB_CONFIG["database"]]
        self._run(cmd, None, f"Backup berhasil:\n{path}")

    def restore(self):
        path = filedialog.askopenfilename(filetypes=[("SQL", "*.sql")])
        if not path:
            return
        if not messagebox.askyesno("Konfirmasi",
                                   "Restore akan menimpa data saat ini. Lanjutkan?"):
            return
        cmd = [self._bin("mysql"), *self._conn_args(), config.DB_CONFIG["database"]]
        with open(path, "rb") as f:
            self._run(cmd, f, "Restore berhasil.")

    @staticmethod
    def _run(cmd, stdin, success_msg):
        try:
            res = subprocess.run(cmd, stdin=stdin, capture_output=True, text=True)
        except FileNotFoundError:
            messagebox.showerror("Error", "mysqldump/mysql tidak ditemukan.\n"
                                          "Atur MYSQL_BIN_DIR di config.py.")
            return
        if res.returncode != 0:
            messagebox.showerror("Error", res.stderr or "Proses gagal.")
        else:
            messagebox.showinfo("Sukses", success_msg)


# ------------------------------------------------------------------
# Aplikasi utama
# ------------------------------------------------------------------
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(config.APP_NAME)
        self.geometry("1150x740")
        self.minsize(1000, 650)
        theme.apply_theme(self)
        self.user = None
        try:
            db.seed_users()
        except mysql.connector.Error as e:
            messagebox.showerror(
                "Koneksi MySQL gagal",
                f"Pastikan MySQL aktif, database.sql sudah diimpor, dan config.py benar.\n\n{e}")
            self.after(100, self.destroy)
            return
        self.show_login()

    def _clear(self):
        for w in self.winfo_children():
            w.destroy()

    # ---------------- Login ----------------
    def show_login(self):
        self._clear()
        self.user = None
        self.configure(bg=theme.PRIMARY)
        card = tk.Frame(self, bg=theme.CARD, padx=44, pady=34,
                        highlightthickness=1, highlightbackground="#cbd5e1")
        card.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(card, text=config.APP_NAME, bg=theme.CARD, fg=theme.PRIMARY,
                 font=(theme.FONT, 18, "bold")).pack()
        tk.Label(card, text="Silakan login untuk melanjutkan", bg=theme.CARD,
                 fg=theme.MUTED).pack(pady=(2, 18))
        ttk.Label(card, text="Username", style="Card.TLabel").pack(anchor="w")
        self.e_user = ttk.Entry(card, width=34)
        self.e_user.pack(pady=(2, 10), ipady=3)
        ttk.Label(card, text="Password", style="Card.TLabel").pack(anchor="w")
        self.e_pass = ttk.Entry(card, width=34, show="*")
        self.e_pass.pack(pady=(2, 18), ipady=3)
        ttk.Button(card, text="MASUK", command=self.do_login).pack(fill="x", ipady=4)
        self.e_pass.bind("<Return>", lambda _e: self.do_login())
        self.e_user.bind("<Return>", lambda _e: self.e_pass.focus())
        self.e_user.focus()

    def do_login(self):
        try:
            user = db.authenticate(self.e_user.get().strip(), self.e_pass.get())
        except mysql.connector.Error as e:
            messagebox.showerror("Database", str(e))
            return
        if not user:
            messagebox.showerror("Login gagal", "Username atau password salah.")
            return
        self.user = user
        self.show_main()

    # ---------------- Halaman utama ----------------
    def show_main(self):
        self._clear()
        role = self.user["role"]
        self.configure(bg=theme.BG)
        top = ttk.Frame(self, style="Header.TFrame", padding=(18, 12))
        top.pack(fill="x")
        left = ttk.Frame(top, style="Header.TFrame")
        left.pack(side="left")
        ttk.Label(left, text=config.APP_NAME, style="Header.TLabel").pack(anchor="w")
        ttk.Label(left, text="Pengelolaan data lulusan dan pekerjaan alumni",
                  style="HeaderSub.TLabel").pack(anchor="w")
        ttk.Button(top, text="Logout", style="Danger.TButton",
                   command=self.show_login).pack(side="right")
        ttk.Label(top, text=f"{self.user['nama_lengkap']}  |  {role.title()}",
                  style="HeaderSub.TLabel").pack(side="right", padx=14)

        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=12, pady=12)
        tabs = [
            ("Dashboard", Dashboard(nb)),
            ("Data Alumni", CrudTab(nb, "alumni", "id_alumni", ALUMNI_FIELDS,
                                    ALUMNI_SQL, ALUMNI_COLS, role)),
            ("Pekerjaan", CrudTab(nb, "pekerjaan", "id_pekerjaan", PEKERJAAN_FIELDS,
                                  PEKERJAAN_SQL, PEKERJAAN_COLS, role)),
            ("Pendidikan Lanjutan", CrudTab(nb, "pendidikan_lanjutan", "id_pendidikan",
                                            PENDIDIKAN_FIELDS, PENDIDIKAN_SQL,
                                            PENDIDIKAN_COLS, role)),
            ("Tracer Study", CrudTab(nb, "tracer_study", "id_tracer", TRACER_FIELDS,
                                     TRACER_SQL, TRACER_COLS, role)),
            ("Laporan", ReportTab(nb)),
        ]
        if role == "admin":
            tabs.append(("Backup/Restore", BackupTab(nb)))
        for title, frame in tabs:
            nb.add(frame, text=title)
        nb.bind("<<NotebookTabChanged>>", self._on_tab_change)

    def _on_tab_change(self, event):
        nb = event.widget
        frame = nb.nametowidget(nb.select())
        if hasattr(frame, "refresh"):
            frame.refresh()


if __name__ == "__main__":
    App().mainloop()
