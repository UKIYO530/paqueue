import base64
import json
import os
import sqlite3
import time
import uuid
from datetime import datetime
from flask import Flask, jsonify, render_template_string, request, session
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("PAQUEUE_SECRET_KEY", "paqueue-dev-secret-key-2026")
DB_NAME = os.environ.get("PAQUEUE_DB", "paqueue_v5.db")
ADMIN_DEFAULT_PASSWORD = os.environ.get("PAQUEUE_ADMIN_PASSWORD", "admin123")


def svg_to_data_uri(svg_markup: str) -> str:
    encoded = base64.b64encode(svg_markup.strip().encode("utf-8")).decode("ascii")
    return f"data:image/svg+xml;base64,{encoded}"


# Recolored PaQueue Brand Logo (Midnight Slate #0F172A, Emerald Teal #10B981, Sky Cyan #38BDF8, Pure White #FFFFFF)
PAQUEUE_LOGO_SVG = svg_to_data_uri("""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 240">
  <rect width="240" height="240" rx="44" fill="#0F172A"/>
  <circle cx="52" cy="88" r="10" fill="#FFFFFF"/>
  <path d="M40 105 C40 100 44 98 52 98 C60 98 63 100 63 105 L63 160 C63 163 60 165 57 165 C55 165 53 163 53 160 L53 136 L50 136 L50 160 C50 163 48 165 45 165 C42 165 40 163 40 160 Z" fill="#FFFFFF"/>
  <circle cx="188" cy="88" r="10" fill="#FFFFFF"/>
  <path d="M177 105 C177 100 180 98 188 98 C196 98 200 100 200 105 L200 160 C200 163 198 165 195 165 C192 165 190 163 190 160 L190 136 L187 136 L187 160 C187 163 185 165 182 165 C179 165 177 163 177 160 Z" fill="#FFFFFF"/>
  <circle cx="84" cy="72" r="12" fill="#38BDF8"/>
  <path d="M68 92 C68 86 73 84 84 84 C95 84 99 86 99 92 L99 160 C99 164 96 166 93 166 C90 166 87 164 87 160 L87 128 L81 128 L81 160 C81 164 78 166 75 166 C71 166 68 164 68 160 Z" fill="#38BDF8"/>
  <circle cx="156" cy="72" r="12" fill="#38BDF8"/>
  <path d="M141 92 C141 86 145 84 156 84 C167 84 172 86 172 92 L172 160 C172 164 169 166 165 166 C162 166 159 164 159 160 L159 128 L153 128 L153 160 C153 164 150 166 147 166 C144 166 141 164 141 160 Z" fill="#38BDF8"/>
  <circle cx="120" cy="48" r="15" fill="#10B981"/>
  <path d="M100 74 C100 66 106 64 120 64 C134 64 140 66 140 74 L140 160 C140 164 136 167 132 167 C128 167 125 164 125 160 L125 118 L115 118 L115 160 C115 164 112 167 108 167 C104 167 100 164 100 160 Z" fill="#10B981"/>
  <text x="120" y="210" text-anchor="middle" font-family="system-ui, -apple-system, sans-serif" font-weight="900" font-size="34" letter-spacing="1.5">
    <tspan fill="#FFFFFF">PA</tspan><tspan fill="#10B981">QUEUE</tspan>
  </text>
</svg>
""")

ITEM_ART = {
    "spanish_latte": svg_to_data_uri("""
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 180">
      <defs>
        <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stop-color="#f7e8d8"/><stop offset="100%" stop-color="#e5c5a3"/>
        </linearGradient>
        <linearGradient id="drink" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#4e2c1a"/><stop offset="45%" stop-color="#9c633b"/>
          <stop offset="78%" stop-color="#e8c8a2"/><stop offset="100%" stop-color="#fff4e0"/>
        </linearGradient>
      </defs>
      <rect width="240" height="180" fill="url(#bg)"/>
      <circle cx="195" cy="35" r="40" fill="#ffffff" opacity="0.25"/>
      <rect x="128" y="16" width="8" height="135" rx="4" transform="rotate(11 128 16)" fill="#2d1810"/>
      <path d="M84 48 L156 48 L145 154 Q144 162 136 162 L104 162 Q96 162 95 154 Z" fill="url(#drink)" stroke="#ffffff" stroke-width="3"/>
      <ellipse cx="120" cy="48" rx="36" ry="7" fill="#fff8ef" stroke="#ffffff" stroke-width="2"/>
    </svg>
    """),
    "caramel_macchiato": svg_to_data_uri("""
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 180">
      <defs>
        <linearGradient id="bg2" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stop-color="#fce9cf"/><stop offset="100%" stop-color="#eab87c"/>
        </linearGradient>
        <linearGradient id="mac" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#fff7ea"/><stop offset="28%" stop-color="#6b3818"/>
          <stop offset="65%" stop-color="#d59b62"/><stop offset="100%" stop-color="#f7dfc2"/>
        </linearGradient>
      </defs>
      <rect width="240" height="180" fill="url(#bg2)"/>
      <path d="M84 54 L156 54 L145 154 Q144 162 136 162 L104 162 Q96 162 95 154 Z" fill="url(#mac)" stroke="#ffffff" stroke-width="3"/>
      <path d="M90 54 Q120 32 150 54 Z" fill="#fffaf2"/>
      <path d="M96 48 Q112 58 124 46 T146 50" fill="none" stroke="#c86d1f" stroke-width="4" stroke-linecap="round"/>
    </svg>
    """),
    "matcha_espresso": svg_to_data_uri("""
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 180">
      <defs>
        <linearGradient id="bg3" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stop-color="#e5f2df"/><stop offset="100%" stop-color="#b7d7ad"/>
        </linearGradient>
        <linearGradient id="fusion" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#3b2012"/><stop offset="30%" stop-color="#5e341e"/>
          <stop offset="56%" stop-color="#f5efe6"/><stop offset="72%" stop-color="#6ca34d"/>
          <stop offset="100%" stop-color="#3f7328"/>
        </linearGradient>
      </defs>
      <rect width="240" height="180" fill="url(#bg3)"/>
      <rect x="130" y="16" width="8" height="136" rx="4" transform="rotate(10 130 16)" fill="#2e541e"/>
      <path d="M84 48 L156 48 L145 154 Q144 162 136 162 L104 162 Q96 162 95 154 Z" fill="url(#fusion)" stroke="#ffffff" stroke-width="3"/>
      <ellipse cx="120" cy="48" rx="36" ry="7" fill="#4f2b19" stroke="#ffffff" stroke-width="2"/>
    </svg>
    """),
    "croissant": svg_to_data_uri("""
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 180">
      <defs>
        <linearGradient id="bg4" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stop-color="#fdf0d5"/><stop offset="100%" stop-color="#f0cba0"/>
        </linearGradient>
        <linearGradient id="pastry" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stop-color="#f5b855"/><stop offset="55%" stop-color="#d98324"/><stop offset="100%" stop-color="#a85712"/>
        </linearGradient>
      </defs>
      <rect width="240" height="180" fill="url(#bg4)"/>
      <ellipse cx="120" cy="134" rx="76" ry="18" fill="#ffffff" opacity="0.7"/>
      <path d="M52 122 C54 78, 94 56, 120 56 C146 56, 186 78, 188 122 C176 132, 160 124, 152 114 C138 104, 102 104, 88 114 C80 124, 64 132, 52 122 Z" fill="url(#pastry)" stroke="#8c450d" stroke-width="2.5"/>
    </svg>
    """),
    "milk_tea": svg_to_data_uri("""
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 180">
      <rect width="240" height="180" fill="#fef3c7"/>
      <rect x="122" y="14" width="12" height="140" rx="5" fill="#10b981"/>
      <path d="M84 48 L156 48 L146 154 Q145 162 136 162 L104 162 Q95 162 94 154 Z" fill="#d9a066" stroke="#ffffff" stroke-width="3"/>
      <circle cx="105" cy="146" r="7" fill="#291d18"/><circle cx="120" cy="148" r="7" fill="#291d18"/>
      <circle cx="135" cy="145" r="7" fill="#291d18"/><circle cx="112" cy="133" r="6.5" fill="#291d18"/>
      <circle cx="128" cy="134" r="6.5" fill="#291d18"/>
    </svg>
    """),
    "haircut": svg_to_data_uri("""
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 180">
      <rect width="240" height="180" fill="#1e293b"/>
      <circle cx="120" cy="90" r="52" fill="#334155"/>
      <circle cx="96" cy="114" r="14" fill="none" stroke="#f59e0b" stroke-width="6"/>
      <circle cx="144" cy="114" r="14" fill="none" stroke="#f59e0b" stroke-width="6"/>
      <line x1="104" y1="103" x2="148" y2="54" stroke="#f8fafc" stroke-width="6" stroke-linecap="round"/>
      <line x1="136" y1="103" x2="92" y2="54" stroke="#f8fafc" stroke-width="6" stroke-linecap="round"/>
    </svg>
    """),
    "default_item": svg_to_data_uri("""
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 180">
      <rect width="240" height="180" fill="#e2e8f0"/>
      <circle cx="120" cy="90" r="46" fill="#0F172A"/>
      <path d="M96 84 L144 84 L138 122 Q137 128 131 128 L109 128 Q103 128 102 122 Z" fill="#10B981"/>
      <path d="M142 92 Q156 92 156 104 Q156 116 140 116" fill="none" stroke="#38BDF8" stroke-width="5"/>
    </svg>
    """),
}

THEME_PRESETS = {
    "paqueue": {
        "preset": "paqueue",
        "label": "PaQueue Official (Emerald)",
        "icon": "⚡",
        "tagline": "Fast Digital Queue & Smart Check-In",
        "primary": "#10b981",
        "accent": "#38bdf8",
        "bg": "#0b1120",
        "surface": "#111c33",
        "surface_alt": "#182542",
        "text": "#f8fafc",
        "muted": "#94a3b8",
        "border": "#263659",
        "banner": "linear-gradient(135deg, #0f172a 0%, #0d3b4c 55%, #059669 100%)",
        "font_heading": "'Space Grotesk', system-ui, sans-serif",
        "dark": True,
    },
    "cafe": {
        "preset": "cafe",
        "label": "Artisan Cafe",
        "icon": "☕",
        "tagline": "Artisanal Brews & Cozy Spaces",
        "primary": "#4a2c20",
        "accent": "#c67c4e",
        "bg": "#f6f1eb",
        "surface": "#ffffff",
        "surface_alt": "#fbf7f2",
        "text": "#261712",
        "muted": "#755b4e",
        "border": "#e7d8c9",
        "banner": "linear-gradient(135deg, #2b1712 0%, #5c3726 58%, #b36b3f 100%)",
        "font_heading": "'Playfair Display', Georgia, serif",
        "dark": False,
    },
    "arcade": {
        "preset": "arcade",
        "label": "Neon Arcade",
        "icon": "🎮",
        "tagline": "Rhythm Arcade Live Queue • SM Manila",
        "primary": "#00d4ff",
        "accent": "#ff2e97",
        "bg": "#0b0e1d",
        "surface": "#151a33",
        "surface_alt": "#1d2345",
        "text": "#f1f5ff",
        "muted": "#9aa6cf",
        "border": "#2d3563",
        "banner": "linear-gradient(135deg, #1b0a3d 0%, #70147a 52%, #0099c4 100%)",
        "font_heading": "'Space Grotesk', system-ui, sans-serif",
        "dark": True,
    },
    "bank": {
        "preset": "bank",
        "label": "Corporate Bank",
        "icon": "🏛️",
        "tagline": "Priority Branch Teller & Client Queue",
        "primary": "#003366",
        "accent": "#d49b00",
        "bg": "#edf2f7",
        "surface": "#ffffff",
        "surface_alt": "#f7fafc",
        "text": "#0f2137",
        "muted": "#52667a",
        "border": "#d4e0ec",
        "banner": "linear-gradient(135deg, #001c3d 0%, #003b73 65%, #005b96 100%)",
        "font_heading": "'Plus Jakarta Sans', system-ui, sans-serif",
        "dark": False,
    },
    "clinic": {
        "preset": "clinic",
        "label": "Clinic & Diagnostics",
        "icon": "🩺",
        "tagline": "Patient Triage, Lab & HMO Queue",
        "primary": "#0f766e",
        "accent": "#0284c7",
        "bg": "#f0fdfa",
        "surface": "#ffffff",
        "surface_alt": "#f4fbfa",
        "text": "#0f292a",
        "muted": "#4b6b6c",
        "border": "#ccebe6",
        "banner": "linear-gradient(135deg, #0b4f4a 0%, #0f766e 58%, #0284c7 100%)",
        "font_heading": "'Plus Jakarta Sans', system-ui, sans-serif",
        "dark": False,
    },
    "barber": {
        "preset": "barber",
        "label": "Barbershop & Salon",
        "icon": "💈",
        "tagline": "Walk-In Grooming & Stylist Queue",
        "primary": "#1e293b",
        "accent": "#d97706",
        "bg": "#f4f3ef",
        "surface": "#ffffff",
        "surface_alt": "#faf9f5",
        "text": "#171717",
        "muted": "#64625d",
        "border": "#e2dfd7",
        "banner": "linear-gradient(135deg, #0f172a 0%, #1e293b 60%, #92400e 100%)",
        "font_heading": "'Playfair Display', Georgia, serif",
        "dark": False,
    },
    "matcha": {
        "preset": "matcha",
        "label": "Milk Tea & Matcha",
        "icon": "🧋",
        "tagline": "Freshly Brewed Tea & Custom Sugar Levels",
        "primary": "#2f5d3a",
        "accent": "#76a35e",
        "bg": "#f1f6f1",
        "surface": "#ffffff",
        "surface_alt": "#f7fbf6",
        "text": "#172b1c",
        "muted": "#56705c",
        "border": "#d6e6d8",
        "banner": "linear-gradient(135deg, #1b3a24 0%, #356841 60%, #6ea158 100%)",
        "font_heading": "'Playfair Display', Georgia, serif",
        "dark": False,
    },
    "bistro": {
        "preset": "bistro",
        "label": "Dining & Samgyupsal",
        "icon": "🥩",
        "tagline": "Live Table Waitlist & Group Seating",
        "primary": "#b91c1c",
        "accent": "#f59e0b",
        "bg": "#fdf6f3",
        "surface": "#ffffff",
        "surface_alt": "#fffaf7",
        "text": "#271412",
        "muted": "#7a5853",
        "border": "#f0d7d1",
        "banner": "linear-gradient(135deg, #690f0f 0%, #b91c1c 60%, #ea580c 100%)",
        "font_heading": "'Plus Jakarta Sans', system-ui, sans-serif",
        "dark": False,
    },
    "campus": {
        "preset": "campus",
        "label": "Campus & Gov't Desk",
        "icon": "🎓",
        "tagline": "Student Records, Enrollment & Window Queue",
        "primary": "#7f1d1d",
        "accent": "#eab308",
        "bg": "#f8fafc",
        "surface": "#ffffff",
        "surface_alt": "#f1f5f9",
        "text": "#1e293b",
        "muted": "#64748b",
        "border": "#e2e8f0",
        "banner": "linear-gradient(135deg, #450a0a 0%, #7f1d1d 60%, #b45309 100%)",
        "font_heading": "'Plus Jakarta Sans', system-ui, sans-serif",
        "dark": False,
    },
}


