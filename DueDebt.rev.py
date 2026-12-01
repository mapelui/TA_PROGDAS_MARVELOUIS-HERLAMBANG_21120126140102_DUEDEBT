import json
import os
import random
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, date


# ==========================================
# MODUL OOP I & II: Class, Constructor, Encapsulation, Inheritance, Polymorphism
# ==========================================
class CatatanUtang:
    def __init__(self, nama: str, nominal: int, tgl_ngutang: str, tgl_janji: str, keterangan: str = "-"):
        # Encapsulation dengan atribut private (__)
        self.__nama = nama
        self.__nominal = nominal
        self.__tgl_ngutang = tgl_ngutang
        self.__tgl_janji = tgl_janji
        self.__keterangan = keterangan

    # Getter dan Setter
    def get_nama(self) -> str:
        return self.__nama

    def get_nominal(self) -> int:
        return self.__nominal

    def set_nominal(self, nominal_baru: int):
        if nominal_baru >= 0:
            self.__nominal = nominal_baru

    def get_tgl_ngutang(self) -> str:
        return self.__tgl_ngutang

    def get_tgl_janji(self) -> str:
        return self.__tgl_janji

    def get_keterangan(self) -> str:
        return self.__keterangan

    def get_objek_deadline(self) -> date:
        return datetime.strptime(self.__tgl_janji, "%Y-%m-%d").date()

    def sisa_hari(self) -> int:
        hari_ini = date.today()
        return (self.get_objek_deadline() - hari_ini).days

    # Method yang akan di-override (Polymorphism)
    def get_status_label(self) -> str:
        selisih = self.sisa_hari()
        if selisih < 0:
            return f"Terlewat {abs(selisih)} hari"
        elif selisih == 0:
            return "Jatuh Tempo Hari Ini"
        elif selisih == 1:
            return "Besok"
        else:
            return f"{selisih} hari lagi"


# Inheritance & Polymorphism untuk riwayat yang sudah lunas
class RiwayatLunas(CatatanUtang):
    def __init__(self, catatan: CatatanUtang, tgl_lunas: str):
        super().__init__(
            catatan.get_nama(),
            catatan.get_nominal(),
            catatan.get_tgl_ngutang(),
            catatan.get_tgl_janji(),
            catatan.get_keterangan()
        )
        self.__tgl_lunas = tgl_lunas

    def get_tgl_lunas(self) -> str:
        return self.__tgl_lunas

    # Override method status (Polymorphism)
    def get_status_label(self) -> str:
        return f"Lunas ({self.__tgl_lunas})"


