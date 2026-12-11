import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_DIR = os.path.join(BASE_DIR, "db")
DB_PATH = os.path.join(DB_DIR, "akademik.db")
OLD_ROOT_DB_PATH = os.path.join(BASE_DIR, "akademik.db")

DATA_MAHASISWA_UTAMA = [
    ("312410317", "Aji Muhamad Nasir", "Teknik Informatika", "Aktif", 88.0),
    ("312210669", "Alea Fajar Ronako", "Teknik Informatika", "Aktif", 85.5),
    ("312210208", "Amalia Azzahra", "Sistem Informasi", "Aktif", 91.0),
    ("312410597", "Anwar Nur Salim", "Teknik Informatika", "Aktif", 84.0),
    ("312410081", "Aril Zuhdiana", "Teknik Informatika", "Aktif", 86.5),
    ("312410297", "Donni Agustian Bintang Pratama", "Teknik Informatika", "Aktif", 87.0),
    ("312410463", "Ferdi Adrian Okta Pratama", "Teknik Informatika", "Aktif", 83.5),
    ("312410668", "Fitri Rayadiani", "Sistem Informasi", "Aktif", 90.0),
    ("312410595", "Ishadi Nurfatih", "Teknik Informatika", "Cuti", 78.0),
    ("312310172", "Leonardus Cakang Nita", "Teknik Informatika", "Aktif", 86.0),
    ("312110556", "Marwan Kurniawan", "Teknik Informatika", "Lulus", 89.5),
    ("312410049", "Mawadah", "Sistem Informasi", "Aktif", 92.0),
    ("312410356", "Megatama Setiaji", "Teknik Informatika", "Aktif", 95.0),
    ("312410579", "Muhammad Turmudzi", "Teknik Informatika", "Aktif", 85.0),
    ("312410677", "Nada Senaider", "Teknik Informatika", "Aktif", 88.5),
    ("312410560", "Risal Mohamad Andriyanto", "Teknik Informatika", "Aktif", 84.5),
    ("312410390", "Ronnan Ghazi Rizqi Akbar", "Teknik Informatika", "Aktif", 87.5),
    ("312410097", "Sheva Cahyana Widiawan", "Teknik Informatika", "Cuti", 79.5),
    ("312410662", "Willi Brando Purba", "Teknik Informatika", "Aktif", 86.0),
    ("312410635", "Yola Destiara", "Sistem Informasi", "Aktif", 91.5),
]


def _hapus_database_lama_permanen():
    """Menghapus permanen database lama di root maupun database yang masih berisi data dummy."""
    os.makedirs(DB_DIR, exist_ok=True)

    # 1. Hapus file akademik.db lama jika berada di luar folder db/
    if os.path.exists(OLD_ROOT_DB_PATH):
        try:
            os.remove(OLD_ROOT_DB_PATH)
        except OSError:
            pass

    # 2. Jika db/akademik.db masih berisi data dummy awal (312310551), hapus permanen agar diganti data baru
    if os.path.exists(DB_PATH):
        berisi_dummy = False
        try:
            conn_cek = sqlite3.connect(DB_PATH)
            cur_cek = conn_cek.cursor()
            cur_cek.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='mahasiswa';"
            )
            if cur_cek.fetchone():
                cur_cek.execute(
                    "SELECT 1 FROM mahasiswa WHERE nim = '312310551' LIMIT 1;"
                )
                if cur_cek.fetchone():
                    berisi_dummy = True
            conn_cek.close()
        except sqlite3.Error:
            berisi_dummy = True

        if berisi_dummy:
            os.remove(DB_PATH)


def get_connection():
    """Membuka koneksi ke SQLite di db/akademik.db dengan kontrol transaksi eksplisit."""
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.isolation_level = None  # Kontrol manual BEGIN / COMMIT / ROLLBACK
    return conn


