"""Open Key - catálogo desktop de keys de jogos.

Visual claro e leve ("glass"), com botões circulares desenhados em Canvas.
Python + Tkinter, sem dependências externas.
"""

import json
import subprocess
import sys
import uuid
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

if getattr(sys, "frozen", False):
    # empacotado (PyInstaller): dados ficam ao lado do exe,
    # recursos (capas, scripts) ficam na pasta temporária do bundle
    APP_DIR = Path(sys.executable).resolve().parent
    RES_DIR = Path(getattr(sys, "_MEIPASS", APP_DIR))
else:
    APP_DIR = Path(__file__).resolve().parent
    RES_DIR = APP_DIR

DATA_FILE = APP_DIR / "catalog.json"
COVERS_DIR = APP_DIR / "covers"
BUNDLED_COVERS = RES_DIR / "covers"
PREP_SCRIPT = RES_DIR / "tools" / "prepare_image.ps1"

FONT = "Segoe UI"

# ---------------------------------------------------------------------------
# Paleta clara
# ---------------------------------------------------------------------------
PAGE = "#eef1f7"
PANEL = "#ffffff"
CARD_ALT = "#f5f7fc"
BORDER = "#dde3ee"
TEXT = "#1b2233"
MUTED = "#7d869b"
ACCENT = "#4f8cff"
ACCENT_SOFT = "#e9f1ff"
GREEN = "#12a870"
RED = "#e85d5d"
HOVER = "#f2f6ff"

GENRES = [
    "Ação", "Aventura", "RPG", "Estratégia", "Indie",
    "Simulação", "Corrida", "Terror", "Puzzle",
]

COVER_COLORS = [
    "#4f8cff", "#8b5cf6", "#12a870", "#ff8a5c",
    "#e85d5d", "#29b6d8", "#d9a520", "#ff6db4",
]

SEED_GAMES = [
    {
        "title": "Neon Drift",
        "genre": "Corrida",
        "price": 59.90,
        "stock": 12,
        "description": "Corrida arcade futurista pelas ruas de uma metrópole neon. "
                       "Campanha solo, multiplayer local e trilha sonora synthwave.",
        "color": "#29b6d8",
    },
    {
        "title": "Elden Realm",
        "genre": "RPG",
        "price": 149.90,
        "stock": 5,
        "description": "RPG de mundo aberto sombrio cheio de chefes, segredos e "
                       "construções de personagem profundas.",
        "color": "#8b5cf6",
    },
    {
        "title": "Farm & Cozy",
        "genre": "Simulação",
        "price": 39.90,
        "stock": 20,
        "description": "Cuide da sua fazenda, faça amizade com a vila e relaxe "
                       "no ritmo que quiser. Coop até 4 jogadores.",
        "color": "#12a870",
    },
    {
        "title": "Shadow Protocol",
        "genre": "Ação",
        "price": 99.90,
        "stock": 0,
        "description": "Stealth tático em missões de espionagem. Planeje, execute "
                       "e desapareça sem deixar rastros.",
        "color": "#e85d5d",
    },
    {
        "title": "Kingdom Tactics",
        "genre": "Estratégia",
        "price": 74.90,
        "stock": 8,
        "description": "Estratégia por turnos com exércitos medievais, cerco de "
                       "castelos e campanha de 30 horas.",
        "color": "#d9a520",
    },
    {
        "title": "Paper Shadows",
        "genre": "Indie",
        "price": 19.90,
        "stock": 35,
        "description": "Plataforma 2D feito à mão, com puzzles de luz e sombra e "
                       "uma história curta e emocionante.",
        "color": "#ff8a5c",
    },
]


# ---------------------------------------------------------------------------
# Dados
# ---------------------------------------------------------------------------
def load_games():
    if DATA_FILE.exists():
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list):
                attach_images(data)
                return data
        except (json.JSONDecodeError, OSError):
            pass
    games = []
    for seed in SEED_GAMES:
        game = dict(seed)
        game["id"] = str(uuid.uuid4())
        games.append(game)
    attach_images(games, save=False)
    save_games(games)
    return games