# ==========================================
# MODUL STACK & ARRAY/LIST: Struktur Data Pengelola Antrean & Riwayat
# ==========================================
class PengelolaUtang:
    def __init__(self):
        # List untuk menyimpan daftar utang aktif (diurutkan berdasar deadline terdekat)
        self.daftar_aktif: list[CatatanUtang] = []
        # Stack (LIFO) untuk menyimpan tumpukan riwayat utang yang sudah selesai/lunas
        self.stack_riwayat: list[RiwayatLunas] = []

    def tambah_utang(self, catatan: CatatanUtang):
        self.daftar_aktif.append(catatan)
        self.urutkan_deadline()

    def urutkan_deadline(self):
        # Mengurutkan agar deadline paling dekat berada di paling atas
        self.daftar_aktif.sort(key=lambda item: item.get_objek_deadline())

    def tandai_selesai(self, index: int) -> bool:
        if 0 <= index < len(self.daftar_aktif):
            item = self.daftar_aktif.pop(index)
            tgl_sekarang = date.today().strftime("%Y-%m-%d")
            riwayat = RiwayatLunas(item, tgl_sekarang)
            # Push ke Stack Riwayat
            self.stack_riwayat.append(riwayat)
            return True
        return False

    def undo_selesai(self) -> bool:
        # Pop dari Stack Riwayat untuk mengembalikan ke antrean aktif jika salah klik
        if len(self.stack_riwayat) > 0:
            item_terakhir = self.stack_riwayat.pop()
            catatan_kembali = CatatanUtang(
                item_terakhir.get_nama(),
                item_terakhir.get_nominal(),
                item_terakhir.get_tgl_ngutang(),
                item_terakhir.get_tgl_janji(),
                item_terakhir.get_keterangan()
            )
            self.tambah_utang(catatan_kembali)
            return True
        return False

    def hapus_aktif(self, index: int) -> bool:
        if 0 <= index < len(self.daftar_aktif):
            self.daftar_aktif.pop(index)
            return True
        return False

    def hitung_total_piutang(self) -> int:
        total = 0
        # Perulangan untuk menjumlahkan nominal aktif
        for item in self.daftar_aktif:
            total += item.get_nominal()
        return total

    # ---- Penyimpanan data ke file JSON (File I/O) ----
    FILE_DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data_utang.json")

    def simpan_data(self):
        data = {
            "aktif": [
                {
                    "nama": i.get_nama(),
                    "nominal": i.get_nominal(),
                    "pinjam": i.get_tgl_ngutang(),
                    "janji": i.get_tgl_janji(),
                    "ket": i.get_keterangan(),
                }
                for i in self.daftar_aktif
            ],
            "riwayat": [
                {
                    "nama": i.get_nama(),
                    "nominal": i.get_nominal(),
                    "pinjam": i.get_tgl_ngutang(),
                    "janji": i.get_tgl_janji(),
                    "ket": i.get_keterangan(),
                    "lunas": i.get_tgl_lunas(),
                }
                for i in self.stack_riwayat
            ],
        }
        try:
            with open(self.FILE_DATA, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except OSError:
            pass

    def muat_data(self) -> bool:
        # Return True jika file data ditemukan dan berhasil dibaca
        if not os.path.exists(self.FILE_DATA):
            return False
        try:
            with open(self.FILE_DATA, "r", encoding="utf-8") as f:
                data = json.load(f)
            for d in data.get("aktif", []):
                self.daftar_aktif.append(
                    CatatanUtang(d["nama"], d["nominal"], d["pinjam"], d["janji"], d.get("ket", "-"))
                )
            for d in data.get("riwayat", []):
                catatan = CatatanUtang(d["nama"], d["nominal"], d["pinjam"], d["janji"], d.get("ket", "-"))
                self.stack_riwayat.append(RiwayatLunas(catatan, d["lunas"]))
            self.urutkan_deadline()
            return True
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            self.daftar_aktif.clear()
            self.stack_riwayat.clear()
            # Cadangkan file yang rusak agar tidak tertimpa data kosong saat simpan_data()
            try:
                os.replace(self.FILE_DATA, self.FILE_DATA + ".bak")
            except OSError:
                pass
            return False


# ==========================================
# MODUL GUI (Tkinter): Tema, Komponen Kustom, Loading Screen
# ==========================================
FONT = "Segoe UI"

WARNA = {
    "bg": "#F1F5F9",
    "card": "#FFFFFF",
    "navy": "#0F172A",
    "navy2": "#1E293B",
    "biru": "#2563EB",
    "biru_h": "#1D4ED8",
    "hijau": "#16A34A",
    "hijau_h": "#15803D",
    "oranye": "#D97706",
    "oranye_h": "#B45309",
    "merah": "#DC2626",
    "merah_h": "#B91C1C",
    "teks": "#0F172A",
    "teks2": "#64748B",
    "garis": "#E2E8F0",
    "input": "#F8FAFC",
    "aksen": "#38BDF8",
}

HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
         "Agustus", "September", "Oktober", "November", "Desember"]


def tanggal_indonesia() -> str:
    d = date.today()
    return f"{HARI[d.weekday()]}, {d.day} {BULAN[d.month - 1]} {d.year}"


def campur_warna(c1: str, c2: str, t: float) -> str:
    # Interpolasi dua warna hex (untuk gradien)
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    r = [int(a[i] + (b[i] - a[i]) * t) for i in range(3)]
    return "#{:02X}{:02X}{:02X}".format(*r)


def gambar_rounded(canvas, x1, y1, x2, y2, r, **kw):
    # Persegi dengan sudut membulat (polygon smooth)
    pts = [x1 + r, y1, x1 + r, y1, x2 - r, y1, x2 - r, y1, x2, y1,
           x2, y1 + r, x2, y1 + r, x2, y2 - r, x2, y2 - r, x2, y2,
           x2 - r, y2, x2 - r, y2, x1 + r, y2, x1 + r, y2, x1, y2,
           x1, y2 - r, x1, y2 - r, x1, y1 + r, x1, y1 + r, x1, y1]
    return canvas.create_polygon(pts, smooth=True, **kw)


def gambar_logo(c, cx, cy, r):
    # Logo DueDebt: koin emas "Rp" dengan lencana deadline merah
    c.create_oval(cx - r, cy - r, cx + r, cy + r, fill="#FBBF24", outline="#F59E0B", width=2)
    c.create_oval(cx - r * 0.76, cy - r * 0.76, cx + r * 0.76, cy + r * 0.76,
                  fill="", outline="#B45309", width=1)
    c.create_text(cx, cy, text="Rp", fill="#78350F", font=(FONT, max(8, int(r * 0.62)), "bold"))
    br = r * 0.36
    bx, by = cx + r * 0.72, cy - r * 0.72
    c.create_oval(bx - br, by - br, bx + br, by + br, fill="#EF4444", outline="white", width=2)
    c.create_text(bx, by, text="!", fill="white", font=(FONT, max(7, int(br * 1.1)), "bold"))