def init_db():
    """Menyiapkan database utama dan mengisi 20 data mahasiswa jika tabel masih kosong."""
    _hapus_database_lama_permanen()

    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("BEGIN")
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS mahasiswa (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nim TEXT UNIQUE NOT NULL,
                nama TEXT NOT NULL,
                prodi TEXT NOT NULL,
                status TEXT NOT NULL,
                nilai REAL NOT NULL
            );
            """
        )

        cur.execute("SELECT COUNT(*) FROM mahasiswa;")
        if cur.fetchone()[0] == 0:
            cur.executemany(
                """
                INSERT INTO mahasiswa (nim, nama, prodi, status, nilai)
                VALUES (?, ?, ?, ?, ?);
                """,
                DATA_MAHASISWA_UTAMA,
            )
        conn.commit()
    except sqlite3.Error:
        if conn.in_transaction:
            conn.rollback()
        raise
    finally:
        conn.close()


def cek_nim_duplikat(nim, exclude_id=None):
    """Memeriksa apakah NIM sudah terdaftar di database."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        if exclude_id is None:
            cur.execute("SELECT id FROM mahasiswa WHERE nim = ?;", (nim,))
        else:
            cur.execute(
                "SELECT id FROM mahasiswa WHERE nim = ? AND id != ?;",
                (nim, exclude_id),
            )
        return cur.fetchone() is not None
    finally:
        conn.close()


def tambah_mahasiswa(nim, nama, prodi, status, nilai):
    """Menyimpan data mahasiswa baru dengan transaksi dan rollback otomatis."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("BEGIN")
        cur.execute(
            """
            INSERT INTO mahasiswa (nim, nama, prodi, status, nilai)
            VALUES (?, ?, ?, ?, ?);
            """,
            (nim, nama, prodi, status, nilai),
        )
        conn.commit()
    except Exception:
        if conn.in_transaction:
            conn.rollback()
        raise
    finally:
        conn.close()


def ubah_mahasiswa(id_mhs, nim, nama, prodi, status, nilai):
    """Memperbarui data mahasiswa terpilih dengan transaksi dan rollback otomatis."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("BEGIN")
        cur.execute(
            """
            UPDATE mahasiswa
            SET nim = ?, nama = ?, prodi = ?, status = ?, nilai = ?
            WHERE id = ?;
            """,
            (nim, nama, prodi, status, nilai, id_mhs),
        )
        if cur.rowcount == 0:
            raise ValueError("Data mahasiswa tidak ditemukan atau sudah dihapus.")
        conn.commit()
    except Exception:
        if conn.in_transaction:
            conn.rollback()
        raise
    finally:
        conn.close()


def hapus_mahasiswa(id_mhs):
    """Menghapus data mahasiswa berdasarkan ID dengan transaksi dan rollback otomatis."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("BEGIN")
        cur.execute("DELETE FROM mahasiswa WHERE id = ?;", (id_mhs,))
        if cur.rowcount == 0:
            raise ValueError("Data mahasiswa tidak ditemukan di database.")
        conn.commit()
    except Exception:
        if conn.in_transaction:
            conn.rollback()
        raise
    finally:
        conn.close()


def cari_dan_filter_mahasiswa(
    keyword="",
    prodi="Semua Prodi",
    status="Semua Status",
    nilai_min=None,
    nilai_max=None,
):
    """Mengambil data mahasiswa dengan kombinasi multi-column search dan multi-filter."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        query = "SELECT id, nim, nama, prodi, status, nilai FROM mahasiswa WHERE 1=1"
        params = []

        if keyword:
            pola = f"%{keyword}%"
            query += " AND (nim LIKE ? OR nama LIKE ? OR prodi LIKE ?)"
            params.extend([pola, pola, pola])

        if prodi and prodi != "Semua Prodi":
            query += " AND prodi = ?"
            params.append(prodi)

        if status and status != "Semua Status":
            query += " AND status = ?"
            params.append(status)

        if nilai_min is not None:
            query += " AND nilai >= ?"
            params.append(nilai_min)

        if nilai_max is not None:
            query += " AND nilai <= ?"
            params.append(nilai_max)

        query += " ORDER BY id ASC;"
        cur.execute(query, params)
        return cur.fetchall()
    finally:
        conn.close()