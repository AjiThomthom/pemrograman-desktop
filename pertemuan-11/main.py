from datetime import datetime
import math
import os
import re
import sqlite3
import sys

from PySide6.QtCore import QPointF, QSize, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QIcon, QPainter, QPainterPath, QPen, QPixmap
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QComboBox,
    QDialog,
    QFrame,
    QGraphicsDropShadowEffect,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

import database as db


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOGO_PATH = os.path.join(BASE_DIR, "images", "logo.png")

DAFTAR_PRODI = [
    "Teknik Informatika",
    "Sistem Informasi",
    "Teknik Industri",
    "Manajemen",
]
DAFTAR_STATUS = ["Aktif", "Cuti", "Lulus"]


def buat_ikon_tema(mode_gelap=False):
    """Membuat ikon vektor (Bulan untuk Mode Gelap, Matahari untuk Mode Terang)."""
    size = 20
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.transparent)

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)

    if mode_gelap:
        warna = QColor("#FDE047")
        painter.setPen(QPen(warna, 1.8, Qt.SolidLine, Qt.RoundCap))
        painter.setBrush(warna)
        center = QPointF(size / 2, size / 2)
        painter.drawEllipse(center, 3.8, 3.8)

        for sudut in range(0, 360, 45):
            rad = math.radians(sudut)
            p1 = QPointF(center.x() + 6.2 * math.cos(rad), center.y() + 6.2 * math.sin(rad))
            p2 = QPointF(center.x() + 8.4 * math.cos(rad), center.y() + 8.4 * math.sin(rad))
            painter.drawLine(p1, p2)
    else:
        warna = QColor("#F8FAFC")
        painter.setPen(Qt.NoPen)
        painter.setBrush(warna)

        bulan = QPainterPath()
        bulan.addEllipse(3.5, 3.0, 13.0, 13.0)
        potongan = QPainterPath()
        potongan.addEllipse(7.8, 1.8, 11.5, 11.5)
        sabit = bulan.subtracted(potongan)
        painter.drawPath(sabit)

    painter.end()
    return QIcon(pixmap)