# ---------- Komponen Kustom ----------
class TombolBulat(tk.Canvas):
    """Tombol dengan sudut membulat + efek hover."""

    def __init__(self, parent, text, command, warna, warna_hover,
                 lebar=180, tinggi=38, parent_bg=None):
        super().__init__(parent, width=lebar, height=tinggi,
                         bg=parent_bg or WARNA["card"], highlightthickness=0, cursor="hand2")
        self.command = command
        self.warna = warna
        self.warna_hover = warna_hover
        self.lebar = lebar
        self.tinggi = tinggi
        self._bentuk = gambar_rounded(self, 1, 1, lebar - 1, tinggi - 1, tinggi // 2,
                                      fill=warna, outline=warna)
        self.create_text(lebar / 2, tinggi / 2, text=text, fill="white", font=(FONT, 9, "bold"))
        self.bind("<Enter>", lambda e: self._warnai(self.warna_hover))
        self.bind("<Leave>", lambda e: self._warnai(self.warna))
        self.bind("<ButtonRelease-1>", self._klik)

    def _warnai(self, warna):
        self.itemconfigure(self._bentuk, fill=warna, outline=warna)

    def _klik(self, e):
        if 0 <= e.x <= self.lebar and 0 <= e.y <= self.tinggi:
            self.command()


class KartuBulat(tk.Canvas):
    """Panel putih bersudut membulat. Isi widget ditaruh di atribut `isi`."""

    def __init__(self, parent, bg_luar=None, radius=16, pad=16):
        super().__init__(parent, width=1, height=1, bg=bg_luar or WARNA["bg"], highlightthickness=0)
        self.radius = radius
        self.pad = pad
        self.isi = tk.Frame(self, bg=WARNA["card"])
        self._win = self.create_window(pad, pad, window=self.isi, anchor="nw")
        self.bind("<Configure>", self._gambar)
        self.isi.bind("<Configure>", self._sesuaikan)
        self.after_idle(self._sesuaikan)

    def _gambar(self, e):
        self.delete("kartu")
        gambar_rounded(self, 1, 1, e.width - 1, e.height - 1, self.radius,
                       fill=WARNA["card"], outline=WARNA["garis"], tags="kartu")
        self.tag_lower("kartu")
        self.itemconfigure(self._win, width=max(1, e.width - 2 * self.pad),
                           height=max(1, e.height - 2 * self.pad))

    def _sesuaikan(self, e=None):
        tinggi = self.isi.winfo_reqheight() + 2 * self.pad
        if tinggi > 2 * self.pad and int(float(self.cget("height"))) != tinggi:
            self.configure(height=tinggi)


class EntryModern(tk.Entry):
    """Kolom isian flat dengan border yang menyala saat fokus + placeholder."""

    def __init__(self, parent, placeholder: str = "", **kw):
        super().__init__(parent, relief="flat", bg=WARNA["input"], fg=WARNA["teks"],
                         insertbackground=WARNA["biru"], highlightthickness=1,
                         highlightbackground=WARNA["garis"], highlightcolor=WARNA["biru"],
                         font=(FONT, 10), **kw)
        self._ph = placeholder
        self._ph_aktif = False
        self.bind("<FocusIn>", self._masuk)
        self.bind("<FocusOut>", self._keluar)
        self._tampil_ph()

    def _tampil_ph(self):
        if self._ph and not super().get():
            self.insert(0, self._ph)
            self.config(fg=WARNA["teks2"])
            self._ph_aktif = True

    def _masuk(self, e=None):
        if self._ph_aktif:
            self.delete(0, tk.END)
            self.config(fg=WARNA["teks"])
            self._ph_aktif = False

    def _keluar(self, e=None):
        self._tampil_ph()

    def get(self):
        return "" if self._ph_aktif else super().get()

    def kosongkan(self):
        self._ph_aktif = False
        self.delete(0, tk.END)
        self.config(fg=WARNA["teks"])
        if self.focus_get() is not self:
            self._tampil_ph()


