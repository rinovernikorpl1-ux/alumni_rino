"""Tema tampilan aplikasi (warna, font, gaya tombol & tabel)."""
from tkinter import ttk

PRIMARY = "#1e3a8a"
ACCENT = "#2563eb"
BG = "#f1f5f9"
CARD = "#ffffff"
TEXT = "#0f172a"
MUTED = "#64748b"
STRIPE = "#eef2ff"
FONT = "Segoe UI"
CHART_COLORS = ["#2563eb", "#16a34a", "#f59e0b", "#7c3aed", "#dc2626", "#0891b2"]


def apply_theme(root):
    root.configure(bg=BG)
    s = ttk.Style(root)
    s.theme_use("clam")
    s.configure(".", font=(FONT, 10), background=BG, foreground=TEXT)
    s.configure("TFrame", background=BG)
    s.configure("TLabel", background=BG, foreground=TEXT)
    s.configure("Card.TLabel", background=CARD, foreground=TEXT)

    # Header
    s.configure("Header.TFrame", background=PRIMARY)
    s.configure("Header.TLabel", background=PRIMARY, foreground="white",
                font=(FONT, 16, "bold"))
    s.configure("HeaderSub.TLabel", background=PRIMARY, foreground="#bfdbfe")

    # Kotak form
    s.configure("TLabelframe", background=BG, bordercolor="#cbd5e1")
    s.configure("TLabelframe.Label", background=BG, foreground=PRIMARY,
                font=(FONT, 10, "bold"))

    # Tombol
    for name, bg, hover in [("TButton", ACCENT, "#1d4ed8"),
                            ("Danger.TButton", "#dc2626", "#b91c1c"),
                            ("Ghost.TButton", "#64748b", "#475569")]:
        s.configure(name, background=bg, foreground="white", borderwidth=0,
                    focusthickness=0, padding=(14, 7), font=(FONT, 10, "bold"))
        s.map(name, background=[("active", hover), ("pressed", hover)])

    # Input
    s.configure("TEntry", fieldbackground="white", padding=5, bordercolor="#cbd5e1")
    s.configure("TCombobox", fieldbackground="white", padding=4, bordercolor="#cbd5e1")
    s.map("TCombobox", fieldbackground=[("readonly", "white")])

    # Tabel
    s.configure("Treeview", background="white", fieldbackground="white",
                rowheight=28, borderwidth=0, font=(FONT, 10))
    s.configure("Treeview.Heading", background=PRIMARY, foreground="white",
                font=(FONT, 10, "bold"), padding=6, relief="flat")
    s.map("Treeview.Heading", background=[("active", ACCENT)])
    s.map("Treeview", background=[("selected", ACCENT)],
          foreground=[("selected", "white")])

    # Tab
    s.configure("TNotebook", background=BG, borderwidth=0)
    s.configure("TNotebook.Tab", padding=(16, 8), background="#dbe3f0",
                foreground=MUTED, font=(FONT, 10, "bold"))
    s.map("TNotebook.Tab", background=[("selected", CARD)],
          foreground=[("selected", PRIMARY)])