def attach_images(games, save=True):
    """Liga imagens já existentes em covers/ aos jogos que ainda não têm."""
    def has_cover(name):
        return (COVERS_DIR / name).exists() or (BUNDLED_COVERS / name).exists()

    changed = False
    for g in games:
        slug = slugify(g.get("title", ""))
        if has_cover(f"{slug}.png") and \
                g.get("image") != f"covers/{slug}.png":
            g["image"] = f"covers/{slug}.png"
            changed = True
        if has_cover(f"{slug}_thumb.png") and \
                g.get("thumb") != f"covers/{slug}_thumb.png":
            g["thumb"] = f"covers/{slug}_thumb.png"
            changed = True
    if changed and save:
        save_games(games)


def save_games(games):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(games, f, ensure_ascii=False, indent=2)


def initials(title):
    words = [w for w in title.split() if w]
    if not words:
        return "?"
    if len(words) == 1:
        return words[0][:2].upper()
    return (words[0][0] + words[1][0]).upper()


def brl(value):
    return f"R$ {value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def slugify(text):
    text = text.lower().strip()
    table = str.maketrans("áàâãäéèêëíìîïóòôõöúùûüçñ",
                         "aaaaaeeeeiiiiooooouuuucn")
    text = text.translate(table)
    text = "".join(ch if ch.isalnum() else "-" for ch in text)
    while "--" in text:
        text = text.replace("--", "-")
    return text.strip("-") or "jogo"


def prepare_image(src_path, slug):
    """Gera capa e miniatura arredondadas a partir de uma imagem."""
    if not PREP_SCRIPT.exists():
        return False
    COVERS_DIR.mkdir(parents=True, exist_ok=True)
    try:
        result = subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass",
             "-File", str(PREP_SCRIPT),
             "-SourcePath", str(src_path), "-Slug", slug,
             "-OutDir", str(COVERS_DIR)],
            cwd=APP_DIR, capture_output=True, text=True, timeout=60)
        return result.returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


# ---------------------------------------------------------------------------
# Helpers de desenho
# ---------------------------------------------------------------------------
def mix(color, other, ratio):
    a, b = color.lstrip("#"), other.lstrip("#")
    out = []
    for i in (0, 2, 4):
        ca, cb = int(a[i:i + 2], 16), int(b[i:i + 2], 16)
        out.append(round(ca + (cb - ca) * ratio))
    return "#" + "".join(f"{v:02x}" for v in out)


def lighten(color, ratio=0.15):
    return mix(color, "#ffffff", ratio)


def round_rect(canvas, x1, y1, x2, y2, r=12, **kwargs):
    r = max(0, min(r, (x2 - x1) / 2, (y2 - y1) / 2))
    pts = [
        x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
        x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
        x1, y2, x1, y2 - r, x1, y1 + r, x1, y1,
    ]
    return canvas.create_polygon(pts, smooth=True, **kwargs)


# ---------------------------------------------------------------------------
# Widgets desenhados
# ---------------------------------------------------------------------------
class GlassButton(tk.Canvas):
    """Botão arredondado/circular desenhado em Canvas, com hover."""

    def __init__(self, parent, text, command, width=44, height=44, radius=14,
                 bg=ACCENT, fg="#ffffff", page=PAGE, font=None, enabled=True):
        super().__init__(parent, width=width, height=height, bg=page,
                         highlightthickness=0,
                         cursor="hand2" if enabled else "arrow")
        self.text = text
        self.command = command
        self.base = bg
        self.fg = fg
        self.radius = radius
        self.font = font or (FONT, 11, "bold")
        self.enabled = enabled
        self._hover = False
        self.bind("<Configure>", lambda e: self._draw())
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_click)

    def _draw(self):
        self.delete("all")
        w, h = self.winfo_width(), self.winfo_height()
        if w < 4 or h < 4:
            return
        if not self.enabled:
            fill, fg = "#e7ebf3", MUTED
        elif self._hover:
            fill, fg = lighten(self.base), self.fg
        else:
            fill, fg = self.base, self.fg
        round_rect(self, 2, 2, w - 2, h - 2, self.radius, fill=fill, outline="")
        self.create_text(w / 2, h / 2, text=self.text, fill=fg, font=self.font)

    def _on_enter(self, _event):
        self._hover = True
        self._draw()

    def _on_leave(self, _event):
        self._hover = False
        self._draw()

    def _on_click(self, _event):
        if self.enabled and self.command:
            self.command()

    def set_enabled(self, enabled):
        self.enabled = enabled
        self.configure(cursor="hand2" if enabled else "arrow")
        self._draw()