class HeaderApp(tk.Canvas):
    """Header gradien dengan logo, judul, dan tanggal hari ini."""
    TINGGI = 84

    def __init__(self, parent):
        super().__init__(parent, height=self.TINGGI, highlightthickness=0, bg=WARNA["navy"])
        self.bind("<Configure>", self._gambar)

    def _gambar(self, e):
        self.delete("all")
        w, h = e.width, self.TINGGI
        langkah = 4
        for x in range(0, w, langkah):
            warna = campur_warna("#0F172A", "#1D4ED8", x / max(1, w))
            self.create_rectangle(x, 0, x + langkah, h, fill=warna, outline="")
        self.create_line(0, h - 1, w, h - 1, fill=WARNA["aksen"], width=2)
        gambar_logo(self, 54, h / 2, 24)
        self.create_text(94, 33, text="DueDebt", anchor="w", fill="white", font=(FONT, 19, "bold"))
        self.create_text(94, 59, text="Sistem Pencatatan Utang Berbasis Prioritas Deadline",
                         anchor="w", fill="#BFDBFE", font=(FONT, 9))
        self.create_text(w - 24, h / 2, text=tanggal_indonesia(), anchor="e",
                         fill="white", font=(FONT, 10, "bold"))


# ---------- Loading Screen ----------
class LayarLoading(tk.Toplevel):
    """Layar loading tanpa bingkai (undecorated) dengan progress bar 0-100%."""
    LEBAR, TINGGI = 460, 330
    KUNCI = "#010203"  # warna yang dijadikan transparan (Windows)

    def __init__(self, root, saat_selesai):
        super().__init__(root)
        self.saat_selesai = saat_selesai
        self.persen = 0.0

        self.overrideredirect(True)
        try:
            self.attributes("-topmost", True)
        except tk.TclError:
            pass

        warna_latar = self.KUNCI
        try:
            self.attributes("-transparentcolor", self.KUNCI)
        except tk.TclError:
            warna_latar = WARNA["card"]  # OS tanpa dukungan transparan
        self.configure(bg=warna_latar)

        x = (self.winfo_screenwidth() - self.LEBAR) // 2
        y = (self.winfo_screenheight() - self.TINGGI) // 2
        self.geometry(f"{self.LEBAR}x{self.TINGGI}+{x}+{y}")

        self.canvas = tk.Canvas(self, width=self.LEBAR, height=self.TINGGI,
                                bg=warna_latar, highlightthickness=0)
        self.canvas.pack()

        self.x1, self.x2, self.y_bar = 70, self.LEBAR - 70, 262
        self._gambar_statis()
        self._set_alpha(0.0)
        self.lift()
        self.after(60, self._langkah)

    def _set_alpha(self, nilai):
        try:
            self.attributes("-alpha", nilai)
        except tk.TclError:
            pass

    def _gambar_statis(self):
        c = self.canvas
        w = self.LEBAR
        gambar_rounded(c, 2, 2, w - 2, self.TINGGI - 2, 30, fill=WARNA["card"], outline=WARNA["garis"])
        gambar_logo(c, w / 2, 100, 46)
        c.create_text(w / 2, 180, text="DUEDEBT", fill=WARNA["navy"], font=(FONT, 24, "bold"))
        c.create_text(w / 2, 208, text="Sistem Pencatatan Utang Berbasis Prioritas Deadline",
                      fill=WARNA["teks2"], font=(FONT, 8))
        self.teks_status = c.create_text(self.x1, 240, text="Starting...", anchor="w",
                                         fill=WARNA["teks2"], font=(FONT, 9))
        self.teks_persen = c.create_text(self.x2, 240, text="0%", anchor="e",
                                         fill=WARNA["biru"], font=(FONT, 9, "bold"))
        c.create_line(self.x1, self.y_bar, self.x2, self.y_bar, width=8,
                      capstyle="round", fill=WARNA["garis"])
        self.bar = None

    def _perbarui(self):
        c = self.canvas
        if self.bar is not None:
            c.delete(self.bar)
            self.bar = None
        lebar = (self.x2 - self.x1) * self.persen / 100
        if lebar >= 1:
            self.bar = c.create_line(self.x1, self.y_bar, self.x1 + lebar, self.y_bar, width=8,
                                     capstyle="round", fill=WARNA["biru"])
        c.itemconfigure(self.teks_persen, text=f"{int(self.persen)}%")

        if self.persen < 35:
            status = "Memulai aplikasi..."
        elif self.persen < 70:
            status = "Memuat data utang..."
        elif self.persen < 100:
            status = "Menyiapkan tampilan..."
        else:
            status = "Siap!"
        c.itemconfigure(self.teks_status, text=status)

    def _langkah(self):
        self.persen = min(100.0, self.persen + random.uniform(0.7, 2.4))
        self._set_alpha(min(1.0, self.persen / 8))
        self._perbarui()
        if self.persen >= 100:
            self.after(400, self._selesai)
        else:
            self.after(28, self._langkah)

    def _selesai(self):
        self.destroy()
        self.saat_selesai()