def buat_ikon_log():
    """Membuat ikon vektor dokumen/terminal untuk tombol Lihat Log."""
    size = 20
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.transparent)

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)

    pen = QPen(QColor("#F8FAFC"), 1.7, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
    painter.setPen(pen)
    painter.setBrush(Qt.NoBrush)

    painter.drawRoundedRect(3, 2, 14, 16, 2.5, 2.5)
    painter.drawLine(6, 7, 14, 7)
    painter.drawLine(6, 10.5, 14, 10.5)
    painter.drawLine(6, 14, 11, 14)

    painter.end()
    return QIcon(pixmap)


class LogAktivitasDialog(QDialog):
    """Dialog terpisah untuk menampilkan riwayat log aktivitas & transaksi database."""

    def __init__(self, log_entries, dark_mode=False, on_clear_callback=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Log Aktivitas & Transaksi Database")
        self.resize(680, 420)
        self.setMinimumSize(540, 340)
        self.on_clear_callback = on_clear_callback

        if os.path.exists(LOGO_PATH):
            self.setWindowIcon(QIcon(LOGO_PATH))

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(12)

        lbl_judul = QLabel("Riwayat Log Sistem, Validasi & Transaksi SQLite")
        lbl_judul.setObjectName("DialogTitle")
        layout.addWidget(lbl_judul)

        self.text_log = QTextEdit()
        self.text_log.setReadOnly(True)
        self.text_log.setPlainText(
            "\n".join(log_entries) if log_entries else "Belum ada aktivitas tercatat."
        )
        layout.addWidget(self.text_log)

        btn_row = QHBoxLayout()
        btn_row.addStretch()

        btn_bersihkan = QPushButton("Bersihkan Log")
        btn_bersihkan.setObjectName("BtnDanger")
        btn_bersihkan.setCursor(Qt.PointingHandCursor)
        btn_bersihkan.clicked.connect(self._bersihkan)

        btn_tutup = QPushButton("Tutup")
        btn_tutup.setObjectName("BtnSecondary")
        btn_tutup.setCursor(Qt.PointingHandCursor)
        btn_tutup.clicked.connect(self.accept)

        btn_row.addWidget(btn_bersihkan)
        btn_row.addWidget(btn_tutup)
        layout.addLayout(btn_row)

        self._terapkan_tema_dialog(dark_mode)

    def _bersihkan(self):
        self.text_log.clear()
        if callable(self.on_clear_callback):
            self.on_clear_callback()
        self.text_log.setPlainText("Log aktivitas telah dibersihkan.")

    def _terapkan_tema_dialog(self, dark_mode):
        if dark_mode:
            bg = "#0F172A"
            box_bg = "#1E293B"
            text_fg = "#E2E8F0"
            border = "#334155"
        else:
            bg = "#F8FAFC"
            box_bg = "#FFFFFF"
            text_fg = "#0F172A"
            border = "#CBD5E1"

        self.setStyleSheet(
            f"""
            QDialog {{
                background-color: {bg};
                color: {text_fg};
                font-family: "Segoe UI", sans-serif;
            }}
            QLabel#DialogTitle {{
                color: {text_fg};
                font-size: 15px;
                font-weight: bold;
            }}
            QTextEdit {{
                background-color: {box_bg};
                color: {text_fg};
                border: 1px solid {border};
                border-radius: 8px;
                padding: 10px;
                font-family: "Consolas", "Courier New", monospace;
                font-size: 12px;
            }}
            QPushButton {{
                border-radius: 6px;
                padding: 7px 14px;
                font-weight: bold;
            }}
            QPushButton#BtnDanger {{
                background-color: #DC2626;
                color: #FFFFFF;
            }}
            QPushButton#BtnDanger:hover {{
                background-color: #B91C1C;
            }}
            QPushButton#BtnSecondary {{
                background-color: #64748B;
                color: #FFFFFF;
            }}
            QPushButton#BtnSecondary:hover {{
                background-color: #475569;
            }}
            """
        )


class AplikasiMahasiswaWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Sistem Manajemen Data Mahasiswa • Challenge Pertemuan 12")
        self.resize(1200, 680)
        self.setMinimumSize(1040, 600)

        if os.path.exists(LOGO_PATH):
            self.setWindowIcon(QIcon(LOGO_PATH))

        self.selected_id = None
        self.dark_mode = False
        self.log_history = []

        # Timer debouncing 300 ms untuk Live Search
        self.search_timer = QTimer(self)
        self.search_timer.setSingleShot(True)
        self.search_timer.setInterval(300)
        self.search_timer.timeout.connect(self.muat_data)

        self._bangun_antarmuka()
        self._terapkan_tema()
        self._inisialisasi_database()

    def _catat_log(self, kategori, pesan):
        """Menyimpan log ke memori tanpa menampilkannya di layar utama."""
        waktu = datetime.now().strftime("%H:%M:%S")
        self.log_history.append(f"[{waktu}] [{kategori}] {pesan}")

    def _bangun_antarmuka(self):
        central_widget = QWidget()
        central_widget.setObjectName("CentralWidget")
        self.setCentralWidget(central_widget)

        root_layout = QVBoxLayout(central_widget)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # ================= HEADER BANNER =================
        header_frame = QFrame()
        header_frame.setObjectName("HeaderBanner")
        header_layout = QHBoxLayout(header_frame)
        header_layout.setContentsMargins(24, 14, 24, 14)
        header_layout.setSpacing(16)

        # Medallion Logo (images/logo.png)
        if os.path.exists(LOGO_PATH):
            logo_badge = QFrame()
            logo_badge.setObjectName("LogoMedallion")
            logo_badge.setFixedSize(54, 54)

            shadow = QGraphicsDropShadowEffect(self)
            shadow.setBlurRadius(16)
            shadow.setOffset(0, 3)
            shadow.setColor(QColor(0, 0, 0, 95))
            logo_badge.setGraphicsEffect(shadow)

            logo_inner = QVBoxLayout(logo_badge)
            logo_inner.setContentsMargins(6, 6, 6, 6)

            lbl_logo = QLabel()
            lbl_logo.setAlignment(Qt.AlignCenter)
            lbl_logo.setStyleSheet("background: transparent;")
            pixmap_logo = QPixmap(LOGO_PATH).scaled(
                40, 40, Qt.KeepAspectRatio, Qt.SmoothTransformation
            )
            lbl_logo.setPixmap(pixmap_logo)
            logo_inner.addWidget(lbl_logo)
            header_layout.addWidget(logo_badge)

        title_box = QVBoxLayout()
        title_box.setSpacing(3)

        lbl_title = QLabel("Sistem Data Mahasiswa • CRUD Andal & Tervalidasi")
        lbl_title.setObjectName("HeaderTitle")
        lbl_subtitle = QLabel(
            "Pemrograman Visual (Desktop) • S1 Teknik Informatika • Universitas Pelita Bangsa"
        )
        lbl_subtitle.setObjectName("HeaderSubtitle")

        title_box.addWidget(lbl_title)
        title_box.addWidget(lbl_subtitle)

        # Tombol Lihat Log di samping Ganti Tema
        self.btn_log = QPushButton("  Lihat Log")
        self.btn_log.setObjectName("HeaderPillButton")
        self.btn_log.setIcon(buat_ikon_log())
        self.btn_log.setIconSize(QSize(17, 17))
        self.btn_log.setCursor(Qt.PointingHandCursor)
        self.btn_log.clicked.connect(self.buka_dialog_log)

        self.btn_tema = QPushButton("  Mode Gelap")
        self.btn_tema.setObjectName("HeaderPillButton")
        self.btn_tema.setIcon(buat_ikon_tema(mode_gelap=False))
        self.btn_tema.setIconSize(QSize(18, 18))
        self.btn_tema.setCursor(Qt.PointingHandCursor)
        self.btn_tema.clicked.connect(self.toggle_tema)

        header_layout.addLayout(title_box)
        header_layout.addStretch()
        header_layout.addWidget(self.btn_log)
        header_layout.addWidget(self.btn_tema)

        root_layout.addWidget(header_frame)

        # ================= KONTEN UTAMA =================
        content_widget = QWidget()
        content_layout = QHBoxLayout(content_widget)
        content_layout.setContentsMargins(20, 20, 20, 16)
        content_layout.setSpacing(18)

        # ---------- PANEL KIRI: FORM INPUT ----------
        card_form = QFrame()
        card_form.setObjectName("Card")
        card_form.setFixedWidth(360)
        form_layout = QVBoxLayout(card_form)
        form_layout.setContentsMargins(22, 22, 22, 22)
        form_layout.setSpacing(12)

        lbl_form_title = QLabel("Form Data Mahasiswa")
        lbl_form_title.setObjectName("SectionTitle")
        form_layout.addWidget(lbl_form_title)

        # NIM
        form_layout.addWidget(self._buat_label_field("NIM (9 Digit Angka) *"))
        self.input_nim = QLineEdit()
        self.input_nim.setPlaceholderText("Contoh: 312410356")
        self.input_nim.setMaxLength(15)
        form_layout.addWidget(self.input_nim)

        # Nama
        form_layout.addWidget(self._buat_label_field("Nama Lengkap *"))
        self.input_nama = QLineEdit()
        self.input_nama.setPlaceholderText("Masukkan nama lengkap...")
        form_layout.addWidget(self.input_nama)

        # Program Studi
        form_layout.addWidget(self._buat_label_field("Program Studi *"))
        self.combo_prodi = QComboBox()
        self.combo_prodi.addItems(DAFTAR_PRODI)
        form_layout.addWidget(self.combo_prodi)

        # Status
        form_layout.addWidget(self._buat_label_field("Status Mahasiswa *"))
        self.combo_status = QComboBox()
        self.combo_status.addItems(DAFTAR_STATUS)
        form_layout.addWidget(self.combo_status)

        # Nilai
        form_layout.addWidget(self._buat_label_field("Nilai Akhir (0 - 100) *"))
        self.input_nilai = QLineEdit()
        self.input_nilai.setPlaceholderText("Contoh: 85 atau 88.5")
        form_layout.addWidget(self.input_nilai)

        form_layout.addSpacing(10)

        # Grid Tombol CRUD
        btn_grid = QGridLayout()
        btn_grid.setSpacing(10)

        self.btn_simpan = QPushButton("Simpan Baru")
        self.btn_simpan.setObjectName("BtnSuccess")
        self.btn_simpan.setCursor(Qt.PointingHandCursor)
        self.btn_simpan.clicked.connect(self.aksi_simpan)

        self.btn_ubah = QPushButton("Ubah Data")
        self.btn_ubah.setObjectName("BtnPrimary")
        self.btn_ubah.setCursor(Qt.PointingHandCursor)
        self.btn_ubah.clicked.connect(self.aksi_ubah)

        self.btn_hapus = QPushButton("Hapus Data")
        self.btn_hapus.setObjectName("BtnDanger")
        self.btn_hapus.setCursor(Qt.PointingHandCursor)
        self.btn_hapus.clicked.connect(self.aksi_hapus)

        self.btn_bersihkan = QPushButton("Bersihkan")
        self.btn_bersihkan.setObjectName("BtnSecondary")
        self.btn_bersihkan.setCursor(Qt.PointingHandCursor)
        self.btn_bersihkan.clicked.connect(self.bersihkan_form)

        btn_grid.addWidget(self.btn_simpan, 0, 0)
        btn_grid.addWidget(self.btn_ubah, 0, 1)
        btn_grid.addWidget(self.btn_hapus, 1, 0)
        btn_grid.addWidget(self.btn_bersihkan, 1, 1)
        form_layout.addLayout(btn_grid)

        form_layout.addStretch()
        content_layout.addWidget(card_form)

        # ---------- PANEL KANAN: SEARCH, FILTER & TABEL ----------
        card_table = QFrame()
        card_table.setObjectName("Card")
        table_layout = QVBoxLayout(card_table)
        table_layout.setContentsMargins(20, 20, 20, 20)
        table_layout.setSpacing(12)

        lbl_table_title = QLabel("Pencarian Real-Time, Filter & Daftar Mahasiswa")
        lbl_table_title.setObjectName("SectionTitle")
        table_layout.addWidget(lbl_table_title)

        # Baris Live Search
        search_bar = QHBoxLayout()
        search_bar.setSpacing(10)

        lbl_search = QLabel("Cari Data:")
        lbl_search.setObjectName("FieldLabel")
        self.input_search = QLineEdit()
        self.input_search.setPlaceholderText(
            "Ketik NIM, Nama, atau Program Studi untuk mencari secara real-time..."
        )
        self.input_search.setClearButtonEnabled(True)
        self.input_search.textChanged.connect(self.on_search_changed)

        search_bar.addWidget(lbl_search)
        search_bar.addWidget(self.input_search)
        table_layout.addLayout(search_bar)

        # Baris Filter (>= 2 Filter + Tombol Reset)
        filter_panel = QFrame()
        filter_panel.setObjectName("FilterPanel")
        filter_layout = QHBoxLayout(filter_panel)
        filter_layout.setContentsMargins(12, 10, 12, 10)
        filter_layout.setSpacing(8)

        # Filter 1: Prodi
        filter_layout.addWidget(QLabel("Prodi:"))
        self.filter_prodi = QComboBox()
        self.filter_prodi.addItems(["Semua Prodi"] + DAFTAR_PRODI)
        self.filter_prodi.currentIndexChanged.connect(self.muat_data)
        filter_layout.addWidget(self.filter_prodi)

        # Filter 2: Status
        filter_layout.addWidget(QLabel("Status:"))
        self.filter_status = QComboBox()
        self.filter_status.addItems(["Semua Status"] + DAFTAR_STATUS)
        self.filter_status.currentIndexChanged.connect(self.muat_data)
        filter_layout.addWidget(self.filter_status)

        # Filter 3: Rentang Nilai
        filter_layout.addWidget(QLabel("Nilai:"))
        self.filter_nilai_min = QLineEdit()
        self.filter_nilai_min.setPlaceholderText("Min")
        self.filter_nilai_min.setFixedWidth(56)
        self.filter_nilai_min.returnPressed.connect(self.muat_data)
        filter_layout.addWidget(self.filter_nilai_min)

        filter_layout.addWidget(QLabel("-"))
        self.filter_nilai_max = QLineEdit()
        self.filter_nilai_max.setPlaceholderText("Max")
        self.filter_nilai_max.setFixedWidth(56)
        self.filter_nilai_max.returnPressed.connect(self.muat_data)
        filter_layout.addWidget(self.filter_nilai_max)

        self.btn_terapkan = QPushButton("Terapkan")
        self.btn_terapkan.setObjectName("BtnInfo")
        self.btn_terapkan.setCursor(Qt.PointingHandCursor)
        self.btn_terapkan.clicked.connect(self.muat_data)
        filter_layout.addWidget(self.btn_terapkan)

        self.btn_reset = QPushButton("Reset Filter")
        self.btn_reset.setObjectName("BtnSecondary")
        self.btn_reset.setCursor(Qt.PointingHandCursor)
        self.btn_reset.clicked.connect(self.reset_filter)
        filter_layout.addWidget(self.btn_reset)

        table_layout.addWidget(filter_panel)

        # Tabel QTableWidget
        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(
            ["ID", "NIM", "Nama Lengkap", "Program Studi", "Status", "Nilai"]
        )
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(34)

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeToContents)

        self.table.itemSelectionChanged.connect(self.on_pilih_baris)
        table_layout.addWidget(self.table)

        content_layout.addWidget(card_table, stretch=1)
        root_layout.addWidget(content_widget, stretch=1)

        # ================= FOOTER KREDIT =================
        footer_frame = QFrame()
        footer_frame.setObjectName("FooterBar")
        footer_layout = QHBoxLayout(footer_frame)
        footer_layout.setContentsMargins(24, 9, 24, 9)

        lbl_footer = QLabel(
            "Aplikasi dibuat oleh AjiThomthom • Pemrograman Visual (Desktop) • S1 Teknik Informatika © 2026"
        )
        lbl_footer.setObjectName("FooterText")
        lbl_footer.setAlignment(Qt.AlignCenter)
        footer_layout.addWidget(lbl_footer)

        root_layout.addWidget(footer_frame)

    def _buat_label_field(self, teks):
        lbl = QLabel(teks)
        lbl.setObjectName("FieldLabel")
        return lbl

    def buka_dialog_log(self):
        dialog = LogAktivitasDialog(
            log_entries=self.log_history,
            dark_mode=self.dark_mode,
            on_clear_callback=self.log_history.clear,
            parent=self,
        )
        dialog.exec()

    # ================= TEMA LIGHT / DARK MODE =================
    def toggle_tema(self):
        self.dark_mode = not self.dark_mode
        self.btn_tema.setText("  Mode Terang" if self.dark_mode else "  Mode Gelap")
        self.btn_tema.setIcon(buat_ikon_tema(mode_gelap=self.dark_mode))
        self._terapkan_tema()
        self.muat_data()
        self._catat_log(
            "TEMA", f"Beralih ke {'Mode Gelap' if self.dark_mode else 'Mode Terang'}."
        )

    def _terapkan_tema(self):
        if self.dark_mode:
            bg_main = "#0F172A"
            bg_card = "#1E293B"
            bg_sub = "#0B1120"
            border_color = "#334155"
            text_primary = "#F8FAFC"
            text_secondary = "#94A3B8"
            input_bg = "#0F172A"
            alt_row = "#172033"
        else:
            bg_main = "#F1F5F9"
            bg_card = "#FFFFFF"
            bg_sub = "#F8FAFC"
            border_color = "#CBD5E1"
            text_primary = "#0F172A"
            text_secondary = "#475569"
            input_bg = "#FFFFFF"
            alt_row = "#F8FAFC"

        self.setStyleSheet(
            f"""
            QWidget#CentralWidget {{
                background-color: {bg_main};
                color: {text_primary};
                font-family: "Segoe UI", sans-serif;
                font-size: 13px;
            }}
            QFrame#HeaderBanner {{
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 #1E1B4B, stop:0.5 #312E81, stop:1 #065F46
                );
            }}
            QFrame#LogoMedallion {{
                background: qradialgradient(
                    cx:0.5, cy:0.5, radius:0.5, fx:0.5, fy:0.5,
                    stop:0 #FFFFFF, stop:0.78 #F8FAFC, stop:1 #DBEAFE
                );
                border: 2px solid rgba(255, 255, 255, 0.72);
                border-radius: 27px;
            }}
            QLabel#HeaderTitle {{
                color: #FFFFFF;
                font-size: 18px;
                font-weight: bold;
            }}
            QLabel#HeaderSubtitle {{
                color: #CBD5E1;
                font-size: 12px;
            }}
            QPushButton#HeaderPillButton {{
                background-color: rgba(15, 23, 42, 0.35);
                color: #FFFFFF;
                border: 1px solid rgba(255, 255, 255, 0.32);
                border-radius: 18px;
                padding: 8px 16px;
                font-weight: 600;
            }}
            QPushButton#HeaderPillButton:hover {{
                background-color: rgba(255, 255, 255, 0.22);
                border: 1px solid rgba(255, 255, 255, 0.55);
            }}
            QFrame#Card {{
                background-color: {bg_card};
                border: 1px solid {border_color};
                border-radius: 10px;
            }}
            QFrame#FilterPanel {{
                background-color: {bg_sub};
                border: 1px solid {border_color};
                border-radius: 8px;
            }}
            QLabel#SectionTitle {{
                color: {text_primary};
                font-size: 15px;
                font-weight: bold;
                padding-bottom: 4px;
            }}
            QLabel#FieldLabel {{
                color: {text_secondary};
                font-weight: 600;
                font-size: 12px;
            }}
            QLabel {{
                color: {text_primary};
            }}
            QLineEdit, QComboBox {{
                background-color: {input_bg};
                color: {text_primary};
                border: 1px solid {border_color};
                border-radius: 6px;
                padding: 8px 10px;
            }}
            QLineEdit:focus, QComboBox:focus {{
                border: 1.5px solid #4F46E5;
            }}
            QComboBox QAbstractItemView {{
                background-color: {bg_card};
                color: {text_primary};
                selection-background-color: #4F46E5;
                selection-color: #FFFFFF;
            }}
            QPushButton {{
                border-radius: 6px;
                padding: 9px 12px;
                font-weight: bold;
            }}
            QPushButton#BtnSuccess {{
                background-color: #059669;
                color: #FFFFFF;
            }}
            QPushButton#BtnSuccess:hover {{
                background-color: #047857;
            }}
            QPushButton#BtnPrimary {{
                background-color: #4F46E5;
                color: #FFFFFF;
            }}
            QPushButton#BtnPrimary:hover {{
                background-color: #4338CA;
            }}
            QPushButton#BtnDanger {{
                background-color: #DC2626;
                color: #FFFFFF;
            }}
            QPushButton#BtnDanger:hover {{
                background-color: #B91C1C;
            }}
            QPushButton#BtnInfo {{
                background-color: #0284C7;
                color: #FFFFFF;
            }}
            QPushButton#BtnInfo:hover {{
                background-color: #0369A1;
            }}
            QPushButton#BtnSecondary {{
                background-color: #64748B;
                color: #FFFFFF;
            }}
            QPushButton#BtnSecondary:hover {{
                background-color: #475569;
            }}
            QTableWidget {{
                background-color: {bg_card};
                alternate-background-color: {alt_row};
                color: {text_primary};
                gridline-color: {border_color};
                border: 1px solid {border_color};
                border-radius: 8px;
                selection-background-color: #4F46E5;
                selection-color: #FFFFFF;
            }}
            QHeaderView::section {{
                background-color: {bg_sub};
                color: {text_primary};
                font-weight: bold;
                padding: 8px;
                border: none;
                border-bottom: 1px solid {border_color};
            }}
            QFrame#FooterBar {{
                background-color: {bg_card};
                border-top: 1px solid {border_color};
            }}
            QLabel#FooterText {{
                color: {text_secondary};
                font-size: 12px;
                font-weight: 500;
            }}
            /* Perbaikan kontras QMessageBox di Mode Terang maupun Mode Gelap */
            QMessageBox {{
                background-color: {bg_card};
            }}
            QMessageBox QLabel {{
                color: {text_primary};
                background-color: transparent;
                font-size: 13px;
            }}
            QMessageBox QPushButton {{
                background-color: #4F46E5;
                color: #FFFFFF;
                border-radius: 6px;
                padding: 6px 18px;
                min-width: 72px;
                font-weight: bold;
            }}
            QMessageBox QPushButton:hover {{
                background-color: #4338CA;
            }}
            """
        )

    # ================= INISIALISASI, SEARCH & FILTER =================
    def _inisialisasi_database(self):
        try:
            db.init_db()
            self._catat_log("DATABASE", "Koneksi ke db/akademik.db berhasil diinisialisasi.")
            self.muat_data()
        except sqlite3.Error as err:
            self._catat_log("ERROR", f"Gagal inisialisasi database: {err}")
            QMessageBox.critical(
                self,
                "Kesalahan Database",
                f"Gagal menginisialisasi database SQLite:\n{err}",
            )

    def on_search_changed(self):
        """Menjalankan timer debouncing 300 ms saat teks pencarian berubah."""
        self.search_timer.start()

    def _ambil_filter_nilai(self):
        teks_min = self.filter_nilai_min.text().strip().replace(",", ".")
        teks_max = self.filter_nilai_max.text().strip().replace(",", ".")

        nilai_min = None
        nilai_max = None

        if teks_min:
            try:
                nilai_min = float(teks_min)
            except ValueError:
                raise ValueError("Filter Nilai Minimum harus berupa angka!")

        if teks_max:
            try:
                nilai_max = float(teks_max)
            except ValueError:
                raise ValueError("Filter Nilai Maksimum harus berupa angka!")

        if nilai_min is not None and nilai_max is not None and nilai_min > nilai_max:
            raise ValueError("Nilai Minimum tidak boleh lebih besar dari Nilai Maksimum!")

        return nilai_min, nilai_max

    def muat_data(self):
        """Memuat ulang tabel berdasarkan kombinasi live search dan seluruh filter."""
        try:
            nilai_min, nilai_max = self._ambil_filter_nilai()
            keyword = " ".join(self.input_search.text().strip().split())
            prodi = self.filter_prodi.currentText()
            status = self.filter_status.currentText()

            hasil = db.cari_dan_filter_mahasiswa(
                keyword=keyword,
                prodi=prodi,
                status=status,
                nilai_min=nilai_min,
                nilai_max=nilai_max,
            )
        except ValueError as err:
            self._catat_log("VALIDASI", f"Filter tidak valid: {err}")
            QMessageBox.warning(self, "Filter Tidak Valid", str(err))
            return
        except sqlite3.Error as err:
            self._catat_log("ERROR", f"Query gagal: {err}")
            QMessageBox.critical(
                self, "Error Query", f"Gagal membaca data dari database:\n{err}"
            )
            return

        self.table.setRowCount(0)

        for row_idx, row_data in enumerate(hasil):
            id_mhs, nim, nama, prodi_val, status_val, nilai_val = row_data
            nilai_str = f"{nilai_val:.2f}".rstrip("0").rstrip(".")

            self.table.insertRow(row_idx)
            items = [
                QTableWidgetItem(str(id_mhs)),
                QTableWidgetItem(nim),
                QTableWidgetItem(nama),
                QTableWidgetItem(prodi_val),
                QTableWidgetItem(status_val),
                QTableWidgetItem(nilai_str),
            ]

            for col_idx, item in enumerate(items):
                if col_idx in (0, 1, 3, 4, 5):
                    item.setTextAlignment(Qt.AlignCenter)
                else:
                    item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)

                if col_idx == 4:
                    font_bold = QFont()
                    font_bold.setBold(True)
                    item.setFont(font_bold)
                    if status_val == "Aktif":
                        item.setForeground(QColor("#10B981"))
                    elif status_val == "Cuti":
                        item.setForeground(QColor("#F59E0B"))
                    else:
                        item.setForeground(QColor("#6366F1"))

                self.table.setItem(row_idx, col_idx, item)

        self._catat_log(
            "QUERY",
            f"Memuat {len(hasil)} baris (search='{keyword}', prodi='{prodi}', status='{status}').",
        )

    def reset_filter(self):
        """Mengembalikan pencarian dan semua filter ke posisi awal."""
        self.search_timer.stop()
        self.input_search.blockSignals(True)
        self.input_search.clear()
        self.input_search.blockSignals(False)

        self.filter_prodi.blockSignals(True)
        self.filter_prodi.setCurrentIndex(0)
        self.filter_prodi.blockSignals(False)

        self.filter_status.blockSignals(True)
        self.filter_status.setCurrentIndex(0)
        self.filter_status.blockSignals(False)

        self.filter_nilai_min.clear()
        self.filter_nilai_max.clear()

        self._catat_log("FILTER", "Semua filter dan pencarian di-reset ke kondisi awal.")
        self.muat_data()

    # ================= SANITIZATION & VALIDASI INPUT =================
    def _sanitasi_dan_validasi_form(self):
        nim = self.input_nim.text().strip()
        nama = " ".join(self.input_nama.text().strip().split()).title()
        prodi = self.combo_prodi.currentText().strip()
        status = self.combo_status.currentText().strip()
        nilai_str = self.input_nilai.text().strip().replace(",", ".")

        if not nim or not nama or not prodi or not status or not nilai_str:
            raise ValueError("Semua kolom bertanda (*) wajib diisi dan tidak boleh kosong!")

        if not re.fullmatch(r"\d{9}", nim):
            raise ValueError(
                "Format NIM tidak valid!\nNIM harus terdiri dari tepat 9 digit angka (contoh: 312410356)."
            )

        if not re.fullmatch(r"[A-Za-z\s.'-]+", nama) or len(nama) < 2:
            raise ValueError(
                "Format Nama tidak valid!\nNama minimal 2 karakter dan tidak boleh mengandung angka/simbol."
            )

        try:
            nilai = float(nilai_str)
        except ValueError:
            raise ValueError("Nilai harus berupa angka yang valid (contoh: 85 atau 88.5)!")

        if nilai < 0 or nilai > 100:
            raise ValueError("Aturan Bisnis: Nilai harus berada pada rentang 0 sampai 100!")

        self.input_nim.setText(nim)
        self.input_nama.setText(nama)

        return nim, nama, prodi, status, nilai

    # ================= OPERASI CRUD DENGAN ROLLBACK =================
    def aksi_simpan(self):
        try:
            nim, nama, prodi, status, nilai = self._sanitasi_dan_validasi_form()

            if db.cek_nim_duplikat(nim):
                self._catat_log("DUPLIKAT", f"Penolakan simpan: NIM '{nim}' sudah terdaftar.")
                QMessageBox.warning(
                    self,
                    "Data Duplikat",
                    f"NIM '{nim}' sudah terdaftar di database!\nGunakan NIM yang berbeda.",
                )
                return

            db.tambah_mahasiswa(nim, nama, prodi, status, nilai)
        except ValueError as err:
            self._catat_log("VALIDASI", f"Simpan ditolak: {str(err).splitlines()[0]}")
            QMessageBox.warning(self, "Validasi Input", str(err))
        except sqlite3.IntegrityError:
            self._catat_log("ROLLBACK", f"Constraint UNIQUE gagal saat INSERT NIM '{nim}'.")
            QMessageBox.critical(
                self,
                "Gagal Menyimpan (Duplikat)",
                "Data gagal disimpan karena NIM sudah terdaftar (Constraint UNIQUE). Transaksi di-rollback.",
            )
        except sqlite3.Error as err:
            self._catat_log("ROLLBACK", f"Error database saat INSERT: {err}")
            QMessageBox.critical(
                self,
                "Error Database",
                f"Terjadi kesalahan database saat menyimpan data. Transaksi dibatalkan:\n{err}",
            )
        except Exception as err:
            self._catat_log("ERROR", f"Error tidak terduga saat INSERT: {err}")
            QMessageBox.critical(self, "Error Tidak Terduga", f"Terjadi kesalahan:\n{err}")
        else:
            self._catat_log("COMMIT", f"INSERT berhasil untuk NIM {nim} ({nama}).")
            QMessageBox.information(
                self, "Berhasil", f"Data mahasiswa '{nama}' berhasil disimpan!"
            )
            self.bersihkan_form()
            self.muat_data()

    def aksi_ubah(self):
        if self.selected_id is None:
            self._catat_log("VALIDASI", "Ubah data gagal: belum memilih baris tabel.")
            QMessageBox.warning(
                self,
                "Belum Memilih Data",
                "Pilih salah satu baris data pada tabel terlebih dahulu sebelum mengubah data.",
            )
            return

        try:
            nim, nama, prodi, status, nilai = self._sanitasi_dan_validasi_form()

            if db.cek_nim_duplikat(nim, exclude_id=self.selected_id):
                self._catat_log(
                    "DUPLIKAT", f"Penolakan ubah: NIM '{nim}' bentrok dengan data lain."
                )
                QMessageBox.warning(
                    self,
                    "Data Duplikat",
                    f"NIM '{nim}' sudah digunakan oleh mahasiswa lain!",
                )
                return

            db.ubah_mahasiswa(self.selected_id, nim, nama, prodi, status, nilai)
        except ValueError as err:
            self._catat_log("VALIDASI", f"Ubah ditolak: {str(err).splitlines()[0]}")
            QMessageBox.warning(self, "Validasi / Data Tidak Ditemukan", str(err))
        except sqlite3.IntegrityError:
            self._catat_log("ROLLBACK", f"Constraint UNIQUE gagal saat UPDATE ID {self.selected_id}.")
            QMessageBox.critical(
                self,
                "Gagal Mengubah",
                "NIM bentrok dengan data yang sudah ada. Perubahan di-rollback.",
            )
        except sqlite3.Error as err:
            self._catat_log("ROLLBACK", f"Error database saat UPDATE: {err}")
            QMessageBox.critical(
                self,
                "Error Database",
                f"Gagal memperbarui data. Transaksi dibatalkan:\n{err}",
            )
        except Exception as err:
            self._catat_log("ERROR", f"Error tidak terduga saat UPDATE: {err}")
            QMessageBox.critical(self, "Error Tidak Terduga", f"Terjadi kesalahan:\n{err}")
        else:
            self._catat_log("COMMIT", f"UPDATE berhasil untuk ID {self.selected_id} ({nama}).")
            QMessageBox.information(
                self, "Berhasil", f"Data mahasiswa '{nama}' berhasil diperbarui!"
            )
            self.bersihkan_form()
            self.muat_data()

    def aksi_hapus(self):
        if self.selected_id is None:
            self._catat_log("VALIDASI", "Hapus data gagal: belum memilih baris tabel.")
            QMessageBox.warning(
                self,
                "Belum Memilih Data",
                "Pilih salah satu baris data pada tabel terlebih dahulu sebelum menghapus data.",
            )
            return

        nama_target = self.input_nama.text().strip() or f"ID {self.selected_id}"
        konfirmasi = QMessageBox.question(
            self,
            "Konfirmasi Hapus",
            f"Apakah Anda yakin ingin menghapus data mahasiswa:\n'{nama_target}'?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if konfirmasi != QMessageBox.Yes:
            self._catat_log("BATAL", f"Penghapusan data '{nama_target}' dibatalkan pengguna.")
            return

        try:
            id_dihapus = self.selected_id
            db.hapus_mahasiswa(id_dihapus)
        except ValueError as err:
            self._catat_log("ROLLBACK", f"Hapus gagal: {err}")
            QMessageBox.warning(self, "Data Tidak Ditemukan", str(err))
        except sqlite3.Error as err:
            self._catat_log("ROLLBACK", f"Error database saat DELETE: {err}")
            QMessageBox.critical(
                self,
                "Error Database",
                f"Gagal menghapus data. Transaksi dibatalkan:\n{err}",
            )
        except Exception as err:
            self._catat_log("ERROR", f"Error tidak terduga saat DELETE: {err}")
            QMessageBox.critical(self, "Error Tidak Terduga", f"Terjadi kesalahan:\n{err}")
        else:
            self._catat_log("COMMIT", f"DELETE berhasil untuk ID {id_dihapus} ({nama_target}).")
            QMessageBox.information(
                self, "Berhasil", f"Data '{nama_target}' berhasil dihapus!"
            )
            self.bersihkan_form()
            self.muat_data()

    def on_pilih_baris(self):
        selected_rows = self.table.selectionModel().selectedRows()
        if not selected_rows:
            return

        row = selected_rows[0].row()
        self.selected_id = int(self.table.item(row, 0).text())
        self.input_nim.setText(self.table.item(row, 1).text())
        self.input_nama.setText(self.table.item(row, 2).text())
        self.combo_prodi.setCurrentText(self.table.item(row, 3).text())
        self.combo_status.setCurrentText(self.table.item(row, 4).text())
        self.input_nilai.setText(self.table.item(row, 5).text())

        self._catat_log(
            "PILIH",
            f"Memilih baris ID {self.selected_id}: {self.table.item(row, 1).text()} - {self.table.item(row, 2).text()}.",
        )

    def bersihkan_form(self):
        self.selected_id = None
        self.input_nim.clear()
        self.input_nama.clear()
        self.combo_prodi.setCurrentIndex(0)
        self.combo_status.setCurrentIndex(0)
        self.input_nilai.clear()
        self.table.clearSelection()
        self.input_nim.setFocus()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = AplikasiMahasiswaWindow()
    window.show()
    sys.exit(app.exec())