class SearchBox(tk.Canvas):
    """Campo de busca em formato de pílula arredondada."""

    def __init__(self, parent, var, width=240, height=40, page=PAGE):
        super().__init__(parent, width=width, height=height, bg=page,
                         highlightthickness=0)
        self.entry = tk.Entry(self, textvariable=var, bd=0, bg=PANEL, fg=TEXT,
                             font=(FONT, 10), insertbackground=TEXT)
        self._win = self.create_window(16, height // 2, window=self.entry,
                                       anchor="w", width=width - 32, height=24)
        self.bind("<Configure>", self._draw)

    def _draw(self, _event=None):
        self.delete("shape")
        w, h = self.winfo_width(), self.winfo_height()
        if w < 4 or h < 4:
            return
        round_rect(self, 1, 1, w - 1, h - 1, (h - 2) / 2, fill=PANEL,
                   outline=BORDER, tags="shape")
        self.tag_lower("shape")
        self.coords(self._win, 16, h / 2)
        self.itemconfigure(self._win, width=max(w - 32, 10))


class RoundPanel(tk.Canvas):
    """Painel com cantos arredondados que abriga widgets dentro."""

    def __init__(self, parent, radius=18, fill=PANEL, page=PAGE, width=400):
        super().__init__(parent, bg=page, highlightthickness=0, width=width)
        self.radius = radius
        self.fill = fill
        self.inner = tk.Frame(self, bg=fill)
        self._win = None
        self.bind("<Configure>", self._draw)

    def _draw(self, _event=None):
        w, h = self.winfo_width(), self.winfo_height()
        if w < 4 or h < 4:
            return
        self.delete("shape")
        round_rect(self, 1, 1, w - 1, h - 1, self.radius, fill=self.fill,
                   outline=BORDER, tags="shape")
        self.tag_lower("shape")
        if self._win is None:
            self._win = self.create_window(18, 18, window=self.inner,
                                           anchor="nw")
        self.itemconfigure(self._win, width=max(w - 36, 10),
                           height=max(h - 36, 10))