# ==========================================
# APLIKASI UTAMA
# ==========================================
class AplikasiCatatTalang:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("DueDebt: Sistem Pencatatan Utang Berbasis Prioritas Deadline")

        lebar = 1020
        sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
        tinggi = min(800, sh - 80)
        x = max(0, (sw - lebar) // 2)
        y = max(0, (sh - tinggi) // 2 - 20)
        self.root.geometry(f"{lebar}x{tinggi}+{x}+{y}")
        self.root.minsize(900, 620)
        self.root.configure(bg=WARNA["bg"])

        self.pengelola = PengelolaUtang()

        self._atur_style()
        self._buat_widget()
        # Muat data tersimpan dari file JSON (jika ada)
        self.pengelola.muat_data()
        self.refresh_tampilan()

    # ---------- Style tabel ----------
    def _atur_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.layout("Modern.Treeview", [("Treeview.treearea", {"sticky": "nswe"})])
        style.configure("Modern.Treeview", background=WARNA["card"], fieldbackground=WARNA["card"],
                        foreground=WARNA["teks"], rowheight=32, borderwidth=0, font=(FONT, 10))
        style.configure("Modern.Treeview.Heading", background=WARNA["navy2"], foreground="white",
                        font=(FONT, 9, "bold"), relief="flat", padding=(8, 8), borderwidth=0)
        style.map("Modern.Treeview.Heading", background=[("active", WARNA["biru"])])
        style.map("Modern.Treeview",
                  background=[("selected", WARNA["biru"])],
                  foreground=[("selected", "white")])
        style.configure("Vertical.TScrollbar", background="#CBD5E1", troughcolor=WARNA["card"],
                        bordercolor=WARNA["card"], arrowcolor=WARNA["teks2"], relief="flat")

    # ---------- Helper pembuat widget ----------
    def _kartu_stat(self, parent, kolom, judul, nilai, warna):
        kartu = KartuBulat(parent, pad=14)
        kartu.grid(row=0, column=kolom, sticky="ew",
                   padx=(0 if kolom == 0 else 7, 0 if kolom == 3 else 7))
        tk.Frame(kartu.isi, bg=warna, height=4, width=34).pack(anchor="w", pady=(0, 6))
        tk.Label(kartu.isi, text=judul, font=(FONT, 8, "bold"),
                 fg=WARNA["teks2"], bg=WARNA["card"]).pack(anchor="w")
        lbl = tk.Label(kartu.isi, text=nilai, font=(FONT, 17, "bold"), fg=warna, bg=WARNA["card"])
        lbl.pack(anchor="w", pady=(2, 0))
        return lbl

    def _field(self, parent, baris, kolom, label, placeholder="", pad_kanan=12):
        tk.Label(parent, text=label, font=(FONT, 9), fg=WARNA["teks2"],
                 bg=WARNA["card"]).grid(row=baris, column=kolom, sticky="w", padx=(0, pad_kanan))
        entry = EntryModern(parent, placeholder=placeholder)
        entry.grid(row=baris + 1, column=kolom, sticky="ew", padx=(0, pad_kanan), pady=(3, 10), ipady=6)
        entry.bind("<Return>", lambda e: self.aksi_tambah())
        return entry

    def _judul_kartu(self, parent, judul, subjudul):
        bar = tk.Frame(parent, bg=WARNA["card"])
        bar.pack(fill="x", pady=(0, 10))
        tk.Label(bar, text=judul, font=(FONT, 12, "bold"), fg=WARNA["teks"],
                 bg=WARNA["card"]).pack(side="left")
        tk.Label(bar, text=subjudul, font=(FONT, 9), fg=WARNA["teks2"],
                 bg=WARNA["card"]).pack(side="left", padx=10, pady=(3, 0))
        return bar

    def _buat_tabel(self, parent, kolom, tinggi):
        wadah = tk.Frame(parent, bg=WARNA["card"])
        wadah.pack(fill="both", expand=True)
        tree = ttk.Treeview(wadah, columns=kolom, show="headings", height=tinggi,
                            style="Modern.Treeview")
        sb = ttk.Scrollbar(wadah, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=sb.set)
        tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        return tree

    # ---------- Susunan tampilan ----------
    def _buat_area_scroll(self):
        """Area isi yang bisa di-scroll, supaya semua kartu tetap terjangkau di layar laptop kecil."""
        wadah = tk.Frame(self.root, bg=WARNA["bg"])
        wadah.pack(fill="both", expand=True)

        self.kanvas_scroll = tk.Canvas(wadah, bg=WARNA["bg"], highlightthickness=0)
        sb = ttk.Scrollbar(wadah, orient="vertical", command=self.kanvas_scroll.yview)
        self.kanvas_scroll.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.kanvas_scroll.pack(side="left", fill="both", expand=True)

        isi = tk.Frame(self.kanvas_scroll, bg=WARNA["bg"])
        jendela = self.kanvas_scroll.create_window(0, 0, window=isi, anchor="nw")

        # Lebar isi mengikuti lebar jendela; scrollregion mengikuti tinggi isi
        self.kanvas_scroll.bind(
            "<Configure>", lambda e: self.kanvas_scroll.itemconfigure(jendela, width=e.width))
        isi.bind(
            "<Configure>",
            lambda e: self.kanvas_scroll.configure(scrollregion=self.kanvas_scroll.bbox("all")))

        # Scroll dengan roda mouse / touchpad (kecuali kursor sedang di atas tabel)
        self.root.bind_all("<MouseWheel>", self._roda_mouse)
        self.root.bind_all("<Button-4>", self._roda_mouse)
        self.root.bind_all("<Button-5>", self._roda_mouse)
        return isi

    def _roda_mouse(self, e):
        widget = self.root.winfo_containing(e.x_root, e.y_root)
        if isinstance(widget, ttk.Treeview):
            return  # tabel punya scroll sendiri
        if self.kanvas_scroll.yview() == (0.0, 1.0):
            return  # isi muat di layar, tidak perlu scroll
        if e.num == 4:
            arah = -1
        elif e.num == 5:
            arah = 1
        else:
            arah = -1 if e.delta > 0 else 1
        self.kanvas_scroll.yview_scroll(arah * 2, "units")

    def _buat_widget(self):
        HeaderApp(self.root).pack(fill="x")

        area = self._buat_area_scroll()
        body = tk.Frame(area, bg=WARNA["bg"])
        body.pack(fill="both", expand=True, padx=22, pady=(16, 18))

        # --- Kartu statistik ---
        stat = tk.Frame(body, bg=WARNA["bg"])
        stat.pack(fill="x")
        for i in range(4):
            stat.columnconfigure(i, weight=1, uniform="stat")
        self.lbl_total = self._kartu_stat(stat, 0, "TOTAL BELUM DIBAYAR", "Rp 0", WARNA["biru"])
        self.lbl_jumlah = self._kartu_stat(stat, 1, "UTANG AKTIF", "0", WARNA["oranye"])
        self.lbl_urgent = self._kartu_stat(stat, 2, "PERLU PERHATIAN (≤ BESOK)", "0", WARNA["merah"])
        self.lbl_lunas = self._kartu_stat(stat, 3, "SUDAH LUNAS", "0", WARNA["hijau"])

        # --- Form input ---
        form = KartuBulat(body)
        form.pack(fill="x", pady=(14, 0))
        f = form.isi
        for i in range(3):
            f.columnconfigure(i, weight=1, uniform="fld")
        tk.Label(f, text="Catat Utang Baru", font=(FONT, 12, "bold"), fg=WARNA["teks"],
                 bg=WARNA["card"]).grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 8))

        self.entry_nama = self._field(f, 1, 0, "Nama", "contoh: Budi")
        self.entry_nominal = self._field(f, 1, 1, "Nominal (Rp)", "contoh: 50000")
        self.entry_ket = self._field(f, 1, 2, "Keterangan", "opsional", pad_kanan=0)

        hari_ini_str = date.today().strftime("%Y-%m-%d")
        self.entry_ngutang = self._field(f, 3, 0, "Tgl Ngutang (YYYY-MM-DD)")
        self.entry_ngutang.insert(0, hari_ini_str)
        self.entry_janji = self._field(f, 3, 1, "Janji Bayar (YYYY-MM-DD)")
        self.entry_janji.insert(0, hari_ini_str)

        TombolBulat(f, "+  Tambah Catatan", self.aksi_tambah, WARNA["biru"], WARNA["biru_h"],
                    lebar=210, tinggi=40).grid(row=4, column=2, sticky="e", pady=(0, 10))

        # --- Antrean aktif ---
        aktif = KartuBulat(body)
        aktif.pack(fill="both", expand=True, pady=(14, 0))
        a = aktif.isi
        bar = self._judul_kartu(a, "Antrean Utang Aktif", "urut deadline terdekat")
        for warna, teks in (("#FACC15", "Besok"), ("#EF4444", "Hari ini / terlewat")):
            tk.Label(bar, text=teks, font=(FONT, 9), fg=WARNA["teks2"],
                     bg=WARNA["card"]).pack(side="right", padx=(0, 4))
            tk.Label(bar, text="●", font=(FONT, 10), fg=warna,
                     bg=WARNA["card"]).pack(side="right", padx=(10, 2))

        kolom_aktif = ("no", "nama", "nominal", "ngutang", "janji", "status", "ket")
        self.tree_aktif = self._buat_tabel(a, kolom_aktif, 6)
        judul_aktif = {"no": "No", "nama": "Nama", "nominal": "Nominal", "ngutang": "Tgl Ngutang",
                       "janji": "Janji Bayar", "status": "Status Deadline", "ket": "Keterangan"}
        for k, t in judul_aktif.items():
            self.tree_aktif.heading(k, text=t)

        self.tree_aktif.column("no", width=44, anchor="center", stretch=False)
        self.tree_aktif.column("nama", width=150)
        self.tree_aktif.column("nominal", width=120, anchor="e")
        self.tree_aktif.column("ngutang", width=105, anchor="center")
        self.tree_aktif.column("janji", width=105, anchor="center")
        self.tree_aktif.column("status", width=160, anchor="center")
        self.tree_aktif.column("ket", width=190)

        # Tag warna baris (prioritas deadline)
        self.tree_aktif.tag_configure("merah", background="#FEE2E2", foreground="#991B1B")
        self.tree_aktif.tag_configure("kuning", background="#FEF9C3", foreground="#854D0E")
        self.tree_aktif.tag_configure("normal", background="#FFFFFF", foreground=WARNA["teks"])
        self.tree_aktif.tag_configure("normal_alt", background="#F8FAFC", foreground=WARNA["teks"])

        # Tombol aksi
        btn_frame = tk.Frame(a, bg=WARNA["card"])
        btn_frame.pack(fill="x", pady=(12, 0))
        TombolBulat(btn_frame, "✓  Selesai (Sudah Bayar)", self.aksi_selesai,
                    WARNA["hijau"], WARNA["hijau_h"], lebar=210).pack(side="left", padx=(0, 10))
        TombolBulat(btn_frame, "↺  Undo Selesai", self.aksi_undo,
                    WARNA["oranye"], WARNA["oranye_h"], lebar=160).pack(side="left")
        TombolBulat(btn_frame, "✕  Hapus Data", self.aksi_hapus,
                    WARNA["merah"], WARNA["merah_h"], lebar=150).pack(side="right")

        # --- Riwayat (Stack) ---
        riwayat = KartuBulat(body)
        riwayat.pack(fill="both", expand=True, pady=(14, 0))
        r = riwayat.isi
        self._judul_kartu(r, "Riwayat Sudah Dibayar", "tumpukan (Stack): terbaru di atas")

        kolom_riwayat = ("nama", "nominal", "ngutang", "janji", "status", "ket")
        self.tree_riwayat = self._buat_tabel(r, kolom_riwayat, 4)
        judul_riwayat = {"nama": "Nama", "nominal": "Nominal", "ngutang": "Tgl Ngutang",
                         "janji": "Janji Bayar", "status": "Keterangan Lunas", "ket": "Catatan"}
        for k, t in judul_riwayat.items():
            self.tree_riwayat.heading(k, text=t)

        self.tree_riwayat.column("nama", width=150)
        self.tree_riwayat.column("nominal", width=120, anchor="e")
        self.tree_riwayat.column("ngutang", width=105, anchor="center")
        self.tree_riwayat.column("janji", width=105, anchor="center")
        self.tree_riwayat.column("status", width=160, anchor="center")
        self.tree_riwayat.column("ket", width=220)

        self.tree_riwayat.tag_configure("lunas", background="#FFFFFF", foreground="#166534")
        self.tree_riwayat.tag_configure("lunas_alt", background="#F0FDF4", foreground="#166534")

    def format_rupiah(self, angka: int) -> str:
        return f"Rp {angka:,}".replace(",", ".")

    def aksi_tambah(self):
        nama = self.entry_nama.get().strip()
        nominal_str = self.entry_nominal.get().strip()
        tgl_ngutang = self.entry_ngutang.get().strip()
        tgl_janji = self.entry_janji.get().strip()
        ket = self.entry_ket.get().strip() or "-"

        # Pengkondisian validasi input
        if not nama or not nominal_str or not tgl_ngutang or not tgl_janji:
            messagebox.showwarning("Input Kosong", "Nama, nominal, tanggal ngutang, dan janji bayar wajib diisi!")
            return

        if not nominal_str.isdecimal() or int(nominal_str) <= 0:
            messagebox.showerror("Nominal Salah", "Nominal harus berupa angka lebih dari 0!")
            return

        try:
            dt_ngutang = datetime.strptime(tgl_ngutang, "%Y-%m-%d").date()
            dt_janji = datetime.strptime(tgl_janji, "%Y-%m-%d").date()
            if dt_janji < dt_ngutang:
                messagebox.showwarning("Tanggal Tidak Valid", "Tanggal janji bayar tidak boleh lebih awal dari tanggal ngutang!")
                return
        except ValueError:
            messagebox.showerror("Format Tanggal Salah", "Gunakan format tanggal YYYY-MM-DD (contoh: 2026-12-05)!")
            return

        catatan_baru = CatatanUtang(nama, int(nominal_str), dt_ngutang.isoformat(), dt_janji.isoformat(), ket)
        self.pengelola.tambah_utang(catatan_baru)
        self.pengelola.simpan_data()

        # Kosongkan input nama, nominal, keterangan
        self.entry_nama.kosongkan()
        self.entry_nominal.kosongkan()
        self.entry_ket.kosongkan()
        self.entry_nama.focus_set()

        self.refresh_tampilan()

    def aksi_selesai(self):
        terpilih = self.tree_aktif.selection()
        if not terpilih:
            messagebox.showinfo("Pilih Data", "Pilih salah satu baris utang di antrean terlebih dahulu.")
            return

        index = int(terpilih[0])
        if self.pengelola.tandai_selesai(index):
            self.pengelola.simpan_data()
            self.refresh_tampilan()

    def aksi_undo(self):
        if self.pengelola.undo_selesai():
            self.pengelola.simpan_data()
            self.refresh_tampilan()
        else:
            messagebox.showinfo("Riwayat Kosong", "Tidak ada data riwayat yang bisa dikembalikan (Undo).")

    def aksi_hapus(self):
        terpilih = self.tree_aktif.selection()
        if not terpilih:
            messagebox.showinfo("Pilih Data", "Pilih salah satu baris utang yang ingin dihapus.")
            return

        index = int(terpilih[0])
        if messagebox.askyesno("Konfirmasi Hapus", "Yakin ingin menghapus catatan utang ini?"):
            self.pengelola.hapus_aktif(index)
            self.pengelola.simpan_data()
            self.refresh_tampilan()

    def refresh_tampilan(self):
        # Bersihkan tabel aktif
        for row in self.tree_aktif.get_children():
            self.tree_aktif.delete(row)

        jumlah_urgent = 0

        # Perulangan untuk mengisi tabel antrean aktif
        for idx, item in enumerate(self.pengelola.daftar_aktif):
            selisih = item.sisa_hari()

            # Pengkondisian penentuan warna baris
            if selisih <= 0:
                tag_warna = "merah"    # Hari ini atau terlewat
                jumlah_urgent += 1
            elif selisih == 1:
                tag_warna = "kuning"   # Besok
                jumlah_urgent += 1
            else:
                tag_warna = "normal" if idx % 2 == 0 else "normal_alt"

            self.tree_aktif.insert(
                "",
                "end",
                iid=str(idx),
                values=(
                    idx + 1,
                    item.get_nama(),
                    self.format_rupiah(item.get_nominal()),
                    item.get_tgl_ngutang(),
                    item.get_tgl_janji(),
                    item.get_status_label(),
                    item.get_keterangan()
                ),
                tags=(tag_warna,)
            )

        # Bersihkan tabel riwayat
        for row in self.tree_riwayat.get_children():
            self.tree_riwayat.delete(row)

        # Tampilkan isi Stack Riwayat dari puncak (terbaru selesai di paling atas)
        for n, item in enumerate(reversed(self.pengelola.stack_riwayat)):
            self.tree_riwayat.insert(
                "",
                "end",
                values=(
                    item.get_nama(),
                    self.format_rupiah(item.get_nominal()),
                    item.get_tgl_ngutang(),
                    item.get_tgl_janji(),
                    item.get_status_label(),
                    item.get_keterangan()
                ),
                tags=("lunas" if n % 2 == 0 else "lunas_alt",)
            )

        # Perbarui kartu statistik
        total = self.pengelola.hitung_total_piutang()
        self.lbl_total.config(text=self.format_rupiah(total))
        self.lbl_jumlah.config(text=str(len(self.pengelola.daftar_aktif)))
        self.lbl_urgent.config(text=str(jumlah_urgent),
                               fg=WARNA["merah"] if jumlah_urgent > 0 else WARNA["hijau"])
        self.lbl_lunas.config(text=str(len(self.pengelola.stack_riwayat)))


if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()  # sembunyikan jendela utama selama loading

    def buka_aplikasi():
        AplikasiCatatTalang(root)
        root.deiconify()

    LayarLoading(root, buka_aplikasi)
    root.mainloop()