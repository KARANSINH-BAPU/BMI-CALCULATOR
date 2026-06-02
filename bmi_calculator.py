
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import datetime
import math
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.dates as mdates

# ═══════════════════════════════════════════════════════════
#  DATABASE
# ═══════════════════════════════════════════════════════════
DB_FILE = "bmi_data.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS bmi_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            weight REAL,
            height REAL,
            bmi REAL,
            category TEXT,
            date TEXT,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)
    conn.commit()
    conn.close()

def get_or_create_user(name):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("INSERT OR IGNORE INTO users (name) VALUES (?)", (name,))
    conn.commit()
    c.execute("SELECT id FROM users WHERE name=?", (name,))
    uid = c.fetchone()[0]
    conn.close()
    return uid

def save_record(uid, weight, height, bmi, category):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    c.execute(
        "INSERT INTO bmi_records (user_id, weight, height, bmi, category, date) VALUES (?,?,?,?,?,?)",
        (uid, weight, height, bmi, category, date)
    )
    conn.commit()
    conn.close()

def get_history(uid):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute(
        "SELECT weight, height, bmi, category, date FROM bmi_records WHERE user_id=? ORDER BY date",
        (uid,)
    )
    rows = c.fetchall()
    conn.close()
    return rows

def get_all_users():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT name FROM users ORDER BY name")
    rows = [r[0] for r in c.fetchall()]
    conn.close()
    return rows

# ═══════════════════════════════════════════════════════════
#  BMI LOGIC
# ═══════════════════════════════════════════════════════════
def calculate_bmi(weight_kg, height_cm):
    h_m = height_cm / 100
    return round(weight_kg / (h_m ** 2), 1)

def categorize(bmi):
    if bmi < 18.5:
        return "Underweight", "#60A5FA"
    elif bmi < 25:
        return "Normal Weight", "#34D399"
    elif bmi < 30:
        return "Overweight", "#FBBF24"
    else:
        return "Obese", "#F87171"

def bmi_tip(category):
    tips = {
        "Underweight":  "Consider a nutrient-rich diet and consult a dietitian for a personalised plan.",
        "Normal Weight":"Great job! Keep up your healthy habits — exercise regularly and eat balanced meals.",
        "Overweight":   "Try incorporating regular cardio, strength training, and a calorie-conscious diet.",
        "Obese":        "Please consult a healthcare professional for a safe and structured weight-loss plan.",
    }
    icons = {
        "Underweight": "💙", "Normal Weight": "✅", "Overweight": "⚠️", "Obese": "🚨"
    }
    return icons.get(category, "") + "  " + tips.get(category, "")

# ═══════════════════════════════════════════════════════════
#  DESIGN TOKENS
# ═══════════════════════════════════════════════════════════
BG       = "#080C14"
SURFACE  = "#0F1929"
CARD     = "#111827"
CARD2    = "#1A2235"
ACCENT   = "#6366F1"
ACCENT2  = "#8B5CF6"
GRAD_A   = "#6366F1"
GRAD_B   = "#8B5CF6"
TEXT     = "#F1F5F9"
SUBTEXT  = "#8896A4"
MUTED    = "#3D4F6B"
BORDER   = "#1E2D42"
SUCCESS  = "#34D399"
WARNING  = "#FBBF24"
DANGER   = "#F87171"
BLUE     = "#60A5FA"
FONT     = "Segoe UI"

CAT_COLORS = {
    "Underweight": BLUE,
    "Normal Weight": SUCCESS,
    "Overweight": WARNING,
    "Obese": DANGER,
}

# ═══════════════════════════════════════════════════════════
#  CUSTOM WIDGETS
# ═══════════════════════════════════════════════════════════
class GlowButton(tk.Frame):
    """A modern gradient-look button with hover animation."""
    def __init__(self, parent, text, command=None, btn_width=260, btn_height=44, bg=CARD):
        super().__init__(parent, bg=bg)
        self._text = text
        self._command = command
        self._bw = btn_width
        self._bh = btn_height
        self._canvas = tk.Canvas(self, width=btn_width, height=btn_height,
                                  bg=bg, highlightthickness=0, cursor="hand2")
        self._canvas.pack()
        self._hovered = False
        self._draw(False)
        self._canvas.bind("<Enter>",    self._on_enter)
        self._canvas.bind("<Leave>",    self._on_leave)
        self._canvas.bind("<Button-1>", self._on_click)

    def _draw(self, hovered):
        self._canvas.delete("all")
        r = 10
        w, h = self._bw, self._bh
        self._canvas.create_polygon(
            r, 0,  w-r, 0,
            w, r,  w, h-r,
            w-r, h, r, h,
            0, h-r, 0, r,
            smooth=True,
            fill=ACCENT2 if hovered else ACCENT,
            outline=""
        )
        self._canvas.create_text(w//2, h//2, text=self._text,
                                  font=(FONT, 11, "bold"), fill="white")

    def _on_enter(self, e):
        self._hovered = True
        self._draw(True)

    def _on_leave(self, e):
        self._hovered = False
        self._draw(False)

    def _on_click(self, e):
        if self._command:
            self._command()


class ModernEntry(tk.Frame):
    """A styled entry with floating label appearance."""
    def __init__(self, parent, label="", suffix="", **kw):
        super().__init__(parent, bg=CARD2, highlightbackground=BORDER,
                         highlightthickness=1)
        self.suffix_var = tk.StringVar(value=suffix)
        inner = tk.Frame(self, bg=CARD2)
        inner.pack(fill="x", padx=12, pady=6)
        if label:
            tk.Label(inner, text=label, font=(FONT, 8), bg=CARD2, fg=SUBTEXT).pack(anchor="w")
        row = tk.Frame(inner, bg=CARD2)
        row.pack(fill="x")
        self.var = tk.StringVar()
        self.entry = tk.Entry(row, textvariable=self.var, font=(FONT, 13),
                              bg=CARD2, fg=TEXT, insertbackground=ACCENT,
                              relief="flat", bd=0)
        self.entry.pack(side="left", fill="x", expand=True, ipady=2)
        self.suffix_lbl = tk.Label(row, textvariable=self.suffix_var,
                                   font=(FONT, 10), bg=CARD2, fg=SUBTEXT)
        self.suffix_lbl.pack(side="left", padx=(4, 0))
        self.entry.bind("<FocusIn>",  self._focus_in)
        self.entry.bind("<FocusOut>", self._focus_out)

    def _focus_in(self, e):
        self.config(highlightbackground=ACCENT, highlightthickness=1)

    def _focus_out(self, e):
        self.config(highlightbackground=BORDER, highlightthickness=1)

    def get(self):
        return self.var.get()

    def set_suffix(self, s):
        self.suffix_var.set(s)


class StatCard(tk.Frame):
    """A small stat/info card."""
    def __init__(self, parent, icon, label, value="--", color=ACCENT):
        super().__init__(parent, bg=CARD2, padx=14, pady=10)
        self.config(highlightbackground=BORDER, highlightthickness=1)
        top = tk.Frame(self, bg=CARD2)
        top.pack(anchor="w")
        tk.Label(top, text=icon, font=(FONT, 14), bg=CARD2, fg=color).pack(side="left")
        tk.Label(top, text=f"  {label}", font=(FONT, 8), bg=CARD2, fg=SUBTEXT).pack(side="left")
        self.val_lbl = tk.Label(self, text=value, font=(FONT, 17, "bold"), bg=CARD2, fg=color)
        self.val_lbl.pack(anchor="w", pady=(2, 0))

    def update(self, value, color=None):
        self.val_lbl.config(text=value)
        if color:
            self.val_lbl.config(fg=color)


# ═══════════════════════════════════════════════════════════
#  GAUGE CANVAS  (animated half-ring)
# ═══════════════════════════════════════════════════════════
class GaugeCanvas(tk.Canvas):
    SEGS = [
        (180, 45, "#60A5FA", "Underweight"),
        (135, 45, "#34D399", "Normal"),
        (90,  45, "#FBBF24", "Overweight"),
        (45,  45, "#F87171", "Obese"),
    ]

    def __init__(self, parent, size=220):
        self._size = size
        super().__init__(parent, width=size, height=size//2 + 28,
                         bg=CARD, highlightthickness=0)
        self._current_angle = 180.0
        self._target_angle  = 180.0
        self._after_id = None
        self.draw(None)

    def draw(self, bmi_value):
        self.delete("all")
        cx = self._size // 2
        cy = self._size // 2 + 10
        R  = self._size // 2 - 14
        r  = R - 22   # inner radius for donut

        # Draw arc segments (donut style)
        start = 180
        for _, sweep, color, _ in self.SEGS:
            self.create_arc(cx-R, cy-R, cx+R, cy+R,
                            start=start, extent=-sweep,
                            style="arc", outline=color, width=22)
            start -= sweep

        # Needle
        if bmi_value is not None:
            ang = self._current_angle
            rad = math.radians(ang)
            nx = cx + (R - 11) * math.cos(rad)
            ny = cy - (R - 11) * math.sin(rad)
            # Shadow
            self.create_line(cx+1, cy+1, nx+1, ny+1, fill="#000000", width=3, capstyle="round")
            self.create_line(cx, cy, nx, ny, fill="white", width=3, capstyle="round")

        # Center hub
        hub_r = 9
        self.create_oval(cx-hub_r, cy-hub_r, cx+hub_r, cy+hub_r,
                         fill=CARD2, outline=BORDER, width=2)

        # BMI label
        if bmi_value is not None:
            self.create_text(cx, cy - R - 10, text=f"{bmi_value}",
                             font=(FONT, 13, "bold"), fill="white")

    def animate_to(self, bmi_value):
        if self._after_id:
            self.after_cancel(self._after_id)
        bmi_clamped = max(10, min(bmi_value, 40))
        self._target_angle  = 180 - ((bmi_clamped - 10) / 30) * 180
        self._bmi_display   = bmi_value
        self._step()

    def _step(self):
        diff = self._target_angle - self._current_angle
        if abs(diff) < 0.5:
            self._current_angle = self._target_angle
            self.draw(self._bmi_display)
            return
        self._current_angle += diff * 0.15
        self.draw(self._bmi_display)
        self._after_id = self.after(16, self._step)


# ═══════════════════════════════════════════════════════════
#  MAIN APPLICATION
# ═══════════════════════════════════════════════════════════
class BMIApp(tk.Tk):
    def __init__(self):
        super().__init__()
        init_db()
        self.title("BMI Calculator Pro")
        self.geometry("1180x740")
        self.minsize(960, 640)
        self.configure(bg=BG)
        self._setup_styles()
        self._build_ui()
        self._refresh_users()

    # ── TTK Styles ──────────────────────────────────────────────────────
    def _setup_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")

        # Notebook
        style.configure("Modern.TNotebook",
                         background=CARD, borderwidth=0, tabmargins=[0, 0, 0, 0])
        style.configure("Modern.TNotebook.Tab",
                         background=CARD2, foreground=SUBTEXT,
                         font=(FONT, 9, "bold"),
                         padding=[20, 8], borderwidth=0)
        style.map("Modern.TNotebook.Tab",
                  background=[("selected", CARD)],
                  foreground=[("selected", TEXT)])

        # Treeview
        style.configure("Modern.Treeview",
                         background=CARD, foreground=TEXT,
                         fieldbackground=CARD, borderwidth=0,
                         rowheight=32, font=(FONT, 9))
        style.configure("Modern.Treeview.Heading",
                         background=CARD2, foreground=SUBTEXT,
                         font=(FONT, 9, "bold"), borderwidth=0, relief="flat")
        style.map("Modern.Treeview",
                  background=[("selected", ACCENT)],
                  foreground=[("selected", "white")])

        # Scrollbar
        style.configure("Modern.Vertical.TScrollbar",
                         background=CARD2, troughcolor=CARD,
                         borderwidth=0, arrowsize=0)

        # Combobox
        style.configure("Modern.TCombobox",
                         fieldbackground=CARD2, background=CARD2,
                         foreground=TEXT, selectbackground=ACCENT,
                         selectforeground="white",
                         insertcolor=ACCENT, borderwidth=0,
                         arrowcolor=SUBTEXT)
        style.map("Modern.TCombobox",
                  fieldbackground=[("readonly", CARD2)],
                  selectbackground=[("readonly", ACCENT)])

    # ── Top Header Bar ───────────────────────────────────────────────────
    def _build_header(self):
        bar = tk.Frame(self, bg=CARD, height=58)
        bar.pack(fill="x")
        bar.pack_propagate(False)

        left = tk.Frame(bar, bg=CARD)
        left.pack(side="left", padx=22, pady=0, fill="y")
        tk.Label(left, text="⚕", font=(FONT, 20), bg=CARD, fg=ACCENT).pack(side="left")
        titles = tk.Frame(left, bg=CARD)
        titles.pack(side="left", padx=8)
        tk.Label(titles, text="BMI Calculator Pro",
                 font=(FONT, 14, "bold"), bg=CARD, fg=TEXT).pack(anchor="w")
        tk.Label(titles, text="Track · Analyse · Improve",
                 font=(FONT, 8), bg=CARD, fg=SUBTEXT).pack(anchor="w")

        # Date/time badge
        now = datetime.datetime.now().strftime("%B %d, %Y")
        badge = tk.Frame(bar, bg=MUTED, padx=10, pady=4)
        badge.pack(side="right", padx=22, pady=14)
        tk.Label(badge, text=f"📅  {now}", font=(FONT, 8), bg=MUTED, fg=SUBTEXT).pack()

        # Separator line
        sep = tk.Frame(self, bg=BORDER, height=1)
        sep.pack(fill="x")

    # ── Main Layout ──────────────────────────────────────────────────────
    def _build_ui(self):
        self._build_header()

        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=18, pady=14)

        # ── LEFT PANEL ──
        left = tk.Frame(body, bg=CARD, width=300)
        left.pack(side="left", fill="y", padx=(0, 14))
        left.pack_propagate(False)
        self._build_left(left)

        # ── RIGHT PANEL ──
        right = tk.Frame(body, bg=BG)
        right.pack(side="left", fill="both", expand=True)
        self._build_right(right)

    # ─────────────────────────────────────────────────────────────────────
    #  LEFT PANEL
    # ─────────────────────────────────────────────────────────────────────
    def _build_left(self, parent):
        pad = {"padx": 16, "pady": 0}

        # Section title
        sec = tk.Frame(parent, bg=CARD)
        sec.pack(fill="x", padx=16, pady=(18, 6))
        tk.Label(sec, text="ENTER DETAILS",
                 font=(FONT, 8, "bold"), bg=CARD, fg=SUBTEXT).pack(anchor="w")
        tk.Frame(sec, bg=ACCENT, height=2, width=40).pack(anchor="w", pady=(3, 0))

        # User name combobox
        tk.Label(parent, text="User Profile", font=(FONT, 9),
                 bg=CARD, fg=SUBTEXT).pack(anchor="w", padx=16, pady=(12, 2))
        self.name_var = tk.StringVar()
        self.name_cb  = ttk.Combobox(parent, textvariable=self.name_var,
                                      font=(FONT, 11), style="Modern.TCombobox")
        self.name_cb.pack(fill="x", padx=16, pady=(0, 10), ipady=6)

        # Unit toggle
        tk.Label(parent, text="Unit System", font=(FONT, 9),
                 bg=CARD, fg=SUBTEXT).pack(anchor="w", padx=16, pady=(0, 4))
        uf = tk.Frame(parent, bg=CARD)
        uf.pack(fill="x", padx=16, pady=(0, 12))
        self.unit_var = tk.StringVar(value="Metric")
        for u in ("Metric", "Imperial"):
            rb = tk.Radiobutton(uf, text=u, variable=self.unit_var, value=u,
                                command=self._toggle_units,
                                bg=CARD, fg=TEXT, selectcolor=ACCENT,
                                activebackground=CARD, activeforeground=TEXT,
                                font=(FONT, 9), indicatoron=False,
                                relief="flat", bd=0, padx=16, pady=6,
                                cursor="hand2")
            rb.pack(side="left", padx=(0, 6))
        self._style_radio_buttons(uf)

        # Weight
        tk.Label(parent, text="Weight", font=(FONT, 9),
                 bg=CARD, fg=SUBTEXT).pack(anchor="w", padx=16, pady=(0, 2))
        self.weight_entry = ModernEntry(parent, suffix="kg")
        self.weight_entry.pack(fill="x", padx=16, pady=(0, 10))

        # Height
        tk.Label(parent, text="Height", font=(FONT, 9),
                 bg=CARD, fg=SUBTEXT).pack(anchor="w", padx=16, pady=(0, 2))
        self.height_entry = ModernEntry(parent, suffix="cm")
        self.height_entry.pack(fill="x", padx=16, pady=(0, 18))

        # Calculate button
        self._calc_btn = GlowButton(parent, "⚡  Calculate BMI",
                                    command=self._calculate,
                                    btn_width=268, btn_height=46, bg=CARD)
        self._calc_btn.pack(padx=16, pady=(0, 18))

        # Divider
        tk.Frame(parent, bg=BORDER, height=1).pack(fill="x", padx=16, pady=(0, 12))

        # BMI Scale legend
        tk.Label(parent, text="BMI SCALE", font=(FONT, 8, "bold"),
                 bg=CARD, fg=SUBTEXT).pack(anchor="w", padx=16, pady=(0, 8))
        scale_items = [
            ("< 18.5",    "Underweight",  BLUE),
            ("18.5–24.9", "Normal",       SUCCESS),
            ("25–29.9",   "Overweight",   WARNING),
            ("≥ 30",      "Obese",        DANGER),
        ]
        for val, cat, col in scale_items:
            row = tk.Frame(parent, bg=CARD)
            row.pack(fill="x", padx=16, pady=3)
            # Color dot
            dot = tk.Canvas(row, width=10, height=10, bg=CARD, highlightthickness=0)
            dot.pack(side="left", padx=(0, 8))
            dot.create_oval(0, 0, 10, 10, fill=col, outline="")
            tk.Label(row, text=f"{val}  —  {cat}",
                     font=(FONT, 9), bg=CARD, fg=SUBTEXT).pack(side="left")

    def _style_radio_buttons(self, frame):
        """Re-color the initially non-selected button."""
        for child in frame.winfo_children():
            child.config(disabledforeground=SUBTEXT)

    def _toggle_units(self):
        if self.unit_var.get() == "Metric":
            self.weight_entry.set_suffix("kg")
            self.height_entry.set_suffix("cm")
        else:
            self.weight_entry.set_suffix("lbs")
            self.height_entry.set_suffix("in")

    # ─────────────────────────────────────────────────────────────────────
    #  RIGHT PANEL
    # ─────────────────────────────────────────────────────────────────────
    def _build_right(self, parent):
        # ── Top result bar ──
        result_bar = tk.Frame(parent, bg=CARD)
        result_bar.pack(fill="x", pady=(0, 14))
        result_bar.grid_columnconfigure(0, weight=1)
        result_bar.grid_columnconfigure(1, weight=0)

        # BMI number + category
        left_info = tk.Frame(result_bar, bg=CARD)
        left_info.pack(side="left", padx=22, pady=18)

        bmi_row = tk.Frame(left_info, bg=CARD)
        bmi_row.pack(anchor="w")
        tk.Label(bmi_row, text="YOUR BMI", font=(FONT, 8, "bold"),
                 bg=CARD, fg=SUBTEXT).pack(anchor="w")
        self.bmi_big = tk.Label(bmi_row, text="—",
                                font=(FONT, 56, "bold"), bg=CARD, fg=ACCENT)
        self.bmi_big.pack(side="left")

        right_info = tk.Frame(left_info, bg=CARD)
        right_info.pack(anchor="w", pady=(4, 0))
        self.cat_lbl = tk.Label(right_info, text="Enter values to calculate",
                                font=(FONT, 14, "bold"), bg=CARD, fg=TEXT)
        self.cat_lbl.pack(anchor="w")
        self.tip_lbl = tk.Label(right_info, text="",
                                font=(FONT, 9), bg=CARD, fg=SUBTEXT,
                                wraplength=380, justify="left")
        self.tip_lbl.pack(anchor="w", pady=(4, 0))

        # Stat mini-cards
        stats_frame = tk.Frame(result_bar, bg=CARD)
        stats_frame.pack(side="left", padx=18, pady=14, fill="y")
        self.stat_weight = StatCard(stats_frame, "⚖️", "Weight", color=ACCENT)
        self.stat_weight.pack(side="left", padx=6, fill="y")
        self.stat_height = StatCard(stats_frame, "📏", "Height", color=ACCENT2)
        self.stat_height.pack(side="left", padx=6, fill="y")
        self.stat_date   = StatCard(stats_frame, "📅", "Last Entry", color=SUBTEXT)
        self.stat_date.pack(side="left", padx=6, fill="y")

        # Gauge
        gauge_frame = tk.Frame(result_bar, bg=CARD)
        gauge_frame.pack(side="right", padx=22, pady=10)
        self.gauge = GaugeCanvas(gauge_frame, size=200)
        self.gauge.pack()
        # Legend under gauge
        leg = tk.Frame(gauge_frame, bg=CARD)
        leg.pack()
        for color, label in [(BLUE, "Under"), (SUCCESS, "Normal"),
                             (WARNING, "Over"), (DANGER, "Obese")]:
            l = tk.Frame(leg, bg=CARD)
            l.pack(side="left", padx=4)
            c = tk.Canvas(l, width=8, height=8, bg=CARD, highlightthickness=0)
            c.pack()
            c.create_oval(0, 0, 8, 8, fill=color, outline="")
            tk.Label(l, text=label, font=(FONT, 7), bg=CARD, fg=SUBTEXT).pack()

        # ── Notebook (History + Trend) ──
        nb_wrapper = tk.Frame(parent, bg=BG)
        nb_wrapper.pack(fill="both", expand=True)

        self.nb = ttk.Notebook(nb_wrapper, style="Modern.TNotebook")
        self.nb.pack(fill="both", expand=True)

        # Tab 1: History
        tab1 = tk.Frame(self.nb, bg=CARD)
        self.nb.add(tab1, text="  📋  History  ")
        self._build_history_tab(tab1)

        # Tab 2: Trend
        tab2 = tk.Frame(self.nb, bg=CARD)
        self.nb.add(tab2, text="  📈  BMI Trend  ")
        self.chart_frame = tab2

        # Tab 3: Insights
        tab3 = tk.Frame(self.nb, bg=CARD)
        self.nb.add(tab3, text="  💡  Insights  ")
        self._build_insights_tab(tab3)

    def _build_history_tab(self, parent):
        cols = ("Date", "Weight", "Height", "BMI", "Category")
        container = tk.Frame(parent, bg=CARD)
        container.pack(fill="both", expand=True, padx=8, pady=8)

        self.tree = ttk.Treeview(container, columns=cols, show="headings",
                                  height=8, style="Modern.Treeview",
                                  selectmode="browse")
        col_widths = {"Date": 160, "Weight": 100, "Height": 100, "BMI": 90, "Category": 130}
        for col in cols:
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor="center", width=col_widths.get(col, 120))

        # Alternating row tags
        self.tree.tag_configure("even", background=CARD)
        self.tree.tag_configure("odd",  background=CARD2)
        self.tree.tag_configure("under",  foreground=BLUE)
        self.tree.tag_configure("normal", foreground=SUCCESS)
        self.tree.tag_configure("over",   foreground=WARNING)
        self.tree.tag_configure("obese",  foreground=DANGER)

        sb = ttk.Scrollbar(container, orient="vertical",
                           command=self.tree.yview,
                           style="Modern.Vertical.TScrollbar")
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

    def _build_insights_tab(self, parent):
        self.insight_frame = parent
        # Content will be filled by _update_insights()
        tk.Label(parent, text="Calculate your BMI to see personalised insights.",
                 font=(FONT, 11), bg=CARD, fg=SUBTEXT).pack(expand=True)

    def _update_insights(self, bmi, cat, history):
        for w in self.insight_frame.winfo_children():
            w.destroy()

        col = CAT_COLORS.get(cat, ACCENT)
        outer = tk.Frame(self.insight_frame, bg=CARD)
        outer.pack(fill="both", expand=True, padx=20, pady=16)

        # ── Summary heading
        tk.Label(outer, text=f"Health Summary for BMI {bmi}",
                 font=(FONT, 13, "bold"), bg=CARD, fg=TEXT).pack(anchor="w", pady=(0, 4))
        cat_bar = tk.Frame(outer, bg=CARD)
        cat_bar.pack(anchor="w", pady=(0, 14))
        dot = tk.Canvas(cat_bar, width=12, height=12, bg=CARD, highlightthickness=0)
        dot.pack(side="left")
        dot.create_oval(0, 0, 12, 12, fill=col, outline="")
        tk.Label(cat_bar, text=f"  {cat}", font=(FONT, 11, "bold"),
                 bg=CARD, fg=col).pack(side="left")

        # ── Cards row
        cards = tk.Frame(outer, bg=CARD)
        cards.pack(fill="x", pady=(0, 14))
        healthy_weight_low  = round(18.5 * ((self._last_height/100)**2), 1)
        healthy_weight_high = round(24.9 * ((self._last_height/100)**2), 1)
        if cat == "Normal Weight":
            note = "✅  You are in the healthy range!"
            note_col = SUCCESS
        elif bmi < 18.5:
            diff = round(healthy_weight_low - self._last_weight, 1)
            note = f"📈  Gain ~{diff} kg to reach healthy range"
            note_col = BLUE
        else:
            diff = round(self._last_weight - healthy_weight_high, 1)
            note = f"📉  Lose ~{diff} kg to reach healthy range"
            note_col = WARNING

        info_items = [
            ("🎯", "Healthy Range", f"{healthy_weight_low}–{healthy_weight_high} kg"),
            ("📊", "Your Status",   note),
            ("📝", "Records",       f"{len(history)} entries"),
        ]
        for icon, label, val in info_items:
            card = tk.Frame(cards, bg=CARD2, padx=14, pady=10)
            card.config(highlightbackground=BORDER, highlightthickness=1)
            card.pack(side="left", padx=(0, 10), fill="y")
            tk.Label(card, text=f"{icon} {label}", font=(FONT, 8),
                     bg=CARD2, fg=SUBTEXT).pack(anchor="w")
            tk.Label(card, text=val, font=(FONT, 10, "bold"),
                     bg=CARD2, fg=TEXT).pack(anchor="w", pady=(3, 0))

        # ── Tips
        tk.Label(outer, text="Personalised Tips",
                 font=(FONT, 10, "bold"), bg=CARD, fg=TEXT).pack(anchor="w", pady=(0, 6))
        tips_map = {
            "Underweight": [
                "🥗  Increase calorie intake with nutrient-dense foods",
                "🏋️  Add strength training to build lean muscle mass",
                "🩺  Consult a dietitian for a personalised meal plan",
                "💊  Check for underlying health conditions",
            ],
            "Normal Weight": [
                "🚶  Maintain at least 150 min of moderate exercise/week",
                "🥦  Keep eating a balanced diet with whole foods",
                "💧  Stay well hydrated — aim for 8 glasses/day",
                "😴  Prioritise 7–9 hours of quality sleep",
            ],
            "Overweight": [
                "🚴  Add 30 min of cardio, 5 days per week",
                "🍽️  Reduce processed foods and added sugars",
                "📱  Track your meals to stay mindful of portions",
                "🧘  Reduce stress — cortisol can drive weight gain",
            ],
            "Obese": [
                "🩺  Consult a healthcare professional promptly",
                "🚶  Start with low-impact exercise like walking or swimming",
                "🥗  Focus on whole foods and reduce caloric density",
                "📋  Set small, achievable milestones for progress",
            ],
        }
        for tip in tips_map.get(cat, []):
            row = tk.Frame(outer, bg=CARD2, padx=12, pady=8)
            row.config(highlightbackground=BORDER, highlightthickness=1)
            row.pack(fill="x", pady=3)
            tk.Label(row, text=tip, font=(FONT, 10), bg=CARD2, fg=TEXT,
                     anchor="w").pack(anchor="w")

    # ─────────────────────────────────────────────────────────────────────
    #  TREND CHART
    # ─────────────────────────────────────────────────────────────────────
    def _show_trend(self, history):
        for w in self.chart_frame.winfo_children():
            w.destroy()

        if len(history) < 2:
            tk.Label(self.chart_frame,
                     text="📊  Need at least 2 records to show the BMI trend.",
                     bg=CARD, fg=SUBTEXT, font=(FONT, 11)).pack(expand=True)
            return

        dates = [datetime.datetime.strptime(r[4], "%Y-%m-%d %H:%M") for r in history]
        bmis  = [r[2] for r in history]

        fig, ax = plt.subplots(figsize=(6.2, 3.2), facecolor=CARD)
        ax.set_facecolor(BG)

        # Zone fills
        ax.axhspan(0,    18.5, alpha=0.06, color=BLUE)
        ax.axhspan(18.5, 25,   alpha=0.06, color=SUCCESS)
        ax.axhspan(25,   30,   alpha=0.06, color=WARNING)
        ax.axhspan(30,   60,   alpha=0.06, color=DANGER)

        # Reference lines
        for y, col in [(18.5, BLUE), (25, SUCCESS), (30, WARNING)]:
            ax.axhline(y, color=col, linestyle="--", linewidth=0.9, alpha=0.5)

        # Plot
        ax.plot(dates, bmis, color=ACCENT, linewidth=2.5,
                marker="o", markersize=7, markerfacecolor=ACCENT2,
                markeredgecolor=CARD, markeredgewidth=2, zorder=3)
        ax.fill_between(dates, bmis, alpha=0.12, color=ACCENT)

        for spine in ax.spines.values():
            spine.set_edgecolor(BORDER)
        ax.tick_params(colors=SUBTEXT, length=0)
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
        plt.xticks(rotation=25, color=SUBTEXT, fontsize=8)
        plt.yticks(color=SUBTEXT, fontsize=8)
        ax.set_ylabel("BMI", color=SUBTEXT, fontsize=9, labelpad=8)
        ax.set_title("BMI Trend Over Time", color=TEXT, fontsize=11,
                     pad=12, fontweight="bold")
        ax.grid(axis="y", color=BORDER, linewidth=0.6, linestyle=":")
        plt.tight_layout(pad=1.2)

        canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=6, pady=6)

    # ─────────────────────────────────────────────────────────────────────
    #  HELPERS
    # ─────────────────────────────────────────────────────────────────────
    def _refresh_users(self):
        users = get_all_users()
        self.name_cb["values"] = users

    def _load_history(self, uid):
        self.tree.delete(*self.tree.get_children())
        history = get_history(uid)
        for i, row in enumerate(history):
            cat_tag = {"Underweight": "under", "Normal Weight": "normal",
                       "Overweight": "over", "Obese": "obese"}.get(row[3], "")
            row_tag = "even" if i % 2 == 0 else "odd"
            unit = "lbs" if self.unit_var.get() == "Imperial" else "kg"
            h_unit = "in" if self.unit_var.get() == "Imperial" else "cm"
            w_disp = row[0]
            h_disp = row[1]
            if self.unit_var.get() == "Imperial":
                w_disp = round(row[0] / 0.453592, 1)
                h_disp = round(row[1] / 2.54, 1)
            self.tree.insert("", "end",
                             values=(row[4], f"{w_disp} {unit}",
                                     f"{h_disp} {h_unit}", row[2], row[3]),
                             tags=(row_tag, cat_tag))
        self._show_trend(history)
        return history

    # ─────────────────────────────────────────────────────────────────────
    #  CALCULATE
    # ─────────────────────────────────────────────────────────────────────
    def _calculate(self):
        name = self.name_var.get().strip()
        if not name:
            messagebox.showwarning("Missing Name", "Please enter or select a user name.")
            return

        try:
            w = float(self.weight_entry.get())
            h = float(self.height_entry.get())
        except ValueError:
            messagebox.showerror("Invalid Input", "Weight and height must be numbers.")
            return

        if self.unit_var.get() == "Imperial":
            w = w * 0.453592
            h = h * 2.54

        if not (1 <= w <= 500):
            messagebox.showwarning("Invalid Weight", "Weight must be between 1–500 kg.")
            return
        if not (50 <= h <= 300):
            messagebox.showwarning("Invalid Height", "Height must be between 50–300 cm.")
            return

        bmi = calculate_bmi(w, h)
        cat, col = categorize(bmi)
        tip = bmi_tip(cat)

        # Store for insights
        self._last_weight = round(w, 1)
        self._last_height = round(h, 1)

        # Update big number
        self.bmi_big.config(text=str(bmi), fg=col)
        self.cat_lbl.config(text=cat, fg=col)
        self.tip_lbl.config(text=tip)

        # Animate gauge
        self.gauge.animate_to(bmi)

        # Stat cards
        w_disp = round(w, 1)
        h_disp = round(h, 1)
        if self.unit_var.get() == "Imperial":
            w_disp = round(w / 0.453592, 1)
            h_disp = round(h / 2.54, 1)
            w_suf, h_suf = "lbs", "in"
        else:
            w_suf, h_suf = "kg", "cm"
        self.stat_weight.update(f"{w_disp} {w_suf}", col)
        self.stat_height.update(f"{h_disp} {h_suf}", col)
        self.stat_date.update(datetime.datetime.now().strftime("%H:%M"), SUBTEXT)

        # Save & reload
        uid = get_or_create_user(name)
        save_record(uid, round(w, 1), round(h, 1), bmi, cat)
        self._refresh_users()
        history = self._load_history(uid)
        self._update_insights(bmi, cat, history)

        # Flash the notebook to Insights tab briefly, then switch back
        self.nb.select(2)


# ═══════════════════════════════════════════════════════════
#  ENTRY POINT
# ═══════════════════════════════════════════════════════════
if __name__ == "__main__":
    app = BMIApp()
    app.mainloop()