# ---------------------------------------------------------------------------
# Diálogo de cadastro / edição
# ---------------------------------------------------------------------------
class GameDialog(tk.Toplevel):
    def __init__(self, master, game=None):
        super().__init__(master)
        self.title("Editar jogo" if game else "Novo jogo")
        self.configure(bg=PAGE)
        self.resizable(False, False)
        self.result = None
        self.game = dict(game) if game else None
        self.transient(master)
        self.grab_set()

        pad = {"padx": 22, "pady": 4}
        tk.Label(self, text="Título", bg=PAGE, fg=MUTED,
                 font=(FONT, 9)).grid(row=0, column=0, sticky="w", **pad)
        self.title_var = tk.StringVar(value=self.game["title"] if game else "")
        title_entry = self._entry(self.title_var)
        title_entry.grid(row=1, column=0, columnspan=2, sticky="ew", padx=22)

        tk.Label(self, text="Gênero", bg=PAGE, fg=MUTED,
                 font=(FONT, 9)).grid(row=2, column=0, sticky="w", **pad)
        tk.Label(self, text="Preço (R$)", bg=PAGE, fg=MUTED,
                 font=(FONT, 9)).grid(row=2, column=1, sticky="w", **pad)
        self.genre_var = tk.StringVar(
            value=self.game["genre"] if game else GENRES[0])
        genre_box = ttk.Combobox(self, textvariable=self.genre_var,
                                 values=GENRES, width=22, font=(FONT, 10),
                                 style="Light.TCombobox")
        genre_box.grid(row=3, column=0, sticky="ew", padx=22)
        self.price_var = tk.StringVar(
            value=f"{self.game['price']:.2f}" if game else "0.00")
        self._entry(self.price_var, width=12).grid(
            row=3, column=1, sticky="ew", padx=(0, 22))

        tk.Label(self, text="Estoque (quantidade de keys)", bg=PAGE, fg=MUTED,
                 font=(FONT, 9)).grid(row=4, column=0, sticky="w", **pad)
        self.stock_var = tk.StringVar(
            value=str(self.game["stock"]) if game else "1")
        self._entry(self.stock_var, width=12).grid(
            row=5, column=0, sticky="w", padx=22)

        tk.Label(self, text="Descrição", bg=PAGE, fg=MUTED,
                 font=(FONT, 9)).grid(row=6, column=0, sticky="w", **pad)
        self.desc_text = tk.Text(
            self, bg=PANEL, fg=TEXT, relief="flat", insertbackground=TEXT,
            font=(FONT, 10), width=48, height=5, wrap="word",
            highlightthickness=1, highlightbackground=BORDER,
            highlightcolor=ACCENT, padx=10, pady=8)
        self.desc_text.grid(row=7, column=0, columnspan=2, sticky="ew", padx=22)
        if game:
            self.desc_text.insert("1.0", game.get("description", ""))

        tk.Label(self, text="Imagem da capa (opcional)", bg=PAGE, fg=MUTED,
                 font=(FONT, 9)).grid(row=8, column=0, sticky="w", **pad)
        img_row = tk.Frame(self, bg=PAGE)
        img_row.grid(row=9, column=0, columnspan=2, sticky="ew", padx=22)
        self.image_path = None
        GlassButton(img_row, "Escolher imagem", self._pick_image, width=140,
                    height=36, radius=18, bg=CARD_ALT, fg=TEXT,
                    font=(FONT, 10)).pack(side="left")
        self.image_label = tk.Label(
            img_row, text=(game.get("image") if game else "nenhuma"),
            bg=PAGE, fg=MUTED, font=(FONT, 9))
        self.image_label.pack(side="left", padx=10)

        buttons = tk.Frame(self, bg=PAGE)
        buttons.grid(row=10, column=0, columnspan=2, sticky="e", padx=22,
                     pady=18)
        GlassButton(buttons, "Cancelar", self.destroy, width=110, height=40,
                    radius=20, bg=CARD_ALT, fg=TEXT, font=(FONT, 10)).pack(
            side="right", padx=(8, 0))
        GlassButton(buttons, "Salvar", self._save, width=110, height=40,
                    radius=20, bg=ACCENT, fg="#ffffff",
                    font=(FONT, 10, "bold")).pack(side="right")

        self.bind("<Return>", lambda e: self._save())
        self.bind("<Escape>", lambda e: self.destroy())
        title_entry.focus_set()
        self.wait_visibility()
        self._center(master)

    def _entry(self, var, width=40):
        return tk.Entry(self, textvariable=var, bg=PANEL, fg=TEXT,
                        relief="flat", font=(FONT, 11), width=width,
                        insertbackground=TEXT, highlightthickness=1,
                        highlightbackground=BORDER, highlightcolor=ACCENT)

    def _center(self, master):
        self.update_idletasks()
        x = master.winfo_x() + (master.winfo_width() - self.winfo_width()) // 2
        y = master.winfo_y() + (master.winfo_height() - self.winfo_height()) // 3
        self.geometry(f"+{max(x, 0)}+{max(y, 0)}")

    def _pick_image(self):
        path = filedialog.askopenfilename(
            parent=self, title="Escolher imagem da capa",
            filetypes=[("Imagens",
                        "*.png *.jpg *.jpeg *.webp *.bmp *.gif *.tif *.tiff"),
                       ("Todos os arquivos", "*.*")])
        if path:
            self.image_path = path
            self.image_label.config(text=Path(path).name)

    def _save(self):
        title = self.title_var.get().strip()
        if not title:
            messagebox.showwarning("Ops", "Dá um título pro jogo.",
                                   parent=self)
            return
        try:
            price = round(float(self.price_var.get().replace(",", ".")), 2)
            if price < 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Ops", "Preço inválido. Use algo como 59.90.",
                                   parent=self)
            return
        try:
            stock = int(self.stock_var.get())
            if stock < 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Ops", "Estoque precisa ser um número "
                                   "inteiro maior ou igual a 0.", parent=self)
            return

        game = self.game or {}
        game.update({
            "title": title,
            "genre": self.genre_var.get().strip() or "Outro",
            "price": price,
            "stock": stock,
            "description": self.desc_text.get("1.0", "end").strip(),
            "color": game.get("color") or COVER_COLORS[
                len(title) % len(COVER_COLORS)],
        })
        if "id" not in game:
            game["id"] = str(uuid.uuid4())
        if self.image_path:
            slug = slugify(title)
            if prepare_image(self.image_path, slug):
                game["image"] = f"covers/{slug}.png"
                game["thumb"] = f"covers/{slug}_thumb.png"
            else:
                messagebox.showwarning(
                    "Imagem",
                    "Não consegui preparar a imagem. O jogo será salvo "
                    "com a capa colorida padrão.", parent=self)
        self.result = game
        self.destroy()