def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                mobile TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                attributes TEXT NOT NULL DEFAULT '{}'
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS shops (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                category TEXT NOT NULL DEFAULT 'General',
                required_fields TEXT NOT NULL,
                menu TEXT NOT NULL DEFAULT '[]',
                theme TEXT NOT NULL DEFAULT '{}',
                avg_service_minutes INTEGER NOT NULL DEFAULT 5
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS staff_accounts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL,
                shop_id INTEGER,
                FOREIGN KEY (shop_id) REFERENCES shops(id)
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_code TEXT UNIQUE NOT NULL,
                shop_id INTEGER NOT NULL,
                user_id INTEGER,
                customer_fields TEXT NOT NULL,
                items TEXT NOT NULL,
                session_note TEXT DEFAULT '',
                priority_type TEXT NOT NULL DEFAULT 'REGULAR',
                status TEXT NOT NULL,
                queue_number INTEGER,
                eta_minutes INTEGER,
                call_count INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                accepted_at REAL,
                FOREIGN KEY (shop_id) REFERENCES shops(id)
            )
        """)

        if conn.execute("SELECT COUNT(*) FROM shops").fetchone()[0] == 0:
            default_shops = [
                (
                    "Coffee Project",
                    "Cafe",
                    json.dumps(["name", "coffee_lover"]),
                    json.dumps([
                        {
                            "name": "Iced Spanish Latte",
                            "price": 145,
                            "description": "Double ristretto swirled with sweet condensed milk over ice.",
                            "image": ITEM_ART["spanish_latte"],
                        },
                        {
                            "name": "Caramel Macchiato",
                            "price": 155,
                            "description": "Velvety milk layered with espresso and buttery caramel drizzle.",
                            "image": ITEM_ART["caramel_macchiato"],
                        },
                        {
                            "name": "Matcha Espresso Fusion",
                            "price": 165,
                            "description": "Ceremonial Uji matcha, creamy milk, and bold espresso shot.",
                            "image": ITEM_ART["matcha_espresso"],
                        },
                        {
                            "name": "Butter Croissant",
                            "price": 95,
                            "description": "Warm, flaky golden-baked French butter pastry.",
                            "image": ITEM_ART["croissant"],
                        },
                    ]),
                    json.dumps(THEME_PRESETS["cafe"]),
                    4,
                    "coffee",
                ),
                ("Maimai (SM Manila)", "Arcade", json.dumps(["in_game_name"]), json.dumps([]), json.dumps(THEME_PRESETS["arcade"]), 8, "maimai"),
                ("PNB Branch Teller", "Banking", json.dumps(["full_name"]), json.dumps([]), json.dumps(THEME_PRESETS["bank"]), 6, "pnb"),
                ("Samgyupsalamat", "Dining", json.dumps(["name", "dietary_notes"]), json.dumps([]), json.dumps(THEME_PRESETS["bistro"]), 12, "samgyup"),
                ("Hi-Precision Diagnostics", "Clinic", json.dumps(["full_name", "birthday", "hmo_card"]), json.dumps([]), json.dumps(THEME_PRESETS["clinic"]), 10, "clinic"),
                (
                    "Bruno's Barbers",
                    "Salon & Barber",
                    json.dumps(["name", "preferred_stylist"]),
                    json.dumps([
                        {"name": "Executive Haircut", "price": 380, "description": "Precision cut, rinse, and signature scalp massage.", "image": ITEM_ART["haircut"]},
                        {"name": "Classic Shave & Trim", "price": 260, "description": "Hot towel straight-razor shave and beard lining.", "image": ITEM_ART["haircut"]},
                    ]),
                    json.dumps(THEME_PRESETS["barber"]),
                    15,
                    "barber",
                ),
                (
                    "CoCo Fresh Tea",
                    "Milk Tea",
                    json.dumps(["name", "default_sugar_ice"]),
                    json.dumps([
                        {"name": "Panda Milk Tea", "price": 115, "description": "Classic milk tea topped with black pearls and white sago.", "image": ITEM_ART["milk_tea"]},
                        {"name": "Matcha Pearl Latte", "price": 135, "description": "Creamy Japanese matcha layered over fresh milk and pearls.", "image": ITEM_ART["matcha_espresso"]},
                    ]),
                    json.dumps(THEME_PRESETS["matcha"]),
                    3,
                    "coco",
                ),
                ("University Registrar", "Campus & Gov't", json.dumps(["full_name", "student_id"]), json.dumps([]), json.dumps(THEME_PRESETS["campus"]), 7, "registrar"),
                ("QuickFix Phone & Print", "Tech & Print", json.dumps(["name", "email"]), json.dumps([]), json.dumps(THEME_PRESETS["paqueue"]), 5, "quickfix"),
            ]
            for name, category, req_fields, menu, theme, avg_min, owner_user in default_shops:
                cur = conn.execute(
                    "INSERT INTO shops (name, category, required_fields, menu, theme, avg_service_minutes) VALUES (?, ?, ?, ?, ?, ?)",
                    (name, category, req_fields, menu, theme, avg_min),
                )
                shop_id = cur.lastrowid
                conn.execute(
                    "INSERT OR IGNORE INTO staff_accounts (username, password_hash, role, shop_id) VALUES (?, ?, 'OWNER', ?)",
                    (owner_user, generate_password_hash("1234"), shop_id),
                )

        # Ensure Super Admin exists
        if conn.execute("SELECT COUNT(*) FROM staff_accounts WHERE role = 'ADMIN'").fetchone()[0] == 0:
            conn.execute(
                "INSERT INTO staff_accounts (username, password_hash, role, shop_id) VALUES (?, ?, 'ADMIN', NULL)",
                ("admin", generate_password_hash(ADMIN_DEFAULT_PASSWORD)),
            )

        # Demo customer account
        if conn.execute("SELECT COUNT(*) FROM users WHERE mobile = '09171234567'").fetchone()[0] == 0:
            conn.execute(
                "INSERT INTO users (mobile, password_hash, attributes) VALUES (?, ?, ?)",
                (
                    "09171234567",
                    generate_password_hash("1234"),
                    json.dumps({
                        "name": "Aaron",
                        "coffee_lover": "Yes - Iced Latte fan",
                        "full_name": "Aaron Tahal",
                        "in_game_name": "Dark",
                        "default_sugar_ice": "50% Sugar, Less Ice",
                        "student_id": "2023104821",
                    }),
                ),
            )


def build_theme(preset_key="paqueue", custom_icon=None, custom_tagline=None):
    base = dict(THEME_PRESETS.get(preset_key, THEME_PRESETS["paqueue"]))
    if custom_icon and custom_icon.strip():
        base["icon"] = custom_icon.strip()[:4]
    if custom_tagline and custom_tagline.strip():
        base["tagline"] = custom_tagline.strip()
    return base


def serialize_shop(row, active_count=0):
    theme_data = json.loads(row["theme"]) if row["theme"] else {}
    if not theme_data:
        theme_data = dict(THEME_PRESETS["paqueue"])
    avg_min = row["avg_service_minutes"] or 5
    return {
        "id": row["id"],
        "name": row["name"],
        "category": row["category"],
        "required_fields": json.loads(row["required_fields"]),
        "menu": json.loads(row["menu"]),
        "theme": theme_data,
        "avg_service_minutes": avg_min,
        "active_queue_count": active_count,
        "suggested_eta": max(avg_min, (active_count + 1) * avg_min),
    }


def serialize_order(row):
    remaining_seconds = None
    if row["status"] == "PREPARING" and row["accepted_at"] and row["eta_minutes"]:
        elapsed = time.time() - row["accepted_at"]
        remaining_seconds = max(0, int(row["eta_minutes"] * 60 - elapsed))

    raw_items = json.loads(row["items"])
    normalized_items = []
    total_price = 0.0
    for it in raw_items:
        if isinstance(it, dict):
            qty = max(1, int(it.get("qty", 1)))
            price = float(it.get("price", 0))
            total_price += price * qty
            normalized_items.append({
                "name": it.get("name", "Item"),
                "price": price,
                "qty": qty,
                "image": it.get("image") or ITEM_ART["default_item"],
            })
        else:
            normalized_items.append({"name": str(it), "price": 0, "qty": 1, "image": ITEM_ART["default_item"]})

    return {
        "order_code": row["order_code"],
        "shop_id": row["shop_id"],
        "customer_fields": json.loads(row["customer_fields"]),
        "items": normalized_items,
        "total_price": round(total_price, 2),
        "session_note": row["session_note"] or "",
        "priority_type": row["priority_type"] or "REGULAR",
        "status": row["status"],
        "queue_number": row["queue_number"],
        "eta_minutes": row["eta_minutes"],
        "remaining_seconds": remaining_seconds,
        "call_count": row["call_count"] or 0,
        "created_at": row["created_at"],
    }


def get_current_staff():
    staff_id = session.get("staff_id")
    if not staff_id:
        return None
    with get_db() as conn:
        return conn.execute("SELECT * FROM staff_accounts WHERE id = ?", (staff_id,)).fetchone()


def can_manage_shop(staff, shop_id: int) -> bool:
    if not staff:
        return False
    if staff["role"] == "ADMIN":
        return True
    return staff["role"] == "OWNER" and staff["shop_id"] == int(shop_id)


# -------------------- PWA MANIFEST --------------------

@app.route("/manifest.json")
def pwa_manifest():
    return jsonify({
        "name": "PaQueue — Smart QR Queue & Ordering",
        "short_name": "PaQueue",
        "start_url": "/",
        "display": "standalone",
        "background_color": "#0F172A",
        "theme_color": "#0F172A",
        "icons": [{"src": PAQUEUE_LOGO_SVG, "sizes": "512x512", "type": "image/svg+xml", "purpose": "any maskable"}],
    })


# -------------------- CUSTOMER AUTH & PROFILE API --------------------

@app.route("/api/auth/register", methods=["POST"])
def register():
    data = request.get_json(force=True)
    mobile = (data.get("mobile") or "").strip()
    password = (data.get("password") or "").strip()

    if len(mobile) < 7 or len(password) < 4:
        return jsonify({"error": "Enter a valid mobile number and a password (min 4 chars)."}), 400

    with get_db() as conn:
        exists = conn.execute("SELECT id FROM users WHERE mobile = ?", (mobile,)).fetchone()
        if exists:
            return jsonify({"error": "Mobile number already registered. Please sign in."}), 400
        cur = conn.execute(
            "INSERT INTO users (mobile, password_hash, attributes) VALUES (?, ?, '{}')",
            (mobile, generate_password_hash(password)),
        )
        user_id = cur.lastrowid

    session["user_id"] = user_id
    return jsonify({"id": user_id, "mobile": mobile, "attributes": {}}), 201


@app.route("/api/auth/login", methods=["POST"])
def login():
    data = request.get_json(force=True)
    mobile = (data.get("mobile") or "").strip()
    password = (data.get("password") or "").strip()

    with get_db() as conn:
        user = conn.execute("SELECT * FROM users WHERE mobile = ?", (mobile,)).fetchone()
    if not user or not check_password_hash(user["password_hash"], password):
        return jsonify({"error": "Invalid mobile number or password."}), 401

    session["user_id"] = user["id"]
    return jsonify({"id": user["id"], "mobile": user["mobile"], "attributes": json.loads(user["attributes"])})


@app.route("/api/auth/logout", methods=["POST"])
def logout():
    session.pop("user_id", None)
    return jsonify({"ok": True})


@app.route("/api/me", methods=["GET"])
def get_me():
    user_id = session.get("user_id")
    if not user_id:
        return jsonify({"authenticated": False})

    with get_db() as conn:
        user = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        if not user:
            session.pop("user_id", None)
            return jsonify({"authenticated": False})

        active_row = conn.execute(
            """
            SELECT * FROM orders
            WHERE user_id = ? AND status IN ('PENDING_SCAN', 'PREPARING', 'READY')
            ORDER BY id DESC LIMIT 1
            """,
            (user_id,),
        ).fetchone()

    return jsonify({
        "authenticated": True,
        "id": user["id"],
        "mobile": user["mobile"],
        "attributes": json.loads(user["attributes"]),
        "active_order": serialize_order(active_row) if active_row else None,
    })


@app.route("/api/me/attributes", methods=["POST"])
def update_attributes():
    user_id = session.get("user_id")
    if not user_id:
        return jsonify({"error": "Please sign in first."}), 401

    data = request.get_json(force=True)
    incoming = data.get("attributes", {})

    with get_db() as conn:
        row = conn.execute("SELECT attributes FROM users WHERE id = ?", (user_id,)).fetchone()
        attrs = json.loads(row["attributes"])
        for k, v in incoming.items():
            clean_k = str(k).strip().lower().replace(" ", "_")
            clean_v = str(v).strip()
            if clean_k:
                if clean_v:
                    attrs[clean_k] = clean_v
                else:
                    attrs.pop(clean_k, None)
        conn.execute("UPDATE users SET attributes = ? WHERE id = ?", (json.dumps(attrs), user_id))

    return jsonify({"attributes": attrs})


# -------------------- STAFF (SHOP OWNER & SUPER ADMIN) AUTH API --------------------

@app.route("/api/staff/me", methods=["GET"])
def staff_me():
    staff = get_current_staff()
    if not staff:
        return jsonify({"authenticated": False})
    return jsonify({
        "authenticated": True,
        "id": staff["id"],
        "username": staff["username"],
        "role": staff["role"],
        "shop_id": staff["shop_id"],
    })


@app.route("/api/staff/login", methods=["POST"])
def staff_login():
    data = request.get_json(force=True)
    username = (data.get("username") or "").strip().lower()
    password = (data.get("password") or "").strip()
    required_role = data.get("required_role")  # Optional: 'ADMIN' or 'OWNER'

    with get_db() as conn:
        staff = conn.execute("SELECT * FROM staff_accounts WHERE LOWER(username) = ?", (username,)).fetchone()
    if not staff or not check_password_hash(staff["password_hash"], password):
        return jsonify({"error": "Invalid username or password."}), 401
    if required_role == "ADMIN" and staff["role"] != "ADMIN":
        return jsonify({"error": "Admin privileges required for this portal."}), 403

    session["staff_id"] = staff["id"]
    return jsonify({
        "authenticated": True,
        "id": staff["id"],
        "username": staff["username"],
        "role": staff["role"],
        "shop_id": staff["shop_id"],
    })


@app.route("/api/staff/register-owner", methods=["POST"])
def register_shop_owner():
    data = request.get_json(force=True)
    username = (data.get("username") or "").strip().lower()
    password = (data.get("password") or "").strip()
    shop_name = (data.get("shop_name") or "").strip()
    category = (data.get("category") or "General").strip()
    raw_fields = data.get("required_fields") or ["name"]
    if isinstance(raw_fields, str):
        raw_fields = raw_fields.split(",")
    fields = [f.strip().lower().replace(" ", "_") for f in raw_fields if f.strip()] or ["name"]
    theme = build_theme(data.get("theme_preset", "paqueue"), data.get("icon"), data.get("tagline"))

    if len(username) < 3 or len(password) < 4:
        return jsonify({"error": "Username (min 3 chars) and password (min 4 chars) are required."}), 400
    if not shop_name:
        return jsonify({"error": "Shop name is required."}), 400

    with get_db() as conn:
        if conn.execute("SELECT id FROM staff_accounts WHERE LOWER(username) = ?", (username,)).fetchone():
            return jsonify({"error": "That owner username is already taken."}), 400
        if conn.execute("SELECT id FROM shops WHERE LOWER(name) = LOWER(?)", (shop_name,)).fetchone():
            return jsonify({"error": "A shop with that name already exists."}), 400

        cur_shop = conn.execute(
            "INSERT INTO shops (name, category, required_fields, menu, theme, avg_service_minutes) VALUES (?, ?, ?, '[]', ?, 5)",
            (shop_name, category, json.dumps(fields), json.dumps(theme)),
        )
        shop_id = cur_shop.lastrowid
        cur_staff = conn.execute(
            "INSERT INTO staff_accounts (username, password_hash, role, shop_id) VALUES (?, ?, 'OWNER', ?)",
            (username, generate_password_hash(password), shop_id),
        )
        staff_id = cur_staff.lastrowid

    session["staff_id"] = staff_id
    return jsonify({"authenticated": True, "id": staff_id, "username": username, "role": "OWNER", "shop_id": shop_id}), 201


@app.route("/api/staff/logout", methods=["POST"])
def staff_logout():
    session.pop("staff_id", None)
    return jsonify({"ok": True})


# -------------------- ADMIN OVERVIEW API --------------------

@app.route("/api/admin/overview", methods=["GET"])
def admin_overview():
    staff = get_current_staff()
    if not staff or staff["role"] != "ADMIN":
        return jsonify({"error": "Admin access required."}), 403

    with get_db() as conn:
        shop_rows = conn.execute("SELECT * FROM shops ORDER BY id ASC").fetchall()
        owner_rows = conn.execute("SELECT id, username, role, shop_id FROM staff_accounts ORDER BY role ASC, username ASC").fetchall()
        customer_rows = conn.execute("SELECT id, mobile, attributes FROM users ORDER BY id DESC LIMIT 100").fetchall()

        owner_by_shop = {}
        for o in owner_rows:
            if o["role"] == "OWNER" and o["shop_id"]:
                owner_by_shop.setdefault(o["shop_id"], []).append(o["username"])

        shops_summary = []
        total_active = 0
        total_pending = 0
        total_completed = 0

        for s in shop_rows:
            sid = s["id"]
            pending_cnt = conn.execute("SELECT COUNT(*) FROM orders WHERE shop_id = ? AND status = 'PENDING_SCAN'", (sid,)).fetchone()[0]
            prep_cnt = conn.execute("SELECT COUNT(*) FROM orders WHERE shop_id = ? AND status = 'PREPARING'", (sid,)).fetchone()[0]
            ready_cnt = conn.execute("SELECT COUNT(*) FROM orders WHERE shop_id = ? AND status = 'READY'", (sid,)).fetchone()[0]
            done_cnt = conn.execute("SELECT COUNT(*) FROM orders WHERE shop_id = ? AND status = 'COMPLETED'", (sid,)).fetchone()[0]

            total_pending += pending_cnt
            total_active += (prep_cnt + ready_cnt)
            total_completed += done_cnt

            item = serialize_shop(s, prep_cnt + ready_cnt)
            item["pending_count"] = pending_cnt
            item["preparing_count"] = prep_cnt
            item["ready_count"] = ready_cnt
            item["completed_count"] = done_cnt
            item["owners"] = owner_by_shop.get(sid, [])
            shops_summary.append(item)

    return jsonify({
        "stats": {
            "total_shops": len(shops_summary),
            "total_customers": len(customer_rows),
            "total_active_queue": total_active,
            "total_pending_qr": total_pending,
            "total_completed": total_completed,
        },
        "shops": shops_summary,
        "staff_accounts": [dict(o) for o in owner_rows],
        "customers": [
            {"id": c["id"], "mobile": c["mobile"], "attributes": json.loads(c["attributes"])}
            for c in customer_rows
        ],
    })


@app.route("/api/admin/shops", methods=["POST"])
def admin_create_shop():
    staff = get_current_staff()
    if not staff or staff["role"] != "ADMIN":
        return jsonify({"error": "Admin access required."}), 403

    data = request.get_json(force=True)
    name = (data.get("name") or "").strip()
    category = (data.get("category") or "General").strip()
    raw_fields = data.get("required_fields", [])
    if isinstance(raw_fields, str):
        raw_fields = raw_fields.split(",")
    fields = [f.strip().lower().replace(" ", "_") for f in raw_fields if f.strip()]
    avg_min = max(1, int(data.get("avg_service_minutes", 5)))
    theme = build_theme(data.get("theme_preset", "paqueue"), data.get("icon"), data.get("tagline"))
    owner_username = (data.get("owner_username") or "").strip().lower()
    owner_password = (data.get("owner_password") or "1234").strip()

    if not name:
        return jsonify({"error": "Shop name is required."}), 400
    if not fields:
        return jsonify({"error": "Provide at least one required field."}), 400

    with get_db() as conn:
        if conn.execute("SELECT id FROM shops WHERE LOWER(name) = LOWER(?)", (name,)).fetchone():
            return jsonify({"error": "A shop with that name already exists."}), 400
        if owner_username and conn.execute("SELECT id FROM staff_accounts WHERE LOWER(username) = ?", (owner_username,)).fetchone():
            return jsonify({"error": "Owner username already exists."}), 400

        cur = conn.execute(
            "INSERT INTO shops (name, category, required_fields, menu, theme, avg_service_minutes) VALUES (?, ?, ?, '[]', ?, ?)",
            (name, category, json.dumps(fields), json.dumps(theme), avg_min),
        )
        shop_id = cur.lastrowid
        if owner_username:
            conn.execute(
                "INSERT INTO staff_accounts (username, password_hash, role, shop_id) VALUES (?, ?, 'OWNER', ?)",
                (owner_username, generate_password_hash(owner_password), shop_id),
            )
        row = conn.execute("SELECT * FROM shops WHERE id = ?", (shop_id,)).fetchone()

    return jsonify(serialize_shop(row, 0)), 201


# -------------------- SHOPS, THEMES & MENU API --------------------

@app.route("/api/presets", methods=["GET"])
def get_presets():
    return jsonify({"themes": THEME_PRESETS, "item_art": ITEM_ART, "logo": PAQUEUE_LOGO_SVG})


@app.route("/api/shops", methods=["GET"])
def list_shops():
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM shops ORDER BY id ASC").fetchall()
        counts = dict(
            conn.execute(
                "SELECT shop_id, COUNT(*) FROM orders WHERE status IN ('PREPARING', 'READY') GROUP BY shop_id"
            ).fetchall()
        )
    return jsonify([serialize_shop(r, counts.get(r["id"], 0)) for r in rows])


@app.route("/api/shops/<int:shop_id>", methods=["PUT"])
def update_shop(shop_id):
    staff = get_current_staff()
    if not can_manage_shop(staff, shop_id):
        return jsonify({"error": "Unauthorized. Sign in as this shop's owner or admin."}), 403

    data = request.get_json(force=True)
    with get_db() as conn:
        row = conn.execute("SELECT * FROM shops WHERE id = ?", (shop_id,)).fetchone()
        if not row:
            return jsonify({"error": "Shop not found."}), 404

        name = (data.get("name") or row["name"]).strip()
        category = (data.get("category") or row["category"]).strip()
        avg_min = max(1, int(data.get("avg_service_minutes", row["avg_service_minutes"] or 5)))

        if "required_fields" in data:
            fields = [f.strip().lower().replace(" ", "_") for f in data["required_fields"] if f.strip()]
            if not fields:
                return jsonify({"error": "At least one required field is needed."}), 400
        else:
            fields = json.loads(row["required_fields"])

        if "menu" in data:
            clean_menu = []
            for item in data["menu"]:
                item_name = str(item.get("name", "")).strip()
                try:
                    price = float(item.get("price", 0))
                except (ValueError, TypeError):
                    price = 0
                desc = str(item.get("description", "")).strip()
                img = str(item.get("image", "")).strip() or ITEM_ART["default_item"]
                if item_name and price >= 0:
                    clean_menu.append({"name": item_name, "price": round(price, 2), "description": desc, "image": img})
        else:
            clean_menu = json.loads(row["menu"])

        if "theme_preset" in data:
            theme = build_theme(data.get("theme_preset", "paqueue"), data.get("icon"), data.get("tagline"))
        else:
            theme = json.loads(row["theme"]) if row["theme"] else THEME_PRESETS["paqueue"]

        conn.execute(
            "UPDATE shops SET name = ?, category = ?, required_fields = ?, menu = ?, theme = ?, avg_service_minutes = ? WHERE id = ?",
            (name, category, json.dumps(fields), json.dumps(clean_menu), json.dumps(theme), avg_min, shop_id),
        )
        updated = conn.execute("SELECT * FROM shops WHERE id = ?", (shop_id,)).fetchone()
        active_count = conn.execute(
            "SELECT COUNT(*) FROM orders WHERE shop_id = ? AND status IN ('PREPARING', 'READY')",
            (shop_id,),
        ).fetchone()[0]

    return jsonify(serialize_shop(updated, active_count))


# -------------------- ORDERS & QUEUE API --------------------

@app.route("/api/orders", methods=["POST"])
def create_order():
    user_id = session.get("user_id")
    if not user_id:
        return jsonify({"error": "Please sign in first."}), 401

    data = request.get_json(force=True)
    shop_id = data.get("shop_id")
    customer_fields = data.get("customer_fields", {})
    raw_items = data.get("items", [])
    session_note = (data.get("session_note") or "").strip()
    priority_type = "PRIORITY" if data.get("priority_type") == "PRIORITY" else "REGULAR"
    instant_join = bool(data.get("instant_join", False))

    with get_db() as conn:
        shop = conn.execute("SELECT * FROM shops WHERE id = ?", (shop_id,)).fetchone()
        if not shop:
            return jsonify({"error": "Shop not found."}), 404

        required = json.loads(shop["required_fields"])
        menu = json.loads(shop["menu"])
        menu_lookup = {m["name"]: m for m in menu}

        missing = [f for f in required if not str(customer_fields.get(f, "")).strip()]
        if missing:
            return jsonify({"error": f"Missing required fields: {', '.join(missing)}"}), 400

        resolved_items = []
        for entry in raw_items:
            if isinstance(entry, dict):
                item_name = entry.get("name", "")
                qty = max(1, int(entry.get("qty", 1)))
                matched = menu_lookup.get(item_name)
                if matched:
                    resolved_items.append({
                        "name": matched["name"],
                        "price": matched["price"],
                        "qty": qty,
                        "image": matched.get("image") or ITEM_ART["default_item"],
                    })

        if len(menu) > 0 and not resolved_items:
            return jsonify({"error": "Please select at least one menu item."}), 400

        u_row = conn.execute("SELECT attributes FROM users WHERE id = ?", (user_id,)).fetchone()
        attrs = json.loads(u_row["attributes"])
        for k, v in customer_fields.items():
            if str(v).strip():
                attrs[k] = str(v).strip()
        conn.execute("UPDATE users SET attributes = ? WHERE id = ?", (json.dumps(attrs), user_id))

        order_code = f"PQ-{uuid.uuid4().hex[:6].upper()}"
        created_at = datetime.now().strftime("%H:%M:%S")

        if instant_join and len(menu) == 0:
            next_q = conn.execute("SELECT COALESCE(MAX(queue_number), 0) + 1 FROM orders WHERE shop_id = ?", (shop_id,)).fetchone()[0]
            active_count = conn.execute("SELECT COUNT(*) FROM orders WHERE shop_id = ? AND status = 'PREPARING'", (shop_id,)).fetchone()[0]
            avg_min = shop["avg_service_minutes"] or 5
            eta = max(avg_min, (active_count + 1) * avg_min)
            conn.execute(
                """
                INSERT INTO orders (order_code, shop_id, user_id, customer_fields, items, session_note, priority_type, status, queue_number, eta_minutes, created_at, accepted_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, 'PREPARING', ?, ?, ?, ?)
                """,
                (order_code, shop_id, user_id, json.dumps(customer_fields), json.dumps(resolved_items), session_note, priority_type, next_q, eta, created_at, time.time()),
            )
        else:
            conn.execute(
                """
                INSERT INTO orders (order_code, shop_id, user_id, customer_fields, items, session_note, priority_type, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, 'PENDING_SCAN', ?)
                """,
                (order_code, shop_id, user_id, json.dumps(customer_fields), json.dumps(resolved_items), session_note, priority_type, created_at),
            )

        row = conn.execute("SELECT * FROM orders WHERE order_code = ?", (order_code,)).fetchone()

    return jsonify(serialize_order(row)), 201


@app.route("/api/orders/<order_code>", methods=["GET"])
def get_order(order_code):
    with get_db() as conn:
        row = conn.execute("SELECT * FROM orders WHERE order_code = ?", (order_code,)).fetchone()
    if not row:
        return jsonify({"error": "Order not found."}), 404
    return jsonify(serialize_order(row))


@app.route("/api/orders/<order_code>/scan", methods=["POST"])
def scan_order(order_code):
    data = request.get_json(silent=True) or {}
    expected_shop_id = data.get("shop_id")

    with get_db() as conn:
        row = conn.execute("SELECT * FROM orders WHERE order_code = ?", (order_code,)).fetchone()
        if not row:
            return jsonify({"error": "Invalid QR / Order not found."}), 404

        staff = get_current_staff()
        if not can_manage_shop(staff, row["shop_id"]):
            return jsonify({"error": "Unauthorized. Sign in as this shop's owner or admin."}), 403

        if expected_shop_id and int(expected_shop_id) != row["shop_id"]:
            return jsonify({"error": "This QR code belongs to a different shop."}), 400
        if row["status"] != "PENDING_SCAN":
            return jsonify({"error": f"Order already scanned (status: {row['status']})."}), 400

        shop = conn.execute("SELECT avg_service_minutes FROM shops WHERE id = ?", (row["shop_id"],)).fetchone()
        active_count = conn.execute("SELECT COUNT(*) FROM orders WHERE shop_id = ? AND status = 'PREPARING'", (row["shop_id"],)).fetchone()[0]
        default_eta = max(shop["avg_service_minutes"] or 5, (active_count + 1) * (shop["avg_service_minutes"] or 5))
        eta_minutes = max(1, int(data.get("eta_minutes") or default_eta))

        next_q = conn.execute("SELECT COALESCE(MAX(queue_number), 0) + 1 FROM orders WHERE shop_id = ?", (row["shop_id"],)).fetchone()[0]
        conn.execute(
            """
            UPDATE orders
            SET status = 'PREPARING', queue_number = ?, eta_minutes = ?, accepted_at = ?
            WHERE order_code = ?
            """,
            (next_q, eta_minutes, time.time(), order_code),
        )
        updated = conn.execute("SELECT * FROM orders WHERE order_code = ?", (order_code,)).fetchone()

    return jsonify(serialize_order(updated))


@app.route("/api/orders/<order_code>/status", methods=["POST"])
def update_status(order_code):
    data = request.get_json(force=True)
    new_status = data.get("status")
    if new_status not in ("READY", "COMPLETED", "CANCELLED", "NO_SHOW", "CALL_AGAIN"):
        return jsonify({"error": "Invalid status."}), 400

    with get_db() as conn:
        row = conn.execute("SELECT * FROM orders WHERE order_code = ?", (order_code,)).fetchone()
        if not row:
            return jsonify({"error": "Order not found."}), 404

        # Customers can only CANCEL their own ticket; staff can update any status for their shop
        staff = get_current_staff()
        is_owner_customer = session.get("user_id") and session.get("user_id") == row["user_id"] and new_status == "CANCELLED"
        if not is_owner_customer and not can_manage_shop(staff, row["shop_id"]):
            return jsonify({"error": "Unauthorized."}), 403

        if new_status in ("CALL_AGAIN", "READY"):
            conn.execute(
                "UPDATE orders SET status = 'READY', call_count = COALESCE(call_count, 0) + 1 WHERE order_code = ?",
                (order_code,),
            )
        else:
            conn.execute("UPDATE orders SET status = ? WHERE order_code = ?", (new_status, order_code))
        updated = conn.execute("SELECT * FROM orders WHERE order_code = ?", (order_code,)).fetchone()

    return jsonify(serialize_order(updated))


@app.route("/api/owner/shops/<int:shop_id>/orders", methods=["GET"])
def list_shop_orders(shop_id):
    staff = get_current_staff()
    if not can_manage_shop(staff, shop_id):
        return jsonify({"error": "Unauthorized."}), 403

    with get_db() as conn:
        rows = conn.execute(
            """
            SELECT * FROM orders
            WHERE shop_id = ?
            ORDER BY
                CASE WHEN priority_type = 'PRIORITY' AND status IN ('PREPARING', 'READY') THEN 0 ELSE 1 END,
                id DESC
            LIMIT 60
            """,
            (shop_id,),
        ).fetchall()
    return jsonify([serialize_order(r) for r in rows])


@app.route("/api/display/shops/<int:shop_id>/orders", methods=["GET"])
def list_display_orders(shop_id):
    """Public waiting-room TV feed (exposes queue number & first display name only)."""
    with get_db() as conn:
        rows = conn.execute(
            """
            SELECT queue_number, customer_fields, priority_type, status, eta_minutes, accepted_at
            FROM orders
            WHERE shop_id = ? AND status IN ('PREPARING', 'READY')
            ORDER BY
                CASE WHEN priority_type = 'PRIORITY' THEN 0 ELSE 1 END,
                queue_number ASC
            LIMIT 30
            """,
            (shop_id,),
        ).fetchall()

    out = []
    for r in rows:
        fields = json.loads(r["customer_fields"])
        label = next(iter(fields.values()), "Guest") if fields else "Guest"
        rem = None
        if r["status"] == "PREPARING" and r["accepted_at"] and r["eta_minutes"]:
            rem = max(0, int(r["eta_minutes"] * 60 - (time.time() - r["accepted_at"])))
        out.append({
            "queue_number": r["queue_number"],
            "label": label,
            "priority_type": r["priority_type"] or "REGULAR",
            "status": r["status"],
            "remaining_seconds": rem,
        })
    return jsonify(out)


# -------------------- 3 SEPARATE PORTAL LINKS + DISPLAY --------------------

@app.route("/")
def customer_page():
    """Link 1: Customer-only portal."""
    return render_template_string(
        CUSTOMER_HTML,
        logo_uri=PAQUEUE_LOGO_SVG,
        join_shop_id=request.args.get("shop_id", ""),
        instant_join="0",
    )


@app.route("/join/<int:shop_id>")
def join_shop_page(shop_id):
    """Shop Entrance QR check-in link (Customer-only)."""
    return render_template_string(
        CUSTOMER_HTML,
        logo_uri=PAQUEUE_LOGO_SVG,
        join_shop_id=str(shop_id),
        instant_join="1",
    )


@app.route("/owner")
def owner_page():
    """Link 2: Shopkeeper / Owner-only portal (locked to their own shop unless accessed by Admin)."""
    return render_template_string(
        OWNER_HTML,
        logo_uri=PAQUEUE_LOGO_SVG,
        preselect_shop_id=request.args.get("shop_id", ""),
    )


@app.route("/admin")
def admin_page():
    """Link 3: Super Admin command center (views all shops + switches between Customer & Owner views)."""
    return render_template_string(ADMIN_HTML, logo_uri=PAQUEUE_LOGO_SVG)


@app.route("/display/<int:shop_id>")
def display_board_page(shop_id):
    return render_template_string(DISPLAY_HTML, logo_uri=PAQUEUE_LOGO_SVG, shop_id=shop_id)


# -------------------- HTML TEMPLATES --------------------

CUSTOMER_HTML = r"""
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta name="theme-color" content="#0F172A" />
  <title>PaQueue — Smart QR Order &amp; Queue</title>
  <link rel="icon" type="image/svg+xml" href="{{ logo_uri }}" />
  <link rel="manifest" href="/manifest.json" />
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@700&display=swap" rel="stylesheet">
  <script src="https://cdnjs.cloudflare.com/ajax/libs/qrcodejs/1.0.0/qrcode.min.js"></script>
  <style>
    :root {
      --pq-navy: #0F172A;
      --pq-emerald: #10B981;
      --pq-cyan: #38BDF8;
      --shop-primary: #10B981;
      --shop-accent: #38BDF8;
      --shop-bg: #0b1120;
      --shop-surface: #111c33;
      --shop-surface-alt: #182542;
      --shop-text: #f8fafc;
      --shop-muted: #94a3b8;
      --shop-border: #263659;
      --shop-banner: linear-gradient(135deg, #0f172a 0%, #0d3b4c 55%, #059669 100%);
      --shop-heading-font: 'Space Grotesk', system-ui, sans-serif;
    }

    * { box-sizing: border-box; }
    body {
      font-family: 'Plus Jakarta Sans', system-ui, sans-serif;
      background: var(--shop-bg);
      color: var(--shop-text);
      margin: 0;
      padding: 16px 14px 52px;
      transition: background 0.35s ease, color 0.35s ease;
      min-height: 100vh;
    }

    .container { max-width: 560px; margin: 0 auto; }
    .card {
      background: var(--shop-surface);
      border: 1px solid var(--shop-border);
      border-radius: 20px;
      padding: 22px;
      margin-bottom: 16px;
      box-shadow: 0 10px 30px rgba(0, 0, 0, 0.08);
    }

    .auth-brand-hero { text-align: center; margin-bottom: 18px; }
    .auth-logo { width: 92px; height: 92px; border-radius: 22px; box-shadow: 0 12px 30px rgba(16, 185, 129, 0.25); margin-bottom: 10px; }
    .brand-wordmark { font-family: 'Space Grotesk', sans-serif; font-weight: 800; letter-spacing: 0.04em; }
    .brand-wordmark span { color: var(--pq-emerald); }

    .shop-hero {
      background: var(--shop-banner);
      color: #ffffff;
      border-radius: 22px;
      padding: 24px 22px;
      margin-bottom: 16px;
      position: relative;
      overflow: hidden;
      box-shadow: 0 14px 32px rgba(0, 0, 0, 0.18);
    }
    .shop-hero h1 { font-family: var(--shop-heading-font); font-size: 27px; margin: 8px 0 4px; }
    .shop-hero p { margin: 0; opacity: 0.92; font-size: 14px; }
    .shop-meta-row { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
    .shop-icon-pill {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      background: rgba(255,255,255,0.18);
      backdrop-filter: blur(8px);
      padding: 5px 12px;
      border-radius: 999px;
      font-size: 11px;
      font-weight: 700;
      letter-spacing: 0.04em;
      text-transform: uppercase;
    }

    .shop-pills { display: flex; gap: 8px; overflow-x: auto; padding-bottom: 8px; margin-bottom: 12px; scrollbar-width: none; cursor: grab; user-select: none; -webkit-user-select: none; }
    .shop-pills.dragging { cursor: grabbing; }
    .shop-pills::-webkit-scrollbar { display: none; }
    .shop-pill {
      flex: 0 0 auto;
      display: flex;
      align-items: center;
      gap: 7px;
      padding: 10px 14px;
      border-radius: 999px;
      border: 1.5px solid var(--shop-border);
      background: var(--shop-surface);
      color: var(--shop-text);
      font-weight: 700;
      font-size: 13px;
      cursor: pointer;
    }
    .shop-pill.active { background: var(--shop-primary); border-color: var(--shop-primary); color: #ffffff; }
    body.dark-theme .shop-pill.active { color: #091021; }

    h2 { font-family: var(--shop-heading-font); font-size: 20px; margin: 0 0 8px; }
    label { display: block; font-size: 11px; font-weight: 800; margin: 12px 0 5px; text-transform: uppercase; letter-spacing: 0.06em; color: var(--shop-muted); }
    input[type="text"], input[type="password"] {
      width: 100%;
      padding: 11px 13px;
      border: 1.5px solid var(--shop-border);
      border-radius: 12px;
      font-size: 15px;
      font-family: inherit;
      background: var(--shop-surface-alt);
      color: var(--shop-text);
    }
    input:focus { outline: none; border-color: var(--shop-accent); }

    button { font-family: inherit; cursor: pointer; border: none; border-radius: 12px; font-weight: 700; }
    .btn-primary { width: 100%; padding: 13px 16px; font-size: 15px; background: var(--shop-primary); color: #ffffff; margin-top: 12px; }
    body.dark-theme .btn-primary { background: linear-gradient(90deg, var(--shop-primary), var(--shop-accent)); color: #06131f; }
    .btn-secondary { width: 100%; padding: 11px 14px; font-size: 14px; background: var(--shop-surface-alt); color: var(--shop-text); border: 1px solid var(--shop-border); margin-top: 10px; }
    .btn-danger { width: 100%; padding: 11px 14px; font-size: 14px; background: rgba(220, 38, 38, 0.12); color: #dc2626; margin-top: 10px; }
    body.dark-theme .btn-danger { color: #ff7b8a; background: rgba(255, 68, 102, 0.16); }
    .btn-sm { width: auto; padding: 6px 12px; font-size: 12px; margin-top: 0; }

    .priority-box {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      padding: 12px 14px;
      margin-top: 12px;
      border-radius: 12px;
      background: var(--shop-surface-alt);
      border: 1.5px solid var(--shop-border);
      cursor: pointer;
    }
    .priority-box.active { border-color: #10B981; background: rgba(16, 185, 129, 0.12); }
    .priority-box input { width: 18px; height: 18px; accent-color: #10B981; cursor: pointer; }

    .top-nav {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 14px;
      padding: 10px 14px;
      border-radius: 16px;
      background: #0F172A;
      color: #FFFFFF;
      border: 1px solid #1e293b;
    }
    .brand { font-weight: 800; font-size: 15px; display: flex; align-items: center; gap: 9px; }
    .brand img { width: 32px; height: 32px; border-radius: 8px; }
    .btn-signout { background: rgba(255,255,255,0.1); color: #f8fafc; padding: 6px 11px; font-size: 12px; border-radius: 8px; }

    .tabs { display: flex; background: var(--shop-surface); border: 1px solid var(--shop-border); padding: 5px; border-radius: 14px; gap: 6px; margin-bottom: 14px; }
    .tab-btn { flex: 1; padding: 10px; background: transparent; color: var(--shop-muted); font-size: 14px; border-radius: 10px; }
    .tab-btn.active { background: var(--shop-primary); color: #ffffff; }
    body.dark-theme .tab-btn.active { color: #0b0e1d; }

    .menu-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-top: 12px; }
    @media (max-width: 460px) { .menu-grid { grid-template-columns: 1fr; } }
    .product-card { background: var(--shop-surface-alt); border: 1.5px solid var(--shop-border); border-radius: 16px; overflow: hidden; display: flex; flex-direction: column; }
    .product-card.selected { border-color: var(--shop-accent); }
    .product-img { width: 100%; height: 120px; object-fit: cover; display: block; }
    .product-body { padding: 12px; display: flex; flex-direction: column; flex: 1; }
    .product-title { font-weight: 700; font-size: 14px; margin-bottom: 4px; }
    .product-desc { font-size: 12px; color: var(--shop-muted); line-height: 1.35; margin-bottom: 10px; flex: 1; }
    .product-footer { display: flex; justify-content: space-between; align-items: center; gap: 6px; }
    .product-price { font-weight: 800; font-size: 15px; color: var(--shop-accent); }
    .qty-control { display: flex; align-items: center; gap: 6px; }
    .qty-btn { width: 28px; height: 28px; border-radius: 8px; background: var(--shop-surface); border: 1px solid var(--shop-border); color: var(--shop-text); font-size: 16px; }
    .qty-btn.add { background: var(--shop-primary); border-color: var(--shop-primary); color: #ffffff; }
    body.dark-theme .qty-btn.add { color: #0b0e1d; }
    .qty-num { min-width: 18px; text-align: center; font-weight: 800; font-size: 14px; }

    .cart-summary { margin-top: 14px; padding: 12px 14px; border-radius: 12px; background: var(--shop-surface-alt); border: 1px dashed var(--shop-accent); display: flex; justify-content: space-between; align-items: center; font-size: 14px; font-weight: 700; }
    .order-strip { display: flex; flex-direction: column; gap: 8px; margin-top: 14px; text-align: left; }
    .order-mini-row { display: flex; align-items: center; gap: 10px; padding: 8px; border-radius: 12px; background: var(--shop-surface-alt); border: 1px solid var(--shop-border); }
    .order-mini-img { width: 48px; height: 48px; border-radius: 10px; object-fit: cover; flex-shrink: 0; }

    .locked { opacity: 0.42; pointer-events: none; }
    .center { text-align: center; }
    #qrcode { display: inline-flex; justify-content: center; padding: 14px; background: #ffffff; border-radius: 16px; margin: 14px 0; }

    .eta-card { background: var(--shop-banner); color: #ffffff; border-radius: 18px; padding: 24px 18px; text-align: center; }
    .queue-num { font-size: 48px; font-weight: 800; margin: 8px 0 4px; }
    .eta-pill { display: inline-flex; align-items: center; gap: 8px; background: rgba(255,255,255,0.2); padding: 6px 14px; border-radius: 999px; font-size: 12px; font-weight: 700; }
    .pulse-dot { width: 9px; height: 9px; border-radius: 50%; background: #4ade80; }

    .attr-row, .discover-item { display: flex; justify-content: space-between; align-items: center; padding: 11px 13px; border: 1px solid var(--shop-border); background: var(--shop-surface-alt); border-radius: 12px; margin-bottom: 8px; }
    .discover-item { display: block; cursor: pointer; }
    .muted { font-size: 13px; color: var(--shop-muted); }

    .modal-bg { position: fixed; inset: 0; background: rgba(0, 0, 0, 0.65); backdrop-filter: blur(5px); display: flex; align-items: center; justify-content: center; z-index: 99; padding: 16px; }
    .modal { background: var(--shop-surface); color: var(--shop-text); border: 1px solid var(--shop-border); border-radius: 22px; padding: 26px; max-width: 380px; width: 100%; text-align: center; }

    /* Responsive Desktop / Laptop Layout (Phone & Mobile App layout stays unchanged below 900px) */
    .order-steps-grid, .profile-grid { display: block; }
    @media (min-width: 900px) {
      body { padding: 24px 28px 60px; }
      .container { max-width: 1080px; }
      #view-auth { max-width: 460px; margin: 48px auto; }
      .shop-hero { padding: 30px 32px; }
      .shop-hero h1 { font-size: 34px; }
      .order-steps-grid {
        display: grid;
        grid-template-columns: 380px 1fr;
        gap: 20px;
        align-items: start;
      }
      .menu-grid { grid-template-columns: repeat(auto-fill, minmax(210px, 1fr)); }
      .profile-grid {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 20px;
        align-items: start;
      }
      #step-qr, #step-eta { max-width: 620px; margin: 0 auto; }
    }

    .hidden { display: none !important; }
  </style>
</head>
<body class="dark-theme">
<div class="container">

  <!-- CUSTOMER AUTH SCREEN (Customer-Only — No Owner/Admin Links) -->
  <div id="view-auth" class="card hidden" style="margin-top: 24px; background:#0F172A; border-color:#1e293b; color:#f8fafc;">
    <div class="auth-brand-hero">
      <img class="auth-logo" src="{{ logo_uri }}" alt="PaQueue Logo" />
      <h1 class="brand-wordmark" style="font-size:30px; margin:2px 0 4px;">PA<span>QUEUE</span></h1>
      <p style="margin:0; font-size:13px; color:#94a3b8;">Customer Portal — One reusable profile for every line.</p>
    </div>

    <label style="color:#94a3b8;">Mobile Number</label>
    <input id="auth-mobile" type="text" placeholder="e.g., 09171234567" value="09171234567" style="background:#182542; border-color:#263659; color:#fff;" />
    <label style="color:#94a3b8;">Password</label>
    <input id="auth-password" type="password" placeholder="Enter password" value="1234" style="background:#182542; border-color:#263659; color:#fff;" />

    <p id="auth-error" style="color:#f87171; font-size:13px; margin:8px 0 0;"></p>
    <button id="auth-submit" class="btn-primary" style="background:linear-gradient(90deg,#10B981,#38BDF8); color:#06131f;" onclick="submitAuth()">Sign In</button>
    <button id="auth-toggle" class="btn-secondary" style="background:#182542; border-color:#263659; color:#f8fafc;" onclick="toggleAuthMode()">Need an account? Sign Up Here</button>
    <p class="center" style="margin:12px 0 0; font-size:12px; color:#94a3b8;">Demo customer: <strong style="color:#38BDF8;">09171234567</strong> / <strong style="color:#10B981;">1234</strong></p>
  </div>

  <!-- LOGGED-IN CUSTOMER APP -->
  <div id="view-app" class="hidden">
    <div class="top-nav">
      <div class="brand">
        <img src="{{ logo_uri }}" alt="PaQueue" />
        <div>
          <div class="brand-wordmark" style="font-size:15px; line-height:1.1;">PA<span>QUEUE</span></div>
          <div id="user-mobile-label" style="font-size:11px; color:#94a3b8; font-weight:600;"></div>
        </div>
      </div>
      <button class="btn-signout" onclick="logout()">Sign Out</button>
    </div>

    <div class="tabs">
      <button id="tab-order-btn" class="tab-btn active" onclick="switchTab('order')">Order &amp; Queue</button>
      <button id="tab-profile-btn" class="tab-btn" onclick="switchTab('profile')">My Profile</button>
    </div>

    <!-- TAB 1: ORDER & QUEUE -->
    <div id="tab-order">
      <div id="step-order">
        <div id="shop-pills" class="shop-pills"></div>

        <div class="shop-hero">
          <div class="shop-meta-row">
            <div class="shop-icon-pill"><span id="hero-icon">☕</span><span id="hero-mode">Menu &amp; Queue</span></div>
            <div class="shop-icon-pill" id="hero-live-wait">Est. 5 min</div>
          </div>
          <h1 id="hero-shop-name">Loading...</h1>
          <p id="hero-tagline"></p>
        </div>

        <div class="order-steps-grid">
          <div class="card">
            <h2>1. Required Shop Details</h2>
            <p class="muted" style="margin-top:0;">Auto-filled from your reusable PaQueue profile. Missing fields save automatically.</p>
            <div id="fields-container"></div>
            <p id="field-hint" style="font-size:13px; font-weight:600; margin:10px 0 0;"></p>
          </div>

          <div id="menu-card" class="card locked">
            <h2 id="menu-heading">2. Choose Your Order</h2>
            <div id="menu-grid" class="menu-grid"></div>
            <div id="queue-only-box" class="hidden" style="padding:12px; border-radius:12px; background:var(--shop-surface-alt); border:1px solid var(--shop-border); margin-top:8px;">
              <p class="muted" style="margin:0;">This establishment runs in <strong>Express Queue Mode</strong>. Your saved profile fields are sent straight to the counter.</p>
            </div>

            <div id="cart-summary" class="cart-summary hidden">
              <span id="cart-count-text">0 items selected</span>
              <span id="cart-total-text">₱0</span>
            </div>

            <label>Per-Session Note (Optional)</label>
            <input id="session-note" type="text" placeholder="e.g., Party of 4 / Less ice / Cash deposit" />

            <label class="priority-box" id="priority-toggle-label">
              <div>
                <div style="font-weight:700; font-size:13px; text-transform:none; color:var(--shop-text);">Priority Lane (Senior / PWD / Pregnant)</div>
                <div class="muted" style="font-size:11px; text-transform:none; font-weight:500;">Flags your ticket for priority counter service.</div>
              </div>
              <input id="priority-checkbox" type="checkbox" onchange="togglePriorityStyle()" />
            </label>

            <button id="btn-generate" class="btn-primary" onclick="submitOrder()">Generate Order QR Code</button>
          </div>
        </div>
      </div>

      <div id="step-qr" class="card center hidden">
        <div class="shop-icon-pill" style="background:var(--shop-surface-alt); color:var(--shop-accent); border:1px solid var(--shop-border);">Waiting for Cashier Scan</div>
        <h2 id="qr-shop-title" style="margin:12px 0 4px;">Show QR to Staff</h2>
        <p class="muted" style="margin:0;">Keep this screen open — it switches to your live ETA automatically.</p>
        <div id="qrcode"></div>
        <p style="margin:4px 0 0;">Ticket Code: <strong id="qr-order-code"></strong></p>
        <div id="qr-items-preview" class="order-strip"></div>
        <button class="btn-danger" onclick="leaveQueue()">Cancel Ticket</button>
      </div>

      <div id="step-eta" class="card hidden">
        <div class="eta-card">
          <div class="eta-pill"><span class="pulse-dot"></span><span id="status-badge">IN QUEUE</span></div>
          <div class="queue-num" id="queue-number">#--</div>
          <div id="priority-badge-live" class="hidden" style="display:inline-block; background:#10B981; color:#06131f; font-size:11px; font-weight:800; padding:4px 10px; border-radius:999px; margin-bottom:6px;">PRIORITY LANE</div>
          <p style="margin: 4px 0 0; font-size: 16px; opacity: 0.95;">Estimated Wait: <strong id="eta-countdown">--:--</strong></p>
        </div>
        <div id="eta-items-preview" class="order-strip"></div>
        <p id="eta-note" class="muted" style="margin:10px 0 0;"></p>
        <button class="btn-danger" onclick="leaveQueue()">Leave Queue</button>
      </div>
    </div>

    <!-- TAB 2: PROFILE -->
    <div id="tab-profile" class="hidden">
      <div class="profile-grid">
        <div class="card">
          <h2>My Reusable Attributes</h2>
          <p class="muted" style="margin-top:0;">Saved once in PaQueue and automatically shared only with shops that require them.</p>
          <div id="profile-attr-list"></div>
        </div>

        <div class="card">
          <h2>Add or Discover Attributes</h2>
          <label>Search Establishments &amp; Fields</label>
          <input id="attr-search" type="text" placeholder="Search (e.g., in_game_name, hmo, student_id, PNB)..." oninput="renderDiscoverAttributes()" />
          <div id="discover-list" style="margin-top:10px;"></div>

          <label style="margin-top:18px;">Attribute Name</label>
          <input id="new-attr-key" type="text" placeholder="e.g., hmo_card" />
          <label>Your Value</label>
          <input id="new-attr-val" type="text" placeholder="e.g., Maxicare 1234-5678" />
          <button class="btn-primary" onclick="saveProfileAttribute()">Save Attribute</button>
        </div>
      </div>
    </div>
  </div>
</div>

<div id="ready-modal" class="modal-bg hidden">
  <div class="modal">
    <div id="ready-icon" style="font-size: 46px; margin-bottom: 6px;">🎉</div>
    <h2 style="color: #10B981; margin-bottom: 6px;">It's Your Turn!</h2>
    <p id="ready-text" class="muted" style="margin-top:0;">Please proceed to the counter.</p>
    <div id="ready-items-preview" class="order-strip" style="margin-bottom: 14px;"></div>
    <button class="btn-primary" onclick="dismissReadyModal()">Got It — Heading to Counter</button>
  </div>
</div>

<script>
  const INITIAL_SHOP_ID = "{{ join_shop_id }}";
  const INSTANT_JOIN_MODE = "{{ instant_join }}" === "1";

  let isRegisterMode = false;
  let currentUser = null;
  let shops = [];
  let selectedShop = null;
  let cart = {};
  let activeOrderCode = null;
  let pollTimer = null;
  let lastCallCount = 0;

  async function init() {
    const res = await fetch("/api/me");
    const me = await res.json();
    if (me.authenticated) {
      currentUser = me;
      await enterApp(me.active_order);
    } else {
      document.getElementById("view-auth").classList.remove("hidden");
    }
  }

  function applyShopTheme(shop) {
    if (!shop || !shop.theme) return;
    const t = shop.theme;
    const root = document.documentElement.style;
    root.setProperty("--shop-primary", t.primary || "#10B981");
    root.setProperty("--shop-accent", t.accent || "#38BDF8");
    root.setProperty("--shop-bg", t.bg || "#0b1120");
    root.setProperty("--shop-surface", t.surface || "#111c33");
    root.setProperty("--shop-surface-alt", t.surface_alt || "#182542");
    root.setProperty("--shop-text", t.text || "#f8fafc");
    root.setProperty("--shop-muted", t.muted || "#94a3b8");
    root.setProperty("--shop-border", t.border || "#263659");
    root.setProperty("--shop-banner", t.banner || "linear-gradient(135deg,#0f172a,#059669)");
    root.setProperty("--shop-heading-font", t.font_heading || "'Plus Jakarta Sans', sans-serif");
    document.body.classList.toggle("dark-theme", Boolean(t.dark));
  }

  function togglePriorityStyle() {
    document.getElementById("priority-toggle-label").classList.toggle("active", document.getElementById("priority-checkbox").checked);
  }

  function toggleAuthMode() {
    isRegisterMode = !isRegisterMode;
    document.getElementById("auth-submit").textContent = isRegisterMode ? "Create PaQueue Account" : "Sign In";
    document.getElementById("auth-toggle").textContent = isRegisterMode ? "Already have an account? Sign In" : "Need an account? Sign Up Here";
    document.getElementById("auth-error").textContent = "";
    if (isRegisterMode) {
      document.getElementById("auth-mobile").value = "";
      document.getElementById("auth-password").value = "";
    }
  }

  async function submitAuth() {
    const mobile = document.getElementById("auth-mobile").value.trim();
    const password = document.getElementById("auth-password").value.trim();
    const url = isRegisterMode ? "/api/auth/register" : "/api/auth/login";
    const res = await fetch(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ mobile, password }) });
    const data = await res.json();
    if (!res.ok) { document.getElementById("auth-error").textContent = data.error || "Authentication failed."; return; }
    const meRes = await fetch("/api/me");
    currentUser = await meRes.json();
    await enterApp(currentUser.active_order);
  }

  async function logout() {
    clearInterval(pollTimer);
    await fetch("/api/auth/logout", { method: "POST" });
    location.href = "/";
  }

  async function enterApp(activeOrder) {
    document.getElementById("view-auth").classList.add("hidden");
    document.getElementById("view-app").classList.remove("hidden");
    document.getElementById("user-mobile-label").textContent = currentUser.mobile;
    await loadShops();
    renderProfile();
    if (activeOrder) {
      const orderShop = shops.find(s => s.id === activeOrder.shop_id);
      if (orderShop) { selectedShop = orderShop; applyShopTheme(orderShop); }
      activeOrderCode = activeOrder.order_code;
      lastCallCount = activeOrder.call_count || 0;
      showOrderTracking(activeOrder);
      pollTimer = setInterval(pollOrderStatus, 2000);
    }
  }

  function switchTab(tab) {
    document.getElementById("tab-order").classList.toggle("hidden", tab !== "order");
    document.getElementById("tab-profile").classList.toggle("hidden", tab !== "profile");
    document.getElementById("tab-order-btn").classList.toggle("active", tab === "order");
    document.getElementById("tab-profile-btn").classList.toggle("active", tab === "profile");
    if (tab === "profile") renderProfile();
    if (tab === "order" && selectedShop) selectShop(selectedShop.id);
  }

  async function loadShops() {
    const res = await fetch("/api/shops");
    shops = await res.json();
    if (INITIAL_SHOP_ID) {
      const matched = shops.find(s => String(s.id) === String(INITIAL_SHOP_ID));
      if (matched) selectedShop = matched;
    }
    if (!selectedShop && shops.length) selectedShop = shops[0];
    renderShopPills();
    if (selectedShop) selectShop(selectedShop.id);
  }

  let pillsDragInitialized = false;
  let pillsDragged = false;

  function setupShopPillsScroll() {
    if (pillsDragInitialized) return;
    pillsDragInitialized = true;
    const el = document.getElementById("shop-pills");
    let isDown = false;
    let startX = 0;
    let startScrollLeft = 0;

    el.addEventListener("mousedown", (e) => {
      if (e.button !== 0) return;
      isDown = true;
      pillsDragged = false;
      el.classList.add("dragging");
      startX = e.pageX - el.offsetLeft;
      startScrollLeft = el.scrollLeft;
    });

    window.addEventListener("mouseup", () => {
      if (!isDown) return;
      isDown = false;
      el.classList.remove("dragging");
      setTimeout(() => { pillsDragged = false; }, 0);
    });

    el.addEventListener("mousemove", (e) => {
      if (!isDown) return;
      const x = e.pageX - el.offsetLeft;
      const walk = x - startX;
      if (Math.abs(walk) > 5) {
        pillsDragged = true;
        e.preventDefault();
        el.scrollLeft = startScrollLeft - walk;
      }
    });

    el.addEventListener("wheel", (e) => {
      if (Math.abs(e.deltaY) > Math.abs(e.deltaX)) {
        e.preventDefault();
        el.scrollLeft += e.deltaY;
      }
    }, { passive: false });
  }

  function renderShopPills() {
    setupShopPillsScroll();
    const container = document.getElementById("shop-pills");
    container.innerHTML = "";
    shops.forEach(s => {
      const btn = document.createElement("button");
      btn.className = "shop-pill" + (selectedShop && s.id === selectedShop.id ? " active" : "");
      btn.innerHTML = `<span>${s.theme.icon || "🏪"}</span><span>${s.name}</span>`;
      btn.onclick = () => {
        if (pillsDragged) return;
        selectShop(s.id);
      };
      container.appendChild(btn);
    });
  }

  function selectShop(shopId) {
    selectedShop = shops.find(s => s.id === shopId) || shops[0];
    if (!selectedShop) return;
    cart = {};
    applyShopTheme(selectedShop);
    renderShopPills();

    const hasMenu = selectedShop.menu.length > 0;
    document.getElementById("hero-icon").textContent = selectedShop.theme.icon || "🏪";
    document.getElementById("hero-mode").textContent = `${selectedShop.category} • ${hasMenu ? "Order & Queue" : "Express Queue"}`;
    document.getElementById("hero-live-wait").textContent = `${selectedShop.active_queue_count} in line • ~${selectedShop.suggested_eta}m wait`;
    document.getElementById("hero-shop-name").textContent = selectedShop.name;
    document.getElementById("hero-tagline").textContent = selectedShop.theme.tagline || "";

    const fieldsBox = document.getElementById("fields-container");
    fieldsBox.innerHTML = "";
    selectedShop.required_fields.forEach(field => {
      const label = document.createElement("label");
      label.textContent = field.replace(/_/g, " ");
      const input = document.createElement("input");
      input.type = "text";
      input.id = "field_" + field;
      input.placeholder = `Enter ${field.replace(/_/g, " ")}...`;
      input.value = currentUser.attributes[field] || "";
      input.addEventListener("input", validateFields);
      fieldsBox.appendChild(label);
      fieldsBox.appendChild(input);
    });

    const grid = document.getElementById("menu-grid");
    const qBox = document.getElementById("queue-only-box");
    if (hasMenu) {
      document.getElementById("menu-heading").textContent = "2. Choose Your Order";
      document.getElementById("btn-generate").textContent = "Generate Order QR Code";
      grid.classList.remove("hidden");
      qBox.classList.add("hidden");
      renderMenuGrid();
    } else {
      document.getElementById("menu-heading").textContent = "2. Join Express Queue";
      document.getElementById("btn-generate").textContent = INSTANT_JOIN_MODE ? "Join Live Queue Instantly" : "Generate Queue QR Code";
      grid.classList.add("hidden");
      qBox.classList.remove("hidden");
      document.getElementById("cart-summary").classList.add("hidden");
    }
    validateFields();
  }

  function renderMenuGrid() {
    const grid = document.getElementById("menu-grid");
    grid.innerHTML = "";
    selectedShop.menu.forEach(item => {
      const qty = cart[item.name] || 0;
      const card = document.createElement("div");
      card.className = "product-card" + (qty > 0 ? " selected" : "");
      card.innerHTML = `
        <img class="product-img" src="${item.image}" alt="${item.name}" />
        <div class="product-body">
          <div class="product-title">${item.name}</div>
          <div class="product-desc">${item.description || "Freshly prepared to order."}</div>
          <div class="product-footer">
            <span class="product-price">₱${item.price}</span>
            <div class="qty-control">
              ${qty > 0 ? `<button class="qty-btn minus">−</button><span class="qty-num">${qty}</span>` : ""}
              <button class="qty-btn add">+</button>
            </div>
          </div>
        </div>
      `;
      const minusBtn = card.querySelector(".minus");
      if (minusBtn) minusBtn.onclick = () => changeQty(item.name, -1);
      card.querySelector(".add").onclick = () => changeQty(item.name, 1);
      grid.appendChild(card);
    });
    updateCartSummary();
  }

  function changeQty(itemName, delta) {
    const next = (cart[itemName] || 0) + delta;
    if (next <= 0) delete cart[itemName];
    else cart[itemName] = next;
    renderMenuGrid();
  }

  function updateCartSummary() {
    const summary = document.getElementById("cart-summary");
    let count = 0, total = 0;
    selectedShop.menu.forEach(item => {
      const q = cart[item.name] || 0;
      count += q; total += q * item.price;
    });
    if (count > 0) {
      summary.classList.remove("hidden");
      document.getElementById("cart-count-text").textContent = `${count} item${count > 1 ? "s" : ""} selected`;
      document.getElementById("cart-total-text").textContent = `₱${total.toFixed(0)}`;
    } else {
      summary.classList.add("hidden");
    }
  }

  function validateFields() {
    if (!selectedShop) return;
    let allFilled = true;
    selectedShop.required_fields.forEach(field => {
      const el = document.getElementById("field_" + field);
      if (!el || !el.value.trim()) allFilled = false;
    });
    const menuCard = document.getElementById("menu-card");
    const hint = document.getElementById("field-hint");
    if (allFilled) {
      menuCard.classList.remove("locked");
      hint.textContent = "✓ Profile fields ready — Step 2 unlocked!";
      hint.style.color = "#10B981";
    } else {
      menuCard.classList.add("locked");
      hint.textContent = "Complete every required field above to unlock Step 2.";
      hint.style.color = "#f59e0b";
    }
  }

  async function submitOrder() {
    const customer_fields = {};
    selectedShop.required_fields.forEach(f => {
      const val = document.getElementById("field_" + f).value.trim();
      customer_fields[f] = val;
      currentUser.attributes[f] = val;
    });
    const items = Object.entries(cart).map(([name, qty]) => ({ name, qty }));
    const session_note = document.getElementById("session-note").value.trim();
    const priority_type = document.getElementById("priority-checkbox").checked ? "PRIORITY" : "REGULAR";

    if (selectedShop.menu.length > 0 && !items.length) {
      alert("Tap '+' on at least one item to add it to your order.");
      return;
    }

    const res = await fetch("/api/orders", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ shop_id: selectedShop.id, customer_fields, items, session_note, priority_type, instant_join: INSTANT_JOIN_MODE })
    });
    const order = await res.json();
    if (!res.ok) { alert(order.error || "Could not create ticket."); return; }

    activeOrderCode = order.order_code;
    lastCallCount = order.call_count || 0;
    showOrderTracking(order);
    if ("Notification" in window && Notification.permission === "default") Notification.requestPermission();
    clearInterval(pollTimer);
    pollTimer = setInterval(pollOrderStatus, 2000);
  }

  function renderOrderMiniStrip(containerId, items) {
    const box = document.getElementById(containerId);
    if (!items || !items.length) { box.innerHTML = ""; return; }
    box.innerHTML = items.map(it => `
      <div class="order-mini-row">
        <img class="order-mini-img" src="${it.image}" alt="${it.name}" />
        <div style="flex:1;">
          <div style="font-weight:700; font-size:14px;">${it.qty}× ${it.name}</div>
          <div class="muted" style="font-size:12px;">₱${(it.price * it.qty).toFixed(0)}</div>
        </div>
      </div>
    `).join("");
  }

  function showOrderTracking(order) {
    document.getElementById("step-order").classList.add("hidden");
    const shop = shops.find(s => s.id === order.shop_id);
    const shopName = shop ? shop.name : "Shop";
    if (shop) applyShopTheme(shop);

    if (order.status === "PENDING_SCAN") {
      document.getElementById("step-eta").classList.add("hidden");
      document.getElementById("step-qr").classList.remove("hidden");
      document.getElementById("qr-shop-title").textContent = `Show QR to ${shopName}`;
      document.getElementById("qr-order-code").textContent = order.order_code;
      renderOrderMiniStrip("qr-items-preview", order.items);
      const qrBox = document.getElementById("qrcode");
      qrBox.innerHTML = "";
      new QRCode(qrBox, { text: order.order_code, width: 200, height: 200 });
    } else if (order.status === "PREPARING" || order.status === "READY") {
      document.getElementById("step-qr").classList.add("hidden");
      document.getElementById("step-eta").classList.remove("hidden");
      document.getElementById("status-badge").textContent =
        order.status === "READY" ? `${shopName.toUpperCase()} • NOW SERVING` : `${shopName.toUpperCase()} • IN QUEUE`;
      document.getElementById("queue-number").textContent = `Queue #${order.queue_number}`;
      document.getElementById("priority-badge-live").classList.toggle("hidden", order.priority_type !== "PRIORITY");
      const mins = Math.floor((order.remaining_seconds || 0) / 60);
      const secs = String((order.remaining_seconds || 0) % 60).padStart(2, "0");
      document.getElementById("eta-countdown").textContent = order.status === "READY" ? "0m 00s" : `${mins}m ${secs}s`;
      renderOrderMiniStrip("eta-items-preview", order.items);
      document.getElementById("eta-note").textContent = order.session_note ? `Note: ${order.session_note}` : "";
    }
  }

  async function pollOrderStatus() {
    if (!activeOrderCode) return;
    const res = await fetch(`/api/orders/${activeOrderCode}`);
    if (!res.ok) return;
    const order = await res.json();
    if (order.status === "PREPARING") {
      showOrderTracking(order);
    } else if (order.status === "READY") {
      showOrderTracking(order);
      if ((order.call_count || 1) > lastCallCount) {
        lastCallCount = order.call_count || 1;
        const shop = shops.find(s => s.id === order.shop_id);
        document.getElementById("ready-icon").textContent = (shop && shop.theme.icon) || "🎉";
        document.getElementById("ready-text").textContent =
          `Queue #${order.queue_number} (${order.order_code}) at ${shop ? shop.name : "the counter"} is now being called!`;
        renderOrderMiniStrip("ready-items-preview", order.items);
        document.getElementById("ready-modal").classList.remove("hidden");
        playChime();
        if ("Notification" in window && Notification.permission === "granted") {
          new Notification("PaQueue — It's Your Turn!", { body: `Queue #${order.queue_number} is ready!` });
        }
      }
    } else if (order.status === "CANCELLED" || order.status === "COMPLETED" || order.status === "NO_SHOW") {
      clearInterval(pollTimer);
      resetOrder();
    }
  }

  async function leaveQueue() {
    if (!activeOrderCode) return;
    await fetch(`/api/orders/${activeOrderCode}/status`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ status: "CANCELLED" })
    });
    resetOrder();
  }

  function dismissReadyModal() { document.getElementById("ready-modal").classList.add("hidden"); }

  function resetOrder() {
    clearInterval(pollTimer);
    activeOrderCode = null;
    lastCallCount = 0;
    cart = {};
    document.getElementById("ready-modal").classList.add("hidden");
    document.getElementById("step-qr").classList.add("hidden");
    document.getElementById("step-eta").classList.add("hidden");
    document.getElementById("step-order").classList.remove("hidden");
    document.getElementById("session-note").value = "";
    document.getElementById("priority-checkbox").checked = false;
    togglePriorityStyle();
    loadShops();
  }

  function getAttributeUsageMap() {
    const map = {};
    shops.forEach(s => s.required_fields.forEach(f => { (map[f] = map[f] || []).push(s.name); }));
    return map;
  }

  function renderProfile() {
    const usage = getAttributeUsageMap();
    const list = document.getElementById("profile-attr-list");
    const entries = Object.entries(currentUser.attributes || {});
    if (!entries.length) { list.innerHTML = `<p class="muted">No saved attributes yet. Add one below!</p>`; }
    else {
      list.innerHTML = "";
      entries.forEach(([key, val]) => {
        const usedBy = usage[key] ? usage[key].join(", ") : "Custom attribute";
        const div = document.createElement("div");
        div.className = "attr-row";
        div.innerHTML = `<div><strong>${key}:</strong> ${val}<div class="muted" style="font-size:12px;">Used in: ${usedBy}</div></div><button class="btn-danger btn-sm">Delete</button>`;
        div.querySelector("button").onclick = () => deleteAttribute(key);
        list.appendChild(div);
      });
    }
    renderDiscoverAttributes();
  }

  function renderDiscoverAttributes() {
    const q = (document.getElementById("attr-search").value || "").trim().toLowerCase();
    const usage = getAttributeUsageMap();
    const list = document.getElementById("discover-list");
    list.innerHTML = "";
    Object.entries(usage)
      .filter(([key, shopNames]) => !q || key.includes(q) || shopNames.join(" ").toLowerCase().includes(q))
      .forEach(([key, shopNames]) => {
        const div = document.createElement("div");
        div.className = "discover-item";
        div.innerHTML = `<strong>${key}</strong><div class="muted" style="font-size:12px;">Required by: ${shopNames.join(", ")}</div>`;
        div.onclick = () => {
          document.getElementById("new-attr-key").value = key;
          document.getElementById("new-attr-val").value = currentUser.attributes[key] || "";
          document.getElementById("new-attr-val").focus();
        };
        list.appendChild(div);
      });
  }

  async function saveProfileAttribute() {
    const key = document.getElementById("new-attr-key").value.trim().toLowerCase().replace(/\s+/g, "_");
    const val = document.getElementById("new-attr-val").value.trim();
    if (!key || !val) return alert("Enter both attribute name and value.");
    const res = await fetch("/api/me/attributes", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ attributes: { [key]: val } }) });
    const data = await res.json();
    currentUser.attributes = data.attributes;
    document.getElementById("new-attr-key").value = "";
    document.getElementById("new-attr-val").value = "";
    renderProfile();
  }

  async function deleteAttribute(key) {
    const res = await fetch("/api/me/attributes", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ attributes: { [key]: "" } }) });
    const data = await res.json();
    currentUser.attributes = data.attributes;
    renderProfile();
  }

  function playChime() {
    try {
      const ctx = new (window.AudioContext || window.webkitAudioContext)();
      const osc = ctx.createOscillator();
      osc.type = "sine";
      osc.frequency.setValueAtTime(880, ctx.currentTime);
      osc.connect(ctx.destination);
      osc.start();
      osc.stop(ctx.currentTime + 0.28);
    } catch (e) {}
  }

  init();
</script>
</body>
</html>
"""

OWNER_HTML = r"""
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>PaQueue — Shop Owner Console</title>
  <link rel="icon" type="image/svg+xml" href="{{ logo_uri }}" />
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@700&display=swap" rel="stylesheet">
  <script src="https://unpkg.com/html5-qrcode"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/qrcodejs/1.0.0/qrcode.min.js"></script>
  <style>
    :root {
      --pq-navy: #0F172A;
      --pq-emerald: #10B981;
      --pq-cyan: #38BDF8;
      --shop-banner: linear-gradient(135deg, #0f172a 0%, #0d3b4c 55%, #059669 100%);
    }
    * { box-sizing: border-box; }
    body { font-family: 'Plus Jakarta Sans', system-ui, sans-serif; background: #f1f5f9; margin: 0; padding: 20px 16px 48px; color: #0f172a; }
    .auth-wrap { max-width: 460px; margin: 36px auto; background: #0F172A; color: #f8fafc; border-radius: 22px; padding: 28px; box-shadow: 0 18px 40px rgba(15,23,42,0.28); }
    .auth-wrap input, .auth-wrap select { background: #182542; border-color: #263659; color: #ffffff; }
    .auth-wrap label { color: #94a3b8; }

    .grid { max-width: 1120px; margin: 0 auto; display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
    @media (max-width: 820px) { .grid { grid-template-columns: 1fr; } }

    .hero-bar { grid-column: 1 / -1; background: var(--shop-banner); color: #ffffff; border-radius: 20px; padding: 22px 24px; box-shadow: 0 12px 28px rgba(15, 23, 42, 0.2); }
    .brand-lockup { display: flex; align-items: center; gap: 12px; }
    .brand-lockup img { width: 46px; height: 46px; border-radius: 12px; }
    .card { background: #ffffff; border: 1px solid #e2e8f0; border-radius: 18px; padding: 20px; box-shadow: 0 4px 16px rgba(15, 23, 42, 0.04); }
    .full { grid-column: 1 / -1; }
    h1, h2, h3 { margin-top: 0; font-family: 'Space Grotesk', system-ui, sans-serif; }
    label { display: block; font-size: 11px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.05em; color: #64748b; margin-bottom: 4px; }
    input, select { width: 100%; padding: 10px 12px; border: 1.5px solid #cbd5e1; border-radius: 10px; margin-bottom: 10px; background: #fff; font-family: inherit; font-size: 14px; }
    input:focus, select:focus { outline: none; border-color: var(--pq-emerald); }

    button { padding: 10px 15px; border: none; border-radius: 10px; font-family: inherit; font-weight: 700; font-size: 13px; cursor: pointer; }
    .btn-primary { background: #0F172A; color: #fff; }
    .btn-green { background: #10B981; color: #06131f; }
    .btn-amber { background: #fef3c7; color: #b45309; }
    .btn-red { background: #fee2e2; color: #b91c1c; }
    .btn-gray { background: #e2e8f0; color: #0f172a; }
    .btn-glass { background: rgba(255,255,255,0.18); color: #fff; backdrop-filter: blur(6px); text-decoration: none; display: inline-flex; align-items: center; }

    .row-flex { display: flex; gap: 10px; align-items: center; flex-wrap: wrap; }
    .owner-menu-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 12px; margin-top: 12px; }
    .owner-item-card { border: 1px solid #e2e8f0; border-radius: 14px; overflow: hidden; background: #f8fafc; display: flex; flex-direction: column; }
    .owner-item-card img { width: 100%; height: 110px; object-fit: cover; }
    .owner-item-body { padding: 10px; flex: 1; display: flex; flex-direction: column; justify-content: space-between; }

    .order-card { border: 1.5px solid #e2e8f0; border-left: 5px solid var(--pq-navy); border-radius: 14px; padding: 14px; margin-bottom: 12px; background: #f8fafc; }
    .order-card.ready { border-left-color: #10B981; background: #ecfdf5; }
    .order-card.priority { border-left-color: #f59e0b; }

    .kitchen-thumbs { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 10px; }
    .kitchen-thumb { display: flex; align-items: center; gap: 8px; background: #ffffff; border: 1px solid #e2e8f0; border-radius: 10px; padding: 6px 10px 6px 6px; font-size: 13px; font-weight: 600; }
    .kitchen-thumb img { width: 40px; height: 40px; border-radius: 8px; object-fit: cover; }

    .pill { display: inline-block; font-size: 11px; font-weight: 800; padding: 4px 9px; border-radius: 999px; background: #dbeafe; color: #1e40af; }
    .pill-ready { background: #d1fae5; color: #065f46; }
    .pill-priority { background: #fef3c7; color: #b45309; margin-left: 6px; }

    table { width: 100%; border-collapse: collapse; font-size: 13px; }
    th, td { text-align: left; padding: 10px 8px; border-bottom: 1px solid #e2e8f0; }
    th { color: #64748b; font-size: 11px; text-transform: uppercase; letter-spacing: 0.05em; }

    .entrance-qr-wrap { display: flex; gap: 16px; align-items: center; flex-wrap: wrap; background: #f8fafc; border: 1px dashed #94a3b8; border-radius: 14px; padding: 14px; margin-top: 10px; }
    #shop-entrance-qr { background: #fff; padding: 10px; border-radius: 12px; border: 1px solid #e2e8f0; }
    .hidden { display: none !important; }
  </style>
</head>
<body>

<!-- SHOP OWNER LOGIN / REGISTER -->
<div id="owner-auth-view" class="auth-wrap hidden">
  <div style="text-align:center; margin-bottom:18px;">
    <img src="{{ logo_uri }}" alt="PaQueue" style="width:76px; height:76px; border-radius:18px; margin-bottom:8px;" />
    <h1 style="margin:0 0 4px; font-size:24px;">PA<span style="color:#10B981;">QUEUE</span> Shopkeeper</h1>
    <p id="owner-auth-sub" style="margin:0; font-size:13px; color:#94a3b8;">Sign in to manage your shop's queue, menu, and QR scanner.</p>
  </div>

  <div id="owner-login-fields">
    <label>Owner Username</label>
    <input id="owner-username" type="text" placeholder="e.g., coffee, maimai, pnb" value="coffee" />
    <label>Password</label>
    <input id="owner-password" type="password" placeholder="Enter password" value="1234" />
  </div>

  <div id="owner-register-fields" class="hidden">
    <label>New Shop Name</label>
    <input id="reg-shop-name" type="text" placeholder="e.g., Matcha Lab Manila" />
    <label>Category</label>
    <input id="reg-shop-category" type="text" placeholder="e.g., Cafe, Clinic, Salon" />
    <label>Required Customer Fields (comma-separated)</label>
    <input id="reg-shop-fields" type="text" value="name" />
    <label>Design Theme</label>
    <select id="reg-shop-theme"></select>
    <label>Choose Owner Username</label>
    <input id="reg-username" type="text" placeholder="e.g., matchalab" />
    <label>Choose Password</label>
    <input id="reg-password" type="password" placeholder="Min 4 characters" />
  </div>

  <p id="owner-auth-err" style="color:#f87171; font-size:13px; margin:4px 0 10px;"></p>
  <button id="owner-auth-submit" class="btn-green" style="width:100%; padding:12px;" onclick="submitOwnerAuth()">Sign In to My Shop</button>
  <button id="owner-auth-toggle" class="btn-gray" style="width:100%; margin-top:10px; background:#182542; color:#f8fafc;" onclick="toggleOwnerRegister()">Register a New Shop Account</button>
  <p style="text-align:center; font-size:12px; color:#94a3b8; margin:14px 0 0;">
    Demo shop logins (pw: <strong style="color:#10B981;">1234</strong>): <strong style="color:#38BDF8;">coffee</strong>, <strong style="color:#38BDF8;">maimai</strong>, <strong style="color:#38BDF8;">pnb</strong>, <strong style="color:#38BDF8;">clinic</strong>, <strong style="color:#38BDF8;">barber</strong>
  </p>
</div>

<!-- SHOP OWNER DASHBOARD -->
<div id="owner-app-view" class="grid hidden">
  <div class="hero-bar">
    <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px;">
      <div class="brand-lockup">
        <img src="{{ logo_uri }}" alt="PaQueue" />
        <div>
          <div id="owner-role-label" style="font-size:11px; font-weight:800; opacity:0.85; text-transform:uppercase; letter-spacing:0.08em;">PAQUEUE SHOPKEEPER CONSOLE</div>
          <h1 id="owner-hero-title" style="margin:2px 0 0;">Loading...</h1>
        </div>
      </div>
      <div class="row-flex">
        <a id="admin-back-link" class="btn-glass hidden" style="padding:9px 14px; border-radius:10px; font-size:13px; font-weight:700;" href="/admin">&larr; Admin Hub</a>
        <a id="tv-display-link" class="btn-glass" style="padding:9px 14px; border-radius:10px; font-size:13px; font-weight:700;" href="/display/1" target="_blank">📺 TV Display</a>
        <button class="btn-glass" style="padding:9px 14px; border-radius:10px;" onclick="staffLogout()">Sign Out</button>
      </div>
    </div>

    <!-- Admin-only shop switcher (hidden for normal shopkeepers!) -->
    <div id="admin-shop-switcher" class="hidden" style="margin-top:14px; max-width:360px;">
      <label style="color:rgba(255,255,255,0.85);">Admin Mode — Switch Shop</label>
      <select id="owner-shop-select" onchange="onOwnerShopChange()" style="margin-bottom:0; border:none;"></select>
    </div>
  </div>

  <!-- SHOP BRANDING & REQUIRED FIELDS -->
  <div class="card">
    <h2>Shop Branding &amp; Required Fields</h2>
    <div class="row-flex">
      <div style="flex:1.4;"><label>Shop Name</label><input id="cfg-name" type="text" /></div>
      <div style="flex:1;"><label>Category</label><input id="cfg-category" type="text" /></div>
    </div>
    <label>Shop Tagline</label>
    <input id="cfg-tagline" type="text" placeholder="Short subtitle shown on customer banner" />
    <div class="row-flex">
      <div style="flex:1.4;"><label>Design Theme</label><select id="cfg-theme"></select></div>
      <div style="width:85px;"><label>Icon</label><input id="cfg-icon" type="text" placeholder="☕" /></div>
      <div style="width:120px;"><label>Avg Mins / Guest</label><input id="cfg-avg-min" type="number" min="1" value="5" /></div>
    </div>
    <label>Required Customer Fields (comma-separated)</label>
    <input id="cfg-fields" type="text" placeholder="name, coffee_lover" />
    <button class="btn-primary" onclick="saveShopSettings()">Save Branding &amp; Fields</button>
    <span id="cfg-msg" style="font-size:13px; margin-left:8px; color:#059669; font-weight:600;"></span>
  </div>

  <!-- QR SCANNER & SHOP ENTRANCE QR -->
  <div class="card">
    <h2>Scan Customer QR / Shop Entrance QR</h2>
    <label>Ticket Code (from QR scan or manual input)</label>
    <input id="scan-code" type="text" placeholder="e.g., PQ-1A2B3C" />
    <label>Estimated Wait / Prep Time (Minutes)</label>
    <input id="scan-eta" type="number" value="5" min="1" />
    <div class="row-flex">
      <button class="btn-green" onclick="scanOrder()">Accept &amp; Send to Queue</button>
      <button class="btn-gray" onclick="toggleCamera()">Use Webcam Scanner</button>
    </div>
    <div id="reader" style="margin-top:10px;"></div>
    <div id="pending-shortcuts" style="margin-top:12px;"></div>

    <div class="entrance-qr-wrap">
      <div id="shop-entrance-qr"></div>
      <div style="flex:1; min-width:170px;">
        <div style="font-weight:800; font-size:13px; color:#0F172A;">Shop Entrance QR (Walk-In)</div>
        <p style="margin:4px 0 8px; font-size:12px; color:#64748b;">Print this at your door so customers scan and auto-fill their saved PaQueue profile.</p>
        <div id="entrance-join-url-text" style="font-size:11px; color:#0284c7; word-break:break-all; font-weight:700;"></div>
      </div>
    </div>
  </div>

  <!-- ACTIVE QUEUE -->
  <div class="card full">
    <h2>Active Queue (Priority Tickets Sorted First)</h2>
    <div id="kitchen-queue"><p style="color:#64748b;">No active orders yet.</p></div>
  </div>

  <!-- VISUAL MENU -->
  <div class="card full">
    <h2>Visual Menu Manager (Leave Empty for Queue-Only Mode)</h2>
    <div style="display:grid; grid-template-columns: 1.3fr 0.6fr 1.4fr; gap:10px;">
      <div><label>Product / Service Name</label><input id="menu-item-name" type="text" placeholder="e.g., Iced Americano" /></div>
      <div><label>Price (₱)</label><input id="menu-item-price" type="number" placeholder="120" min="0" /></div>
      <div><label>Short Description</label><input id="menu-item-desc" type="text" placeholder="Freshly brewed or service details" /></div>
    </div>
    <div style="display:grid; grid-template-columns: 1fr 1fr 1fr auto; gap:10px; align-items:end;">
      <div><label>Upload Photo</label><input id="menu-item-file" type="file" accept="image/*" style="padding:7px;" /></div>
      <div><label>Or Image URL</label><input id="menu-item-url" type="text" placeholder="https://..." /></div>
      <div>
        <label>Or Built-In Artwork</label>
        <select id="menu-item-art">
          <option value="default_item">Default PaQueue Cup</option>
          <option value="spanish_latte">Spanish Latte Art</option>
          <option value="caramel_macchiato">Caramel Macchiato Art</option>
          <option value="matcha_espresso">Matcha Fusion Art</option>
          <option value="milk_tea">Milk Tea Art</option>
          <option value="croissant">Croissant Art</option>
          <option value="haircut">Barber Scissors Art</option>
        </select>
      </div>
      <div style="margin-bottom:10px;"><button class="btn-primary" onclick="addMenuItem()">+ Add Item</button></div>
    </div>
    <div id="owner-menu-list" class="owner-menu-grid"></div>
  </div>

  <!-- ORDER LOG -->
  <div class="card full">
    <h2>Shop Queue &amp; Order Log</h2>
    <table>
      <thead><tr><th>Time</th><th>Queue #</th><th>Lane</th><th>Code</th><th>Customer Fields</th><th>Order Summary</th><th>Status</th></tr></thead>
      <tbody id="order-log"></tbody>
    </table>
  </div>
</div>

<script>
  const PRESELECT_SHOP_ID = "{{ preselect_shop_id }}";
  let presets = { themes: {}, item_art: {} };
  let currentStaff = null;
  let shops = [];
  let currentShop = null;
  let scanner = null;
  let isRegOwnerMode = false;
  let pollHandle = null;

  async function init() {
    const pRes = await fetch("/api/presets");
    presets = await pRes.json();
    const optionsHtml = Object.entries(presets.themes).map(([k, t]) => `<option value="${k}">${t.icon} ${t.label}</option>`).join("");
    document.getElementById("cfg-theme").innerHTML = optionsHtml;
    document.getElementById("reg-shop-theme").innerHTML = optionsHtml;

    const meRes = await fetch("/api/staff/me");
    const me = await meRes.json();
    if (me.authenticated) {
      currentStaff = me;
      await enterOwnerConsole();
    } else {
      document.getElementById("owner-auth-view").classList.remove("hidden");
    }
  }

  function toggleOwnerRegister() {
    isRegOwnerMode = !isRegOwnerMode;
    document.getElementById("owner-login-fields").classList.toggle("hidden", isRegOwnerMode);
    document.getElementById("owner-register-fields").classList.toggle("hidden", !isRegOwnerMode);
    document.getElementById("owner-auth-submit").textContent = isRegOwnerMode ? "Create Shop & Owner Account" : "Sign In to My Shop";
    document.getElementById("owner-auth-toggle").textContent = isRegOwnerMode ? "Already have a shop account? Sign In" : "Register a New Shop Account";
    document.getElementById("owner-auth-err").textContent = "";
  }

  async function submitOwnerAuth() {
    document.getElementById("owner-auth-err").textContent = "";
    if (!isRegOwnerMode) {
      const username = document.getElementById("owner-username").value.trim();
      const password = document.getElementById("owner-password").value.trim();
      const res = await fetch("/api/staff/login", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ username, password }) });
      const data = await res.json();
      if (!res.ok) { document.getElementById("owner-auth-err").textContent = data.error || "Login failed."; return; }
      currentStaff = data;
      await enterOwnerConsole();
    } else {
      const payload = {
        shop_name: document.getElementById("reg-shop-name").value.trim(),
        category: document.getElementById("reg-shop-category").value.trim() || "General",
        required_fields: document.getElementById("reg-shop-fields").value.split(","),
        theme_preset: document.getElementById("reg-shop-theme").value,
        username: document.getElementById("reg-username").value.trim(),
        password: document.getElementById("reg-password").value.trim(),
      };
      const res = await fetch("/api/staff/register-owner", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
      const data = await res.json();
      if (!res.ok) { document.getElementById("owner-auth-err").textContent = data.error || "Registration failed."; return; }
      currentStaff = data;
      await enterOwnerConsole();
    }
  }

  async function staffLogout() {
    clearInterval(pollHandle);
    await fetch("/api/staff/logout", { method: "POST" });
    location.href = "/owner";
  }

  async function enterOwnerConsole() {
    document.getElementById("owner-auth-view").classList.add("hidden");
    document.getElementById("owner-app-view").classList.remove("hidden");

    const isAdmin = currentStaff.role === "ADMIN";
    document.getElementById("admin-back-link").classList.toggle("hidden", !isAdmin);
    document.getElementById("admin-shop-switcher").classList.toggle("hidden", !isAdmin);
    document.getElementById("owner-role-label").textContent = isAdmin
      ? `PAQUEUE ADMIN MODE • SIGNED IN AS ${currentStaff.username.toUpperCase()}`
      : `PAQUEUE SHOPKEEPER • SIGNED IN AS ${currentStaff.username.toUpperCase()}`;

    await loadShops();
    clearInterval(pollHandle);
    pollHandle = setInterval(refreshOrders, 2000);
  }

  async function loadShops(selectId) {
    const res = await fetch("/api/shops");
    const allShops = await res.json();

    if (currentStaff.role === "ADMIN") {
      shops = allShops;
      const sel = document.getElementById("owner-shop-select");
      sel.innerHTML = "";
      shops.forEach(s => {
        const opt = document.createElement("option");
        opt.value = s.id;
        opt.textContent = `${s.theme.icon || "🏪"} ${s.name} (${s.category})`;
        sel.appendChild(opt);
      });
      const targetId = selectId || PRESELECT_SHOP_ID || (shops[0] && shops[0].id);
      if (targetId) sel.value = targetId;
      onOwnerShopChange();
    } else {
      shops = allShops.filter(s => s.id === currentStaff.shop_id);
      currentShop = shops[0];
      if (currentShop) bindCurrentShop();
    }
  }

  function onOwnerShopChange() {
    const id = parseInt(document.getElementById("owner-shop-select").value, 10);
    currentShop = shops.find(s => s.id === id) || shops[0];
    if (currentShop) bindCurrentShop();
  }

  function bindCurrentShop() {
    const t = currentShop.theme || {};
    document.documentElement.style.setProperty("--shop-banner", t.banner || "linear-gradient(135deg,#0f172a,#059669)");
    document.getElementById("owner-hero-title").textContent = `${t.icon || "🏪"} ${currentShop.name}`;
    document.getElementById("tv-display-link").href = `/display/${currentShop.id}`;

    document.getElementById("cfg-name").value = currentShop.name;
    document.getElementById("cfg-category").value = currentShop.category || "General";
    document.getElementById("cfg-tagline").value = t.tagline || "";
    document.getElementById("cfg-theme").value = t.preset || "paqueue";
    document.getElementById("cfg-icon").value = t.icon || "";
    document.getElementById("cfg-avg-min").value = currentShop.avg_service_minutes || 5;
    document.getElementById("cfg-fields").value = currentShop.required_fields.join(", ");
    document.getElementById("scan-eta").value = currentShop.suggested_eta || 5;

    const joinUrl = `${location.origin}/join/${currentShop.id}`;
    document.getElementById("entrance-join-url-text").textContent = joinUrl;
    const qrBox = document.getElementById("shop-entrance-qr");
    qrBox.innerHTML = "";
    new QRCode(qrBox, { text: joinUrl, width: 108, height: 108 });

    renderMenuEditor();
    refreshOrders();
  }

  async function saveShopSettings() {
    const payload = {
      name: document.getElementById("cfg-name").value.trim(),
      category: document.getElementById("cfg-category").value.trim() || "General",
      tagline: document.getElementById("cfg-tagline").value.trim(),
      theme_preset: document.getElementById("cfg-theme").value,
      icon: document.getElementById("cfg-icon").value.trim(),
      avg_service_minutes: parseInt(document.getElementById("cfg-avg-min").value || "5", 10),
      required_fields: document.getElementById("cfg-fields").value.split(","),
    };
    const res = await fetch(`/api/shops/${currentShop.id}`, { method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
    const data = await res.json();
    if (!res.ok) return alert(data.error);
    document.getElementById("cfg-msg").textContent = "Saved!";
    setTimeout(() => document.getElementById("cfg-msg").textContent = "", 2500);
    await loadShops(currentShop.id);
  }

  function renderMenuEditor() {
    const list = document.getElementById("owner-menu-list");
    if (!currentShop.menu.length) { list.innerHTML = `<p style="color:#64748b; font-size:13px; margin:4px 0;">No menu items yet (Express Queue-Only mode active).</p>`; return; }
    list.innerHTML = "";
    currentShop.menu.forEach((item, idx) => {
      const card = document.createElement("div");
      card.className = "owner-item-card";
      card.innerHTML = `<img src="${item.image}" alt="${item.name}" /><div class="owner-item-body"><div><div style="font-weight:700; font-size:14px;">${item.name}</div><div style="font-size:12px; color:#64748b; margin:3px 0 8px;">${item.description || ""}</div></div><div style="display:flex; justify-content:space-between; align-items:center;"><strong>₱${item.price}</strong><button class="btn-red" style="padding:5px 10px; font-size:12px;">Remove</button></div></div>`;
      card.querySelector("button").onclick = () => removeMenuItem(idx);
      list.appendChild(card);
    });
  }

  function compressImageFile(file) {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = (e) => {
        const img = new Image();
        img.onload = () => {
          const maxDim = 360;
          let w = img.width, h = img.height;
          if (w > h && w > maxDim) { h = Math.round(h * maxDim / w); w = maxDim; }
          else if (h >= w && h > maxDim) { w = Math.round(w * maxDim / h); h = maxDim; }
          const canvas = document.createElement("canvas");
          canvas.width = w; canvas.height = h;
          canvas.getContext("2d").drawImage(img, 0, 0, w, h);
          resolve(canvas.toDataURL("image/jpeg", 0.82));
        };
        img.onerror = reject; img.src = e.target.result;
      };
      reader.onerror = reject; reader.readAsDataURL(file);
    });
  }

  async function addMenuItem() {
    const name = document.getElementById("menu-item-name").value.trim();
    const price = parseFloat(document.getElementById("menu-item-price").value);
    const description = document.getElementById("menu-item-desc").value.trim();
    const fileInput = document.getElementById("menu-item-file");
    const urlInput = document.getElementById("menu-item-url").value.trim();
    const artKey = document.getElementById("menu-item-art").value;
    if (!name || isNaN(price) || price < 0) return alert("Enter a valid product name and price.");

    let image = presets.item_art[artKey] || presets.item_art.default_item;
    if (fileInput.files && fileInput.files[0]) image = await compressImageFile(fileInput.files[0]);
    else if (urlInput) image = urlInput;

    await saveMenu([...currentShop.menu, { name, price, description, image }]);
    document.getElementById("menu-item-name").value = "";
    document.getElementById("menu-item-price").value = "";
    document.getElementById("menu-item-desc").value = "";
    document.getElementById("menu-item-url").value = "";
    fileInput.value = "";
  }

  async function removeMenuItem(index) { await saveMenu(currentShop.menu.filter((_, i) => i !== index)); }

  async function saveMenu(menu) {
    const res = await fetch(`/api/shops/${currentShop.id}`, { method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ menu }) });
    if (res.ok) {
      currentShop = await res.json();
      shops = shops.map(s => s.id === currentShop.id ? currentShop : s);
      renderMenuEditor();
    }
  }

  async function scanOrder(codeOverride) {
    const code = (codeOverride || document.getElementById("scan-code").value).trim().toUpperCase();
    const eta_minutes = parseInt(document.getElementById("scan-eta").value || "5", 10);
    if (!code) return alert("Enter or scan a Ticket Code first.");
    const res = await fetch(`/api/orders/${code}/scan`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ eta_minutes, shop_id: currentShop.id }) });
    const data = await res.json();
    if (!res.ok) return alert(data.error);
    document.getElementById("scan-code").value = "";
    refreshOrders();
  }

  async function setStatus(code, status) {
    await fetch(`/api/orders/${code}/status`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ status }) });
    refreshOrders();
  }

  function formatFields(obj) { return Object.entries(obj).map(([k, v]) => `<strong>${k}:</strong> ${v}`).join(" &bull; "); }

  async function refreshOrders() {
    if (!currentShop) return;
    const res = await fetch(`/api/owner/shops/${currentShop.id}/orders`);
    if (!res.ok) return;
    const orders = await res.json();

    const pending = orders.filter(o => o.status === "PENDING_SCAN");
    document.getElementById("pending-shortcuts").innerHTML = pending.length
      ? `<p style="font-size:12px; color:#64748b; margin:0 0 6px;">Pending customer QRs (1-click scan):</p>` +
        pending.map(o => `<button class="btn-gray" style="margin:2px; font-size:12px;" onclick="scanOrder('${o.order_code}')">Scan ${o.order_code}</button>`).join("")
      : "";

    const active = orders.filter(o => o.status === "PREPARING" || o.status === "READY");
    document.getElementById("kitchen-queue").innerHTML = active.length
      ? active.map(o => `
        <div class="order-card ${o.status === 'READY' ? 'ready' : ''} ${o.priority_type === 'PRIORITY' ? 'priority' : ''}">
          <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
            <div>
              <span class="pill ${o.status === 'READY' ? 'pill-ready' : ''}">${o.status}</span>
              ${o.priority_type === "PRIORITY" ? `<span class="pill pill-priority">PRIORITY</span>` : ""}
              <strong style="margin-left:8px; font-size:16px;">Queue #${o.queue_number}</strong>
              <span style="color:#64748b; font-size:13px;">(${o.order_code} &bull; ETA ${o.eta_minutes}m)</span>
            </div>
            <div class="row-flex">
              ${o.status === "PREPARING"
                ? `<button class="btn-green" onclick="setStatus('${o.order_code}', 'READY')">Mark Ready (Notify)</button>`
                : `<button class="btn-amber" onclick="setStatus('${o.order_code}', 'CALL_AGAIN')">🔔 Call Again</button>
                   <button class="btn-primary" onclick="setStatus('${o.order_code}', 'COMPLETED')">Mark Claimed</button>`}
              <button class="btn-red" onclick="setStatus('${o.order_code}', 'NO_SHOW')">No-Show</button>
            </div>
          </div>
          <p style="margin:8px 0 4px; font-size:14px;">${formatFields(o.customer_fields)}</p>
          ${o.session_note ? `<p style="margin:0; font-size:13px; color:#b45309;"><strong>Note:</strong> ${o.session_note}</p>` : ""}
          ${o.items.length ? `<div class="kitchen-thumbs">${o.items.map(it => `<div class="kitchen-thumb"><img src="${it.image}" alt="${it.name}" /><span>${it.qty}× ${it.name}</span></div>`).join("")}</div>` : `<p style="margin:6px 0 0; font-size:13px; color:#64748b;">Express Queue Ticket</p>`}
        </div>
      `).join("")
      : `<p style="color:#64748b;">No active tickets for ${currentShop.name}.</p>`;

    document.getElementById("order-log").innerHTML = orders.map(o => `
      <tr>
        <td>${o.created_at}</td>
        <td>${o.queue_number ? "#" + o.queue_number : "-"}</td>
        <td>${o.priority_type === "PRIORITY" ? "⭐ Priority" : "Regular"}</td>
        <td><strong>${o.order_code}</strong></td>
        <td>${formatFields(o.customer_fields)}</td>
        <td>${o.items.length ? o.items.map(i => `${i.qty}× ${i.name}`).join(", ") : "Queue-Only"}${o.session_note ? " (" + o.session_note + ")" : ""}</td>
        <td>${o.status}</td>
      </tr>
    `).join("");
  }

  function toggleCamera() {
    if (scanner) { scanner.clear(); scanner = null; return; }
    scanner = new Html5QrcodeScanner("reader", { fps: 10, qrbox: 200 });
    scanner.render((decodedText) => {
      document.getElementById("scan-code").value = decodedText;
      scanOrder(decodedText);
      scanner.clear();
      scanner = null;
    });
  }

  init();
</script>
</body>
</html>
"""

ADMIN_HTML = r"""
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>PaQueue — Super Admin Command Center</title>
  <link rel="icon" type="image/svg+xml" href="{{ logo_uri }}" />
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@700&display=swap" rel="stylesheet">
  <style>
    * { box-sizing: border-box; }
    body { margin: 0; font-family: 'Plus Jakarta Sans', system-ui, sans-serif; background: #0B1120; color: #F8FAFC; padding: 20px 16px 56px; }
    .container { max-width: 1180px; margin: 0 auto; }
    .auth-box { max-width: 420px; margin: 48px auto; background: #111C33; border: 1px solid #263659; border-radius: 22px; padding: 28px; }
    h1, h2, h3 { margin-top: 0; font-family: 'Space Grotesk', system-ui, sans-serif; }
    label { display: block; font-size: 11px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.06em; color: #94a3b8; margin-bottom: 5px; }
    input, select { width: 100%; padding: 10px 12px; border-radius: 10px; border: 1.5px solid #263659; background: #182542; color: #F8FAFC; font-family: inherit; font-size: 14px; margin-bottom: 10px; }
    button, a.btn { display: inline-flex; align-items: center; justify-content: center; gap: 6px; padding: 9px 14px; border: none; border-radius: 10px; font-family: inherit; font-weight: 700; font-size: 13px; cursor: pointer; text-decoration: none; }
    .btn-emerald { background: #10B981; color: #06131f; }
    .btn-cyan { background: #38BDF8; color: #06131f; }
    .btn-slate { background: #1E293B; color: #F8FAFC; border: 1px solid #334155; }

    .topbar {
      display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px;
      background: linear-gradient(135deg, #0F172A 0%, #0d3b4c 55%, #059669 100%);
      border-radius: 20px; padding: 20px 24px; margin-bottom: 18px;
    }
    .brand { display: flex; align-items: center; gap: 12px; }
    .brand img { width: 48px; height: 48px; border-radius: 12px; }

    .kpi-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 12px; margin-bottom: 18px; }
    .kpi { background: #111C33; border: 1px solid #263659; border-radius: 16px; padding: 16px 18px; }
    .kpi-label { font-size: 11px; text-transform: uppercase; letter-spacing: 0.06em; color: #94a3b8; font-weight: 800; }
    .kpi-val { font-family: 'Space Grotesk', sans-serif; font-size: 32px; font-weight: 800; margin-top: 4px; color: #10B981; }

    .card { background: #111C33; border: 1px solid #263659; border-radius: 18px; padding: 20px; margin-bottom: 18px; }
    .shop-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(310px, 1fr)); gap: 14px; }
    .shop-tile { background: #182542; border: 1px solid #263659; border-radius: 16px; padding: 16px; display: flex; flex-direction: column; justify-content: space-between; gap: 12px; }
    .metric-row { display: flex; gap: 8px; flex-wrap: wrap; }
    .badge { font-size: 11px; font-weight: 800; padding: 4px 9px; border-radius: 999px; background: #0F172A; color: #38BDF8; border: 1px solid #263659; }
    .badge-green { color: #10B981; }
    .badge-amber { color: #fbbf24; }

    .form-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 10px; }
    table { width: 100%; border-collapse: collapse; font-size: 13px; }
    th, td { text-align: left; padding: 10px 8px; border-bottom: 1px solid #263659; }
    th { color: #94a3b8; font-size: 11px; text-transform: uppercase; }
    .hidden { display: none !important; }
  </style>
</head>
<body>

<div id="admin-auth" class="auth-box hidden">
  <div style="text-align:center; margin-bottom:18px;">
    <img src="{{ logo_uri }}" alt="PaQueue" style="width:76px; height:76px; border-radius:18px; margin-bottom:8px;" />
    <h1 style="margin:0 0 4px;">PA<span style="color:#10B981;">QUEUE</span> Admin</h1>
    <p style="margin:0; font-size:13px; color:#94a3b8;">Super Admin Portal — Manage all shops, owners, &amp; customer views.</p>
  </div>
  <label>Admin Username</label>
  <input id="adm-user" type="text" value="admin" />
  <label>Password</label>
  <input id="adm-pass" type="password" value="admin123" />
  <p id="adm-err" style="color:#f87171; font-size:13px;"></p>
  <button class="btn-emerald" style="width:100%; padding:12px;" onclick="adminLogin()">Sign In as Admin</button>
  <p style="text-align:center; font-size:12px; color:#94a3b8; margin:12px 0 0;">Default: <strong style="color:#38BDF8;">admin</strong> / <strong style="color:#10B981;">admin123</strong></p>
</div>

<div id="admin-app" class="container hidden">
  <div class="topbar">
    <div class="brand">
      <img src="{{ logo_uri }}" alt="PaQueue" />
      <div>
        <div style="font-size:11px; font-weight:800; letter-spacing:0.08em; opacity:0.85;">PAQUEUE SUPER ADMIN</div>
        <h1 style="margin:2px 0 0; font-size:24px;">Multi-Shop Command Center</h1>
      </div>
    </div>
    <div style="display:flex; gap:8px; flex-wrap:wrap;">
      <a class="btn btn-cyan" href="/" target="_blank">📱 Open Customer View</a>
      <a class="btn btn-emerald" href="/owner" target="_blank">🏪 Open Owner Console</a>
      <button class="btn-slate" onclick="adminLogout()">Sign Out</button>
    </div>
  </div>

  <!-- LIVE PLATFORM KPIs -->
  <div class="kpi-grid">
    <div class="kpi"><div class="kpi-label">Total Shops</div><div class="kpi-val" id="kpi-shops">0</div></div>
    <div class="kpi"><div class="kpi-label">Active In Queue (All Shops)</div><div class="kpi-val" id="kpi-active" style="color:#38BDF8;">0</div></div>
    <div class="kpi"><div class="kpi-label">Pending QR Scans</div><div class="kpi-val" id="kpi-pending" style="color:#fbbf24;">0</div></div>
    <div class="kpi"><div class="kpi-label">Completed Tickets</div><div class="kpi-val" id="kpi-done">0</div></div>
    <div class="kpi"><div class="kpi-label">Registered Customers</div><div class="kpi-val" id="kpi-cust" style="color:#f8fafc;">0</div></div>
  </div>

  <!-- ALL SHOPS LIVE MONITOR -->
  <div class="card">
    <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px; margin-bottom:14px;">
      <h2 style="margin:0;">All Establishments — Live Queue Monitor</h2>
      <button class="btn-emerald" onclick="document.getElementById('add-shop-drawer').classList.toggle('hidden')">+ Add New Shop &amp; Owner</button>
    </div>

    <div id="add-shop-drawer" class="hidden" style="background:#0F172A; border:1px solid #263659; border-radius:14px; padding:16px; margin-bottom:16px;">
      <h3 style="margin-bottom:10px;">Create New Shop + Shopkeeper Login</h3>
      <div class="form-grid">
        <div><label>Shop Name</label><input id="ns-name" type="text" placeholder="e.g., BDO Ortigas" /></div>
        <div><label>Category</label><input id="ns-cat" type="text" placeholder="e.g., Banking" /></div>
        <div><label>Required Fields</label><input id="ns-fields" type="text" placeholder="full_name, account_type" /></div>
        <div><label>Theme</label><select id="ns-theme"></select></div>
        <div><label>Owner Username</label><input id="ns-owner-user" type="text" placeholder="e.g., bdo_ortigas" /></div>
        <div><label>Owner Password</label><input id="ns-owner-pass" type="text" value="1234" /></div>
      </div>
      <button class="btn-emerald" onclick="createShopFromAdmin()">Create Shop</button>
    </div>

    <div id="admin-shop-grid" class="shop-grid"></div>
  </div>

  <!-- ACCOUNTS OVERVIEW -->
  <div class="card">
    <h2>Shopkeeper Accounts &amp; Customer Directory</h2>
    <div style="display:grid; grid-template-columns: 1fr 1fr; gap:18px;">
      <div>
        <h3 style="color:#38BDF8; font-size:15px;">Staff / Shop Owners</h3>
        <table><thead><tr><th>Username</th><th>Role</th><th>Assigned Shop</th></tr></thead><tbody id="staff-table"></tbody></table>
      </div>
      <div>
        <h3 style="color:#10B981; font-size:15px;">Customers</h3>
        <table><thead><tr><th>Mobile</th><th>Saved Attributes</th></tr></thead><tbody id="cust-table"></tbody></table>
      </div>
    </div>
  </div>
</div>

<script>
  let pollTimer = null;

  async function init() {
    const pRes = await fetch("/api/presets");
    const presets = await pRes.json();
    document.getElementById("ns-theme").innerHTML = Object.entries(presets.themes)
      .map(([k, t]) => `<option value="${k}">${t.icon} ${t.label}</option>`).join("");

    const meRes = await fetch("/api/staff/me");
    const me = await meRes.json();
    if (me.authenticated && me.role === "ADMIN") {
      enterAdmin();
    } else {
      document.getElementById("admin-auth").classList.remove("hidden");
    }
  }

  async function adminLogin() {
    const username = document.getElementById("adm-user").value.trim();
    const password = document.getElementById("adm-pass").value.trim();
    const res = await fetch("/api/staff/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password, required_role: "ADMIN" })
    });
    const data = await res.json();
    if (!res.ok) { document.getElementById("adm-err").textContent = data.error || "Login failed."; return; }
    enterAdmin();
  }

  async function adminLogout() {
    clearInterval(pollTimer);
    await fetch("/api/staff/logout", { method: "POST" });
    location.href = "/admin";
  }

  function enterAdmin() {
    document.getElementById("admin-auth").classList.add("hidden");
    document.getElementById("admin-app").classList.remove("hidden");
    refreshOverview();
    pollTimer = setInterval(refreshOverview, 3000);
  }

  async function refreshOverview() {
    const res = await fetch("/api/admin/overview");
    if (!res.ok) return;
    const data = await res.json();

    document.getElementById("kpi-shops").textContent = data.stats.total_shops;
    document.getElementById("kpi-active").textContent = data.stats.total_active_queue;
    document.getElementById("kpi-pending").textContent = data.stats.total_pending_qr;
    document.getElementById("kpi-done").textContent = data.stats.total_completed;
    document.getElementById("kpi-cust").textContent = data.stats.total_customers;

    const shopNameMap = {};
    data.shops.forEach(s => { shopNameMap[s.id] = s.name; });

    document.getElementById("admin-shop-grid").innerHTML = data.shops.map(s => `
      <div class="shop-tile">
        <div>
          <div style="display:flex; justify-content:space-between; align-items:start; gap:8px;">
            <div style="font-size:17px; font-weight:800;">${s.theme.icon || "🏪"} ${s.name}</div>
            <span class="badge">${s.category}</span>
          </div>
          <div style="font-size:12px; color:#94a3b8; margin:4px 0 10px;">
            Owner login: <strong style="color:#f8fafc;">${s.owners.length ? s.owners.join(", ") : "Admin only"}</strong>
          </div>
          <div class="metric-row">
            <span class="badge badge-green">In Queue: ${s.preparing_count + s.ready_count}</span>
            <span class="badge badge-amber">Pending QR: ${s.pending_count}</span>
            <span class="badge">Done: ${s.completed_count}</span>
          </div>
        </div>
        <div style="display:flex; gap:8px; flex-wrap:wrap;">
          <a class="btn btn-emerald" style="flex:1;" href="/owner?shop_id=${s.id}" target="_blank">Manage Shop</a>
          <a class="btn btn-slate" href="/display/${s.id}" target="_blank">📺 TV</a>
          <a class="btn btn-slate" href="/join/${s.id}" target="_blank">🔗 Join</a>
        </div>
      </div>
    `).join("");

    document.getElementById("staff-table").innerHTML = data.staff_accounts.map(o => `
      <tr>
        <td><strong>${o.username}</strong></td>
        <td>${o.role}</td>
        <td>${o.shop_id ? (shopNameMap[o.shop_id] || ("Shop #" + o.shop_id)) : "All Shops"}</td>
      </tr>
    `).join("");

    document.getElementById("cust-table").innerHTML = data.customers.map(c => `
      <tr>
        <td><strong>${c.mobile}</strong></td>
        <td style="color:#94a3b8;">${Object.keys(c.attributes).join(", ") || "None"}</td>
      </tr>
    `).join("");
  }

  async function createShopFromAdmin() {
    const payload = {
      name: document.getElementById("ns-name").value.trim(),
      category: document.getElementById("ns-cat").value.trim() || "General",
      required_fields: document.getElementById("ns-fields").value.split(","),
      theme_preset: document.getElementById("ns-theme").value,
      owner_username: document.getElementById("ns-owner-user").value.trim(),
      owner_password: document.getElementById("ns-owner-pass").value.trim() || "1234",
    };
    const res = await fetch("/api/admin/shops", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
    const data = await res.json();
    if (!res.ok) return alert(data.error);
    document.getElementById("ns-name").value = "";
    document.getElementById("ns-cat").value = "";
    document.getElementById("ns-fields").value = "";
    document.getElementById("ns-owner-user").value = "";
    document.getElementById("add-shop-drawer").classList.add("hidden");
    refreshOverview();
  }

  init();
</script>
</body>
</html>
"""

DISPLAY_HTML = r"""
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>PaQueue — Live Waiting Room Display</title>
  <link rel="icon" type="image/svg+xml" href="{{ logo_uri }}" />
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;700;800&family=Space+Grotesk:wght@700;800&display=swap" rel="stylesheet">
  <style>
    * { box-sizing: border-box; }
    body { margin: 0; min-height: 100vh; background: #0B1120; color: #F8FAFC; font-family: 'Plus Jakarta Sans', system-ui, sans-serif; display: flex; flex-direction: column; }
    header { display: flex; justify-content: space-between; align-items: center; padding: 18px 32px; background: #0F172A; border-bottom: 1px solid #1E293B; }
    .brand { display: flex; align-items: center; gap: 14px; }
    .brand img { width: 52px; height: 52px; border-radius: 12px; }
    .brand h1 { margin: 0; font-family: 'Space Grotesk', sans-serif; font-size: 28px; }
    .clock { font-family: 'Space Grotesk', sans-serif; font-size: 26px; color: #38BDF8; font-weight: 700; }
    main { flex: 1; display: grid; grid-template-columns: 1.25fr 1fr; gap: 24px; padding: 28px 32px; }
    @media (max-width: 820px) { main { grid-template-columns: 1fr; } }
    .panel { background: #111C33; border: 1px solid #263659; border-radius: 24px; padding: 26px; display: flex; flex-direction: column; }
    .panel-title { font-family: 'Space Grotesk', sans-serif; font-size: 18px; text-transform: uppercase; letter-spacing: 0.1em; margin: 0 0 18px; }
    .serving-title { color: #10B981; }
    .prep-title { color: #38BDF8; }
    .serving-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 16px; }
    .serving-card { background: linear-gradient(135deg, #065f46 0%, #10b981 100%); color: #06131f; border-radius: 20px; padding: 24px 18px; text-align: center; }
    .serving-num { font-family: 'Space Grotesk', sans-serif; font-size: 64px; font-weight: 800; line-height: 1; }
    .serving-name { font-size: 18px; font-weight: 800; margin-top: 8px; }
    .prep-list { display: flex; flex-direction: column; gap: 12px; }
    .prep-row { display: flex; justify-content: space-between; align-items: center; padding: 16px 20px; background: #182542; border: 1px solid #263659; border-radius: 16px; font-size: 22px; font-weight: 700; }
    .priority-tag { background: #f59e0b; color: #0f172a; font-size: 12px; font-weight: 800; padding: 4px 10px; border-radius: 999px; margin-left: 10px; }
    .empty { color: #64748b; font-size: 18px; margin-top: 20px; }
  </style>
</head>
<body>
  <header>
    <div class="brand">
      <img src="{{ logo_uri }}" alt="PaQueue" />
      <div>
        <div style="font-size:12px; font-weight:800; color:#10B981; letter-spacing:0.08em;">PAQUEUE LIVE BOARD</div>
        <h1 id="board-shop-name">Loading Shop...</h1>
      </div>
    </div>
    <div class="clock" id="board-clock">--:--</div>
  </header>

  <main>
    <section class="panel">
      <h2 class="panel-title serving-title">● Now Serving</h2>
      <div id="serving-container" class="serving-grid"></div>
    </section>
    <section class="panel">
      <h2 class="panel-title prep-title">● Preparing / Up Next</h2>
      <div id="prep-container" class="prep-list"></div>
    </section>
  </main>

  <script>
    const SHOP_ID = {{ shop_id }};
    function updateClock() { document.getElementById("board-clock").textContent = new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }); }
    async function loadShopTitle() {
      const res = await fetch("/api/shops");
      const shops = await res.json();
      const s = shops.find(x => x.id === SHOP_ID);
      if (s) document.getElementById("board-shop-name").textContent = `${s.theme.icon || "🏪"} ${s.name}`;
    }
    async function refreshBoard() {
      const res = await fetch(`/api/display/shops/${SHOP_ID}/orders`);
      const orders = await res.json();
      const ready = orders.filter(o => o.status === "READY");
      const prep = orders.filter(o => o.status === "PREPARING");

      document.getElementById("serving-container").innerHTML = ready.length
        ? ready.map(o => `<div class="serving-card"><div class="serving-num">#${o.queue_number}</div><div class="serving-name">${o.label}</div>${o.priority_type === "PRIORITY" ? `<div style="margin-top:6px; font-size:12px; font-weight:800;">★ PRIORITY LANE</div>` : ""}</div>`).join("")
        : `<p class="empty">Waiting for next called ticket...</p>`;

      document.getElementById("prep-container").innerHTML = prep.length
        ? prep.map(o => `<div class="prep-row"><div><span style="color:#38BDF8;">#${o.queue_number}</span><span style="margin-left:10px;">${o.label}</span>${o.priority_type === "PRIORITY" ? `<span class="priority-tag">PRIORITY</span>` : ""}</div><div style="font-size:15px; color:#94a3b8;">~${Math.ceil((o.remaining_seconds || 0) / 60)}m</div></div>`).join("")
        : `<p class="empty">Queue is currently clear.</p>`;
    }
    updateClock();
    setInterval(updateClock, 1000);
    loadShopTitle();
    refreshBoard();
    setInterval(refreshBoard, 2000);
  </script>
</body>
</html>
"""

init_db()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=os.environ.get("FLASK_DEBUG", "1") == "1")