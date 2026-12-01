"""Query laporan alumni dan fungsi ekspor ke Excel (.xlsx) dan PDF."""
from datetime import datetime

from openpyxl import Workbook
from openpyxl.styles import Font
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

import database as db

# Semua query memakai filter tahun lulus: (%s IS NULL OR a.tahun_lulus = %s)
REPORTS = {
    "Daftar Alumni": """
        SELECT a.nis AS `NIS`, a.nama AS `Nama`, a.jenis_kelamin AS `JK`,
               a.jurusan AS `Jurusan`, a.tahun_lulus AS `Tahun Lulus`,
               a.no_hp AS `No. HP`, a.email AS `Email`
        FROM alumni a
        WHERE (%s IS NULL OR a.tahun_lulus = %s)
        ORDER BY a.tahun_lulus, a.nama""",
    "Alumni Melanjutkan Pendidikan": """
        SELECT a.nama AS `Nama`, a.tahun_lulus AS `Tahun Lulus`,
               d.nama_institusi AS `Institusi`, d.program_studi AS `Program Studi`,
               d.jenjang AS `Jenjang`, d.tahun_masuk AS `Tahun Masuk`, d.status AS `Status`
        FROM pendidikan_lanjutan d JOIN alumni a ON a.id_alumni = d.id_alumni
        WHERE (%s IS NULL OR a.tahun_lulus = %s)
        ORDER BY a.nama""",
    "Alumni Bekerja": """
        SELECT a.nama AS `Nama`, a.tahun_lulus AS `Tahun Lulus`,
               p.nama_perusahaan AS `Perusahaan`, p.jabatan AS `Jabatan`,
               p.bidang_usaha AS `Bidang`, p.kota AS `Kota`,
               p.status_kerja AS `Status`, p.kesesuaian_bidang AS `Kesesuaian`
        FROM pekerjaan p JOIN alumni a ON a.id_alumni = p.id_alumni
        WHERE (%s IS NULL OR a.tahun_lulus = %s)
        ORDER BY a.nama""",
    "Rekap Tracer Study": """
        SELECT a.nama AS `Nama`, a.tahun_lulus AS `Tahun Lulus`,
               t.tahun_survei AS `Tahun Survei`, t.status_saat_ini AS `Status Saat Ini`,
               t.waktu_tunggu_bulan AS `Waktu Tunggu (bln)`,
               t.relevansi_jurusan AS `Relevansi`, t.kepuasan AS `Kepuasan (1-5)`
        FROM tracer_study t JOIN alumni a ON a.id_alumni = t.id_alumni
        WHERE (%s IS NULL OR a.tahun_lulus = %s)
        ORDER BY t.tahun_survei, a.nama""",
    "Jumlah Alumni per Tahun Lulus": """
        SELECT a.tahun_lulus AS `Tahun Lulus`, COUNT(*) AS `Jumlah Alumni`
        FROM alumni a
        WHERE (%s IS NULL OR a.tahun_lulus = %s)
        GROUP BY a.tahun_lulus
        ORDER BY a.tahun_lulus""",
}


def run_report(name, year=None):
    return db.fetch_with_columns(REPORTS[name], (year, year))


def _clean(v):
    return "" if v is None else v


def export_excel(path, title, cols, rows):
    wb = Workbook()
    ws = wb.active
    ws.title = title[:31]
    ws.append(cols)
    for c in ws[1]:
        c.font = Font(bold=True)
    for r in rows:
        ws.append([_clean(v) for v in r])
    for i, col in enumerate(ws.columns, start=1):
        width = max(len(str(c.value)) if c.value is not None else 0 for c in col)
        ws.column_dimensions[ws.cell(row=1, column=i).column_letter].width = min(width + 3, 45)
    wb.save(path)


def export_pdf(path, title, cols, rows):
    doc = SimpleDocTemplate(path, pagesize=landscape(A4),
                            leftMargin=24, rightMargin=24, topMargin=24, bottomMargin=24)
    styles = getSampleStyleSheet()
    data = [cols] + [[str(_clean(v)) for v in r] for r in rows]
    table = Table(data, repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f3a8a")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f1f5f9")]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    doc.build([
        Paragraph(title, styles["Title"]),
        Paragraph(f"Dicetak: {datetime.now():%d-%m-%Y %H:%M}", styles["Normal"]),
        Spacer(1, 12),
        table,
    ])