# ---------------------------------------------------------------------------
# Janela principal
# ---------------------------------------------------------------------------
CARD_H = 74
CARD_GAP = 10


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Open Key - Catálogo de Keys")
        self.geometry("1180x760")
        self.minsize(940, 620)
        self.configure(bg=PAGE)
        self.attributes("-alpha", 0.97)
        try:
            self.iconbitmap(str(RES_DIR / "app.ico"))
        except tk.TclError:
            pass

        self.games = load_games()
        self.filtered = []
        self.selected_id = None
        self.hover_id = None
        self.card_bg = {}
        self.card_rows = []
        self._img_cache = {}

        self._setup_styles()
        self._build_ui()
        self.refresh()

    # -- estilos ------------------------------------------------------------
    def _setup_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Light.TCombobox", fieldbackground=PANEL,
                        background=PANEL, foreground=TEXT, arrowcolor=MUTED,
                        bordercolor=BORDER, lightcolor=PANEL,
                        darkcolor=PANEL, padding=6)
        style.map("Light.TCombobox",
                  fieldbackground=[("readonly", PANEL)],
                  foreground=[("readonly", TEXT)],
                  selectbackground=[("readonly", PANEL)],
                  selectforeground=[("readonly", TEXT)])
        self.option_add("*TCombobox*Listbox.background", PANEL)
        self.option_add("*TCombobox*Listbox.foreground", TEXT)
        self.option_add("*TCombobox*Listbox.selectBackground", ACCENT)
        self.option_add("*TCombobox*Listbox.selectForeground", "#ffffff")
        self.option_add("*TCombobox*Listbox.font", (FONT, 10))

    # -- layout -------------------------------------------------------------
    def _build_ui(self):
        header = tk.Frame(self, bg=PAGE, padx=28, pady=18)
        header.pack(fill="x")

        brand = tk.Frame(header, bg=PAGE)
        brand.pack(side="left")
        tk.Label(brand, text="Open Key", bg=PAGE, fg=TEXT,
                 font=(FONT, 22, "bold")).pack(anchor="w")
        tk.Label(brand, text="Catálogo de keys de jogos", bg=PAGE, fg=MUTED,
                 font=(FONT, 9)).pack(anchor="w")

        controls = tk.Frame(header, bg=PAGE)
        controls.pack(side="right")

        GlassButton(controls, "+", self.add_game, width=42, height=42,
                    radius=21, bg=ACCENT, fg="#ffffff",
                    font=(FONT, 15, "bold")).pack(side="right", padx=(10, 0))

        self.genre_filter = tk.StringVar(value="Todos")
        genre_box = ttk.Combobox(controls, textvariable=self.genre_filter,
                                 values=["Todos"] + GENRES, state="readonly",
                                 width=13, font=(FONT, 10),
                                 style="Light.TCombobox")
        genre_box.pack(side="right", padx=(10, 0))
        genre_box.bind("<<ComboboxSelected>>", lambda e: self.refresh())

        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *a: self.refresh())
        SearchBox(controls, self.search_var).pack(side="right", padx=(8, 0))
        tk.Label(controls, text="Buscar", bg=PAGE, fg=MUTED,
                 font=(FONT, 10)).pack(side="right")

        body = tk.Frame(self, bg=PAGE, padx=28)
        body.pack(fill="both", expand=True, pady=(0, 10))

        self.list_canvas = tk.Canvas(body, bg=PAGE, highlightthickness=0)
        self.list_canvas.pack(side="left", fill="both", expand=True)
        self.list_canvas.bind("<Configure>", lambda e: self._draw_cards())
        self.list_canvas.bind("<Motion>", self._on_motion)
        self.list_canvas.bind("<Button-1>", self._on_click)
        self.list_canvas.bind("<MouseWheel>", self._on_wheel)
        self.list_canvas.bind("<Leave>", lambda e: self._set_hover(None))

        self.details = RoundPanel(body, width=400)
        self.details.pack(side="right", fill="y", padx=(18, 0))

        inner = self.details.inner

        self.cover = tk.Canvas(inner, height=150, bg=PANEL,
                              highlightthickness=0)
        self.cover.pack(fill="x")
        self.cover.bind("<Configure>", lambda e: self._draw_cover())

        self.detail_title = tk.Label(
            inner, text="", bg=PANEL, fg=TEXT, font=(FONT, 17, "bold"),
            anchor="w", justify="left", wraplength=320)
        self.detail_title.pack(fill="x", pady=(14, 2))

        self.detail_meta = tk.Label(inner, text="", bg=PANEL, fg=MUTED,
                                    font=(FONT, 9), anchor="w")
        self.detail_meta.pack(fill="x")

        self.detail_price = tk.Label(inner, text="", bg=PANEL, fg=GREEN,
                                     font=(FONT, 20, "bold"), anchor="w")
        self.detail_price.pack(fill="x", pady=(8, 0))

        self.detail_desc = tk.Label(inner, text="", bg=PANEL, fg=TEXT,
                                    font=(FONT, 10), wraplength=320,
                                    justify="left", anchor="nw")
        self.detail_desc.pack(fill="both", expand=True, pady=(8, 8))

        self.buy_button = GlassButton(
            inner, "Comprar key", self.buy_game, width=320, height=46,
            radius=23, bg=ACCENT, fg="#ffffff", font=(FONT, 11, "bold"))
        self.buy_button.pack(fill="x", pady=(0, 10))

        actions = tk.Frame(inner, bg=PANEL)
        actions.pack(fill="x")
        GlassButton(actions, "Editar", self.edit_game, width=92, height=38,
                    radius=19, bg=CARD_ALT, fg=TEXT,
                    font=(FONT, 10)).pack(side="left")
        GlassButton(actions, "x", self.delete_game, width=38, height=38,
                    radius=19, bg=CARD_ALT, fg=RED,
                    font=(FONT, 13, "bold")).pack(side="left", padx=(8, 0))

        footer = tk.Frame(self, bg=PAGE, padx=28)
        footer.pack(fill="x", pady=(0, 12))
        self.count_label = tk.Label(footer, text="", bg=PAGE, fg=MUTED,
                                    font=(FONT, 9))
        self.count_label.pack(side="left")
        tk.Label(footer,
                 text="Pagamento será integrado em breve - por enquanto o app é só catálogo",
                 bg=PAGE, fg=MUTED, font=(FONT, 8)).pack(side="right")

        self._show_empty_details()

    # -- lista de cartões ---------------------------------------------------
    def _card_at(self, y):
        for top, bottom, gid in self.card_rows:
            if top <= y <= bottom:
                return gid
        return None

    def _on_motion(self, event):
        self._set_hover(self._card_at(self.list_canvas.canvasy(event.y)))

    def _set_hover(self, gid):
        if gid == self.hover_id:
            return
        old, self.hover_id = self.hover_id, gid
        for cid, is_hover in ((old, False), (gid, True)):
            if cid and cid in self.card_bg:
                selected = cid == self.selected_id
                self.list_canvas.itemconfigure(
                    self.card_bg[cid],
                    fill=ACCENT_SOFT if selected else (HOVER if is_hover else PANEL),
                    outline=ACCENT if selected else BORDER)

    def _on_click(self, event):
        gid = self._card_at(self.list_canvas.canvasy(event.y))
        if gid:
            self.selected_id = gid
            self._draw_cards()
            game = self._selected_game()
            if game:
                self._show_details(game)

    def _on_wheel(self, event):
        self.list_canvas.yview_scroll(int(-event.delta / 120), "units")

    def _draw_cards(self):
        c = self.list_canvas
        c.delete("all")
        self.card_bg = {}
        self.card_rows = []
        w = c.winfo_width()
        if w <= 1:
            return
        y = 4
        if not self.filtered:
            c.create_text(w / 2, 90, text="Nenhum jogo encontrado",
                          fill=MUTED, font=(FONT, 12))
            c.configure(scrollregion=(0, 0, w, 180))
            return
        for g in self.filtered:
            x0, x1 = 6, w - 10
            selected = g["id"] == self.selected_id
            hovered = g["id"] == self.hover_id
            fill = ACCENT_SOFT if selected else (HOVER if hovered else PANEL)
            outline = ACCENT if selected else BORDER
            self.card_bg[g["id"]] = round_rect(
                c, x0, y, x1, y + CARD_H, 15, fill=fill, outline=outline)

            av = 46
            ax, ay = x0 + 14, y + (CARD_H - av) / 2
            thumb = self._load_image(g.get("thumb"))
            if thumb is not None:
                c.create_image(ax + 1, ay + 1, anchor="nw", image=thumb)
            else:
                c.create_oval(ax, ay, ax + av, ay + av,
                              fill=g.get("color", ACCENT), outline="")
                c.create_text(ax + av / 2, ay + av / 2,
                              text=initials(g["title"]), fill="#ffffff",
                              font=(FONT, 13, "bold"))

            c.create_text(x0 + 74, y + 24, text=g["title"], anchor="w",
                          fill=TEXT, font=(FONT, 12, "bold"))
            stock = g["stock"]
            meta = g.get("genre", "") + "  ·  " + (
                "esgotado" if stock == 0 else f"{stock} em estoque")
            c.create_text(x0 + 74, y + 46, text=meta, anchor="w",
                          fill=RED if stock == 0 else MUTED, font=(FONT, 9))

            c.create_text(x1 - 16, y + CARD_H / 2, text=brl(g["price"]),
                          anchor="e", fill=GREEN if stock else MUTED,
                          font=(FONT, 12, "bold"))

            self.card_rows.append((y, y + CARD_H, g["id"]))
            y += CARD_H + CARD_GAP
        c.configure(scrollregion=(0, 0, w, y))

    # -- dados --------------------------------------------------------------
    def refresh(self):
        term = self.search_var.get().strip().lower()
        genre = self.genre_filter.get()
        self.filtered = [
            g for g in self.games
            if (not term or term in g["title"].lower()
                or term in g.get("genre", "").lower())
            and (genre == "Todos" or g.get("genre") == genre)
        ]
        self.filtered.sort(key=lambda g: g["title"].lower())

        self.count_label.config(
            text=f"{len(self.filtered)} de {len(self.games)} jogos no catálogo")

        if self.selected_id and not any(
                g["id"] == self.selected_id for g in self.filtered):
            self.selected_id = None
        self.hover_id = None
        self._draw_cards()

        game = self._selected_game()
        if game:
            self._show_details(game)
        else:
            self._show_empty_details()

    def _selected_game(self):
        for g in self.games:
            if g["id"] == self.selected_id:
                return g
        return None

    # -- painel de detalhes --------------------------------------------------
    def _load_image(self, rel_path, subsample=2):
        """Carrega e cacheia um PNG do projeto já reduzido à metade."""
        if not rel_path:
            return None
        key = (rel_path, subsample)
        if key not in self._img_cache:
            photo = None
            full = APP_DIR / rel_path
            if not full.exists():
                full = RES_DIR / rel_path
            if full.exists():
                try:
                    photo = tk.PhotoImage(file=str(full))
                    if subsample > 1:
                        photo = photo.subsample(subsample)
                except tk.TclError:
                    photo = None
            self._img_cache[key] = photo
        return self._img_cache[key]

    def _draw_cover(self):
        c = self.cover
        c.delete("all")
        w, h = c.winfo_width(), c.winfo_height()
        if w < 4 or h < 4:
            return
        game = self._selected_game()
        photo = self._load_image(game.get("image")) if game else None
        if photo is not None:
            c.create_image(w / 2, 0, anchor="n", image=photo)
        elif game:
            round_rect(c, 0, 0, w, h, 16, fill=game.get("color", ACCENT),
                       outline="")
            c.create_text(w / 2, h / 2, text=initials(game["title"]),
                          fill="#ffffff", font=(FONT, 40, "bold"))
        else:
            round_rect(c, 0, 0, w, h, 16, fill=CARD_ALT, outline=BORDER)
            c.create_text(w / 2, h / 2, text="Selecione um jogo", fill=MUTED,
                          font=(FONT, 13))

    def _show_details(self, game):
        self.detail_title.config(text=game["title"])
        stock = game["stock"]
        self.detail_meta.config(
            text=game.get("genre", "") + "  ·  " + (
                "esgotado" if stock == 0 else f"{stock} em estoque"))
        self.detail_price.config(text=brl(game["price"]),
                                 fg=GREEN if stock else MUTED)
        self.detail_desc.config(text=game.get("description") or "Sem descrição.")
        self.buy_button.text = "Esgotado" if stock == 0 else "Comprar key"
        self.buy_button.set_enabled(stock > 0)
        self._draw_cover()

    def _show_empty_details(self):
        self.detail_title.config(text="Nenhum jogo selecionado")
        self.detail_meta.config(text="Escolha um jogo na lista ao lado")
        self.detail_price.config(text="", fg=GREEN)
        self.detail_desc.config(
            text="Aqui aparecem capa, descrição, preço e estoque de keys "
                 "do jogo escolhido.")
        self.buy_button.text = "Comprar key"
        self.buy_button.set_enabled(False)
        self._draw_cover()

    # -- ações --------------------------------------------------------------
    def buy_game(self):
        game = self._selected_game()
        if not game:
            return
        messagebox.showinfo(
            "Pagamento em breve",
            f"Você escolheu:\n\n{game['title']}\n{brl(game['price'])}\n\n"
            "A compra ainda não está ativa: o pagamento será integrado "
            "numa próxima etapa.", parent=self)

    def add_game(self):
        dialog = GameDialog(self)
        self.wait_window(dialog)
        if dialog.result:
            self.games.append(dialog.result)
            save_games(self.games)
            self.selected_id = dialog.result["id"]
            self._img_cache.clear()
            self.refresh()

    def edit_game(self):
        game = self._selected_game()
        if not game:
            return
        dialog = GameDialog(self, game)
        self.wait_window(dialog)
        if dialog.result:
            idx = self.games.index(game)
            self.games[idx] = dialog.result
            save_games(self.games)
            self._img_cache.clear()
            self.refresh()

    def delete_game(self):
        game = self._selected_game()
        if not game:
            return
        if messagebox.askyesno("Excluir jogo",
                              f"Remover \"{game['title']}\" do catálogo?",
                              parent=self):
            self.games.remove(game)
            save_games(self.games)
            self.selected_id = None
            self.refresh()


def main():
    App().mainloop()


if __name__ == "__main__":
    main()
