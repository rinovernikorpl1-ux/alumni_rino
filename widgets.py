"""Komponen GUI CRUD yang dipakai ulang untuk semua tabel."""
import tkinter as tk
from datetime import datetime
from tkinter import messagebox, ttk

import mysql.connector

import database as db
import theme


class CrudTab(ttk.Frame):
    """Tab berisi pencarian, tabel data, dan form Tambah/Ubah/Hapus.

    fields : list dict {col, label, type, required, options}
             type = text | int | date | combo | alumni
    columns: list (alias, judul, lebar) -> kolom yang tampil di tabel
    list_sql: SELECT yang kolom pertamanya di-alias `id` (primary key)
    """

    def __init__(self, parent, table, pk, fields, list_sql, columns, role="admin"):
        super().__init__(parent, padding=8)
        self.table, self.pk = table, pk
        self.fields, self.list_sql, self.columns = fields, list_sql, columns
        self.role = role
        self.selected_id = None
        self.inputs = {}
        self._build_ui()
        self.refresh()

    # ------------------------- UI -------------------------
    def _build_ui(self):
        top = ttk.Frame(self)
        top.pack(fill="x", pady=(0, 6))
        ttk.Label(top, text="Cari:").pack(side="left")
        self.search_var = tk.StringVar()
        entry = ttk.Entry(top, textvariable=self.search_var, width=40)
        entry.pack(side="left", padx=6)
        entry.bind("<Return>", lambda _e: self.refresh())
        ttk.Button(top, text="Cari", command=self.refresh).pack(side="left")
        ttk.Button(top, text="Reset", command=self._reset_search).pack(side="left", padx=4)

        frame = ttk.Frame(self)
        frame.pack(fill="both", expand=True)
        ids = [c[0] for c in self.columns]
        self.tree = ttk.Treeview(frame, columns=ids, show="headings",
                                 height=9, selectmode="browse")
        for cid, label, width in self.columns:
            self.tree.heading(cid, text=label)
            self.tree.column(cid, width=width, anchor="w")
        scroll = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        self.tree.tag_configure("odd", background=theme.STRIPE)

        form = ttk.LabelFrame(self, text="Form Data", padding=8)
        form.pack(fill="x", pady=(8, 0))
        for i, f in enumerate(self.fields):
            row, col = divmod(i, 2)
            label = f["label"]
            if f.get("type") == "date":
                label += " (YYYY-MM-DD)"
            if f.get("required"):
                label += " *"
            ttk.Label(form, text=label).grid(row=row, column=col * 2,
                                             sticky="w", padx=(0, 6), pady=3)
            if f.get("type") in ("combo", "alumni"):
                w = ttk.Combobox(form, state="readonly", width=38,
                                 values=f.get("options", []))
            else:
                w = ttk.Entry(form, width=40)
            w.grid(row=row, column=col * 2 + 1, sticky="ew", padx=(0, 18), pady=3)
            self.inputs[f["col"]] = w
        form.columnconfigure(1, weight=1)
        form.columnconfigure(3, weight=1)

        btns = ttk.Frame(self)
        btns.pack(fill="x", pady=8)
        ttk.Button(btns, text="Simpan", command=self.save).pack(side="left", padx=3)
        ttk.Button(btns, text="Bersihkan Form", style="Ghost.TButton", command=self.clear_form).pack(side="left", padx=3)
        ttk.Button(btns, text="Hapus", style="Danger.TButton", command=self.delete).pack(side="left", padx=3)
        ttk.Label(btns, text="(* wajib diisi)").pack(side="right")

    # ------------------------- Data -------------------------
    def _load_alumni_options(self):
        rows = db.fetch_all("SELECT id_alumni, nis, nama FROM alumni ORDER BY nama")
        options = [f"{r['id_alumni']} - {r['nama']} ({r['nis']})" for r in rows]
        for f in self.fields:
            if f.get("type") == "alumni":
                self.inputs[f["col"]]["values"] = options

    def refresh(self):
        try:
            self._load_alumni_options()
            sql = f"SELECT * FROM ({self.list_sql}) AS t"
            params = []
            keyword = self.search_var.get().strip()
            if keyword:
                cols = ", ".join(f"`{c[0]}`" for c in self.columns)
                sql += f" WHERE CONCAT_WS(' ', {cols}) LIKE %s"
                params.append(f"%{keyword}%")
            sql += " ORDER BY id DESC"
            rows = db.fetch_all(sql, params)
        except mysql.connector.Error as e:
            messagebox.showerror("Database", f"Gagal memuat data:\n{e}")
            return
        self.tree.delete(*self.tree.get_children())
        for i, r in enumerate(rows):
            values = ["" if r[c[0]] is None else r[c[0]] for c in self.columns]
            self.tree.insert("", "end", iid=str(r["id"]), values=values,
                             tags=("odd",) if i % 2 else ())

    def _reset_search(self):
        self.search_var.set("")
        self.refresh()

    def _on_select(self, _event=None):
        sel = self.tree.selection()
        if not sel:
            return
        rid = int(sel[0])
        rows = db.fetch_all(f"SELECT * FROM {self.table} WHERE {self.pk} = %s", (rid,))
        if not rows:
            return
        self.selected_id = rid
        for f in self.fields:
            self._set_value(f, rows[0].get(f["col"]))

    def _set_value(self, f, val):
        w = self.inputs[f["col"]]
        if f.get("type") == "alumni":
            match = [v for v in w["values"] if v.startswith(f"{val} - ")]
            w.set(match[0] if match else "")
        elif f.get("type") == "combo":
            w.set("" if val is None else str(val))
        else:
            w.delete(0, tk.END)
            w.insert(0, "" if val is None else str(val))

    # ------------------------- Aksi -------------------------
    def clear_form(self):
        self.selected_id = None
        self.tree.selection_remove(*self.tree.selection())
        for f in self.fields:
            self._set_value(f, None)

    def _collect(self):
        data = {}
        for f in self.fields:
            raw = self.inputs[f["col"]].get().strip()
            if not raw:
                if f.get("required"):
                    messagebox.showwarning("Validasi", f"{f['label']} wajib diisi.")
                    return None
                data[f["col"]] = None
                continue
            kind = f.get("type", "text")
            try:
                if kind == "int":
                    raw = int(raw)
                elif kind == "date":
                    datetime.strptime(raw, "%Y-%m-%d")
                elif kind == "alumni":
                    raw = int(raw.split(" - ")[0])
            except ValueError:
                msg = ("harus berupa angka" if kind == "int"
                       else "harus berformat YYYY-MM-DD")
                messagebox.showwarning("Validasi", f"{f['label']} {msg}.")
                return None
            data[f["col"]] = raw
        return data

    def save(self):
        data = self._collect()
        if data is None:
            return
        cols = list(data)
        try:
            if self.selected_id is None:
                placeholders = ", ".join(["%s"] * len(cols))
                db.execute(
                    f"INSERT INTO {self.table} ({', '.join(cols)}) VALUES ({placeholders})",
                    list(data.values()),
                )
            else:
                sets = ", ".join(f"{c} = %s" for c in cols)
                db.execute(
                    f"UPDATE {self.table} SET {sets} WHERE {self.pk} = %s",
                    list(data.values()) + [self.selected_id],
                )
        except mysql.connector.Error as e:
            messagebox.showerror("Database", f"Data gagal disimpan:\n{e}")
            return
        messagebox.showinfo("Berhasil", "Data berhasil disimpan.")
        self.clear_form()
        self.refresh()

    def delete(self):
        if self.role != "admin":
            messagebox.showwarning("Akses ditolak", "Hanya admin yang boleh menghapus data.")
            return
        if self.selected_id is None:
            messagebox.showwarning("Hapus", "Pilih data pada tabel terlebih dahulu.")
            return
        if not messagebox.askyesno("Konfirmasi", "Yakin ingin menghapus data ini?"):
            return
        try:
            db.execute(f"DELETE FROM {self.table} WHERE {self.pk} = %s", (self.selected_id,))
        except mysql.connector.Error as e:
            messagebox.showerror("Database", f"Data gagal dihapus:\n{e}")
            return
        self.clear_form()
        self.refresh()
