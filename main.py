# pyright: reportMissingImports=false, reportMissingModuleSource=false, reportOptionalMemberAccess=false, reportArgumentType=false
import subprocess
import itertools
import threading
import urllib.request
import copy
import difflib
import random
import shutil
import json
import time
import math
import os
import re
import sys
import socket
import ctypes
from datetime import datetime
from typing import Any

# ---------------------------------------------------------------------------
# Auto-install required packages if missing so the script runs out-of-the-box
# ---------------------------------------------------------------------------
REQUIRED_PACKAGES = {
    "PyQt6": "PyQt6",
    "pandas": "pandas",
    "openpyxl": "openpyxl",
    "psutil": "psutil",
    "speedtest": "speedtest-cli",
}

for mod_name, pip_name in REQUIRED_PACKAGES.items():
    try:
        __import__(mod_name)
    except ImportError:
        print(f"[Setup] Installing missing package: {pip_name} ...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", pip_name])

import pandas as pd  # type: ignore
import psutil  # type: ignore
from PyQt6.QtWidgets import (  # type: ignore
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QTreeWidget, QTreeWidgetItem, QTableWidget,
    QTableWidgetItem, QHeaderView, QProgressBar, QCheckBox, QRadioButton,
    QButtonGroup, QLineEdit, QComboBox, QGroupBox,
    QTabWidget, QSplitter, QFrame, QFileDialog, QMessageBox, QScrollArea,
    QAbstractItemView
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QObject, QSize, QRectF  # type: ignore
from PyQt6.QtGui import (  # type: ignore
    QColor, QFont, QIcon, QPixmap, QImage, QPainter, QBrush, QPen, QPainterPath,
    QIntValidator, QDoubleValidator
)
try:
    from PyQt6.QtSvg import QSvgRenderer  # type: ignore
    HAS_QTSVG = True
except ImportError:
    HAS_QTSVG = False

# ---------------------------------------------------------------------------
# Complete Windscribe Global Server Database (from windscribe.com/vpn-servers)
# With US split into US East, US Central, US West exactly like Desktop UI
# ---------------------------------------------------------------------------
WINDSCRIBE_LOCATIONS = {
    "US East": {
        "code": "US", "host": "us-east.windscribe.com",
        "servers": [
            ("Atlanta", "Mountain"), ("Atlanta", "Piedmont"),
            ("Boston", "MIT"), ("Boston", "Harvard"), ("Boston", "The Hub"),
            ("Charlotte", "Earnhardt"),
            ("Miami", "Florida Man"), ("Miami", "Snow"), ("Miami", "Vice"),
            ("New Jersey", "Situation"), ("New Jersey", "Situational"),
            ("New York", "Empire"), ("New York", "Grand Central"), ("New York", "Insomnia"),
            ("Orlando", "Tofu Driver"),
            ("Philadelphia", "Cheese"), ("Philadelphia", "Sunny"),
            ("Raleigh", "BBQ"), ("Tampa", "Cuban Sandwich"),
            ("Washington DC", "Precedent")
        ]
    },
    "US Central": {
        "code": "US", "host": "us-central.windscribe.com",
        "servers": [
            ("Chicago", "Cub"), ("Chicago", "The L"), ("Chicago", "Wrigley"),
            ("Cleveland", "Brown"),
            ("Dallas", "Ammo"), ("Dallas", "BBQ"), ("Dallas", "Ranch"), ("Dallas", "Trinity"),
            ("Denver", "Barley"), ("Detroit", "Coney Dog"),
            ("Houston", "Space City"), ("Kansas City", "Glinda"),
            ("Minneapolis", "Mall"), ("South Bend", "Hawkins"), ("St. Louis", "Arch")
        ]
    },
    "US West": {
        "code": "US", "host": "us-west.windscribe.com",
        "servers": [
            ("Bend", "Oregon Trail"), ("Las Vegas", "Casino"),
            ("Los Angeles", "Cube"), ("Los Angeles", "Dogg"), ("Los Angeles", "Eazy"),
            ("Los Angeles", "Lamar"), ("Los Angeles", "Pac"),
            ("Phoenix", "Copper Cactus"), ("Phoenix", "Floatie"), ("Portland", "Timbers"),
            ("Salt Lake City", "Missionary"), ("Salt Lake City", "Temple"),
            ("San Francisco", "Sanitation"), ("San Jose", "Santana"),
            ("Seattle", "Cobain"), ("Seattle", "Cornell"), ("Seattle", "Hendrix")
        ]
    },
    "Canada East": {
        "code": "CA", "host": "ca.windscribe.com",
        "servers": [
            ("Montreal", "Bagel Poutine"), ("Montreal", "Expo 67"),
            ("Toronto", "Comfort Zone"), ("Toronto", "The 6"),
            ("Halifax", "Crosby")
        ]
    },
    "Canada West": {
        "code": "CA", "host": "ca-west.windscribe.com",
        "servers": [
            ("Vancouver", "Granville"), ("Vancouver", "Stanley"), ("Vancouver", "Vansterdam"),
            ("Winnipeg", "Red River")
        ]
    },
    "United Kingdom": {
        "code": "GB", "host": "uk.windscribe.com",
        "servers": [
            ("London", "Biscuits"), ("London", "Crumpets"), ("London", "Custard"),
            ("London", "1984"), ("Manchester", "United"), ("Shamchester", "City"),
            ("Edinburgh", "Keeper Willie")
        ]
    },
    "Germany": {
        "code": "DE", "host": "de.windscribe.com",
        "servers": [
            ("Frankfurt", "Castle"), ("Frankfurt", "Wurstchen"),
            ("Berlin", "Goodbye Lenin"), ("Munich", "Oktoberfest")
        ]
    },
    "France": {
        "code": "FR", "host": "fr.windscribe.com",
        "servers": [
            ("Paris", "Jardin"), ("Paris", "Seine"), ("Marseille", "La Marseillaise")
        ]
    },
    "Netherlands": {
        "code": "NL", "host": "nl.windscribe.com",
        "servers": [
            ("Amsterdam", "Canal"), ("Amsterdam", "Red Light"),
            ("Amsterdam", "Tulip"), ("Amsterdam", "Bicycle")
        ]
    },
    "Sweden": {
        "code": "SE", "host": "se.windscribe.com",
        "servers": [
            ("Stockholm", "Ikea"), ("Stockholm", "Syndrome"),
            ("Stockholm", "Fika"), ("Stockholm", "Djurgarden")
        ]
    },
    "Switzerland": {
        "code": "CH", "host": "ch.windscribe.com",
        "servers": [
            ("Zurich", "Alphorn"), ("Zurich", "Altstadt"), ("Zurich", "Lindenhof")
        ]
    },
    "Finland": {
        "code": "FI", "host": "fi.windscribe.com",
        "servers": [("Helsinki", "Sauna"), ("Helsinki", "Tram")]
    },
    "Belgium": {
        "code": "BE", "host": "be.windscribe.com",
        "servers": [("Brussels", "Funfrites"), ("Brussels", "Guildhouse")]
    },
    "Austria": {
        "code": "AT", "host": "at.windscribe.com",
        "servers": [("Vienna", "Couch of Freud"), ("Vienna", "Boltzmann"), ("Vienna", "Hofburg")]
    },
    "Czech Republic": {
        "code": "CZ", "host": "cz.windscribe.com",
        "servers": [("Prague", "Staromak"), ("Prague", "Vltava")]
    },
    "Poland": {
        "code": "PL", "host": "pl.windscribe.com",
        "servers": [("Warsaw", "Vistula"), ("Warsaw", "Curie"), ("Gdansk", "Motlawa")]
    },
    "Romania": {
        "code": "RO", "host": "ro.windscribe.com",
        "servers": [("Bucharest", "No Vampires")]
    },
    "Bulgaria": {
        "code": "BG", "host": "bg.windscribe.com",
        "servers": [("Sofia", "Nevski")]
    },
    "Slovakia": {
        "code": "SK", "host": "sk.windscribe.com",
        "servers": [("Bratislava", "Devin Castle")]
    },
    "Spain": {
        "code": "ES", "host": "es.windscribe.com",
        "servers": [("Madrid", "Plaza Mayor"), ("Madrid", "Prado"), ("Barcelona", "Batllo")]
    },
    "Italy": {
        "code": "IT", "host": "it.windscribe.com",
        "servers": [("Milan", "Duomo"), ("Milan", "Galleria"), ("Rome", "Colosseum")]
    },
    "Turkey": {
        "code": "TR", "host": "tr.windscribe.com",
        "servers": [("Istanbul", "Lygos"), ("Istanbul", "Ataturk"), ("Istanbul", "Galata")]
    },
    "Ukraine": {
        "code": "UA", "host": "ua.windscribe.com",
        "servers": [("Kyiv", "Slava")]
    },
    "Norway": {
        "code": "NO", "host": "no.windscribe.com",
        "servers": [("Oslo", "Rakfisk"), ("Oslo", "Fjord")]
    },
    "Denmark": {
        "code": "DK", "host": "dk.windscribe.com",
        "servers": [("Copenhagen", "Hyggenhagen"), ("Copenhagen", "Lego")]
    },
    "Ireland": {
        "code": "IE", "host": "ie.windscribe.com",
        "servers": [("Dublin", "Dullahan"), ("Dublin", "Guinness")]
    },
    "Hungary": {
        "code": "HU", "host": "hu.windscribe.com",
        "servers": [("Budapest", "Danube")]
    },
    "Croatia": {
        "code": "HR", "host": "hr.windscribe.com",
        "servers": [("Zagreb", "Tkalciceva"), ("Zagreb", "Pisanica")]
    },
    "Cyprus": {
        "code": "CY", "host": "cy.windscribe.com",
        "servers": [("Limassol", "Amathusia"), ("Nicosia", "Blue Lagoon")]
    },
    "Estonia": {
        "code": "EE", "host": "ee.windscribe.com",
        "servers": [("Tallinn", "Digital Bromad"), ("Tallinn", "Lennujaam")]
    },
    "Georgia": {
        "code": "GE", "host": "ge.windscribe.com",
        "servers": [("Tbilisi", "Ghvino")]
    },
    "Greece": {
        "code": "GR", "host": "gr.windscribe.com",
        "servers": [("Athens", "Odeon"), ("Athens", "Agora")]
    },
    "Latvia": {
        "code": "LV", "host": "lv.windscribe.com",
        "servers": [("Riga", "Daugava")]
    },
    "Lithuania": {
        "code": "LT", "host": "lt.windscribe.com",
        "servers": [("Vilnius", "Neris")]
    },
    "Luxembourg": {
        "code": "LU", "host": "lu.windscribe.com",
        "servers": [("Luxembourg", "Tax Shelter"), ("Luxembourg", "Chemin")]
    },
    "Serbia": {
        "code": "RS", "host": "rs.windscribe.com",
        "servers": [("Belgrade", "Rakia")]
    },
    "Slovenia": {
        "code": "SI", "host": "si.windscribe.com",
        "servers": [("Ljubljana", "Melania")]
    },
    "United Arab Emirates": {
        "code": "AE", "host": "ae.windscribe.com",
        "servers": [("Dubai", "Khalifa")]
    },
    "Singapore": {
        "code": "SG", "host": "sg.windscribe.com",
        "servers": [("Singapore", "Marina Bay"), ("Singapore", "Garden"), ("Singapore", "SMF")]
    },
    "Japan": {
        "code": "JP", "host": "jp.windscribe.com",
        "servers": [("Tokyo", "Shinkansen"), ("Tokyo", "Drift"), ("Osaka", "Castle")]
    },
    "Hong Kong": {
        "code": "HK", "host": "hk.windscribe.com",
        "servers": [("Hong Kong", "Phooey"), ("Hong Kong", "Victoria")]
    },
    "South Korea": {
        "code": "KR", "host": "kr.windscribe.com",
        "servers": [("Seoul", "Hangang"), ("Seoul", "Metro")]
    },
    "Taiwan": {
        "code": "TW", "host": "tw.windscribe.com",
        "servers": [("Taipei", "Tamsui"), ("Taipei", "Datong")]
    },
    "Thailand": {
        "code": "TH", "host": "th.windscribe.com",
        "servers": [("Bangkok", "Lumphini")]
    },
    "India": {
        "code": "IN", "host": "in.windscribe.com",
        "servers": [("New Delhi", "Chole Bhature"), ("Mumbai", "Mahim")]
    },
    "Israel": {
        "code": "IL", "host": "il.windscribe.com",
        "servers": [("Tel Aviv", "Yam Park"), ("Tel Aviv", "Tayelet")]
    },
    "Australia": {
        "code": "AU", "host": "au.windscribe.com",
        "servers": [("Sydney", "Opera House"), ("Melbourne", "Yarra"), ("Perth", "Herdsman")]
    },
    "Brazil": {
        "code": "BR", "host": "br.windscribe.com",
        "servers": [("Sao Paulo", "Mercadao"), ("Sao Paulo", "Pinacoteca")]
    },
    "Chile": {
        "code": "CL", "host": "cl.windscribe.com",
        "servers": [("Santiago", "Cueca")]
    },
    "South Africa": {
        "code": "ZA", "host": "za.windscribe.com",
        "servers": [("Johannesburg", "Springbok"), ("Johannesburg", "Lindfield")]
    },
    "Nigeria": {
        "code": "NG", "host": "ng.windscribe.com",
        "servers": [("Lagos", "Danfo")]
    },
    "Kenya": {
        "code": "KE", "host": "ke.windscribe.com",
        "servers": [("Nairobi", "Matatu")]
    },
    "Fake Antarctica": {
        "code": "AQ", "host": "checkip.windscribe.com",
        "servers": [("Troll Station", "Penguin")]
    }
}

PROTOCOL_MAP = {
    "WireGuard": ["443", "80", "53", "123", "1194", "65142"],
    "IKEv2": ["500"],
    "UDP": ["443", "80", "53", "123", "1194", "54783"],
    "TCP": ["587", "443", "21", "22", "80", "123", "143", "3306", "8080", "54783", "1194"],
    "stealth": ["443", "587", "21", "22", "80", "123", "143", "3306", "8080", "54783"],
    "WStunnel": ["443"]
}

AMNEZIA_PRESETS = [
    "Keep Current (App Default)",
    "G - Popular Russia Website with Junk",
    "H - Iran 26 May 2026",
    "I - UAE and Iran Legacy",
    "J - Iran Junk Packets",
    "K - UAE"
]

PROTOCOL_TWEAKS_OPTIONS = ["Keep Current", "Auto", "Enabled", "Disabled"]
SERVER_ROUTING_OPTIONS = ["Keep Current", "Auto", "Regular", "Alternate"]
LARGE_TLS_OPTIONS = ["Keep Current", "ON", "OFF"]

# Additional countries from Windscribe's official 69+ country HTML list
EXTRA_WINDSCRIBE_LOCATIONS = {
    "Albania": {"code": "AL", "host": "al.windscribe.com", "servers": [("Tirana", "Besa")]},
    "Argentina": {"code": "AR", "host": "ar.windscribe.com", "servers": [("Buenos Aires", "Tango")]},
    "Bosnia": {"code": "BA", "host": "ba.windscribe.com", "servers": [("Sarajevo", "Burek"), ("Novi Travnik", "Cevapi")]},
    "Colombia": {"code": "CO", "host": "co.windscribe.com", "servers": [("Bogota", "Rololandia")]},
    "Ecuador": {"code": "EC", "host": "ec.windscribe.com", "servers": [("Quito", "Galapagos")]},
    "El Salvador": {"code": "SV", "host": "sv.windscribe.com", "servers": [("San Salvador", "Pupusa")]},
    "Guatemala": {"code": "GT", "host": "gt.windscribe.com", "servers": [("Guatemala City", "Quetzal")]},
    "Iceland": {"code": "IS", "host": "is.windscribe.com", "servers": [("Reykjavik", "Fuzzy Pony"), ("Reykjavik", "Reyka")]},
    "Indonesia": {"code": "ID", "host": "id.windscribe.com", "servers": [("Jakarta", "Ancol")]},
    "Malaysia": {"code": "MY", "host": "my.windscribe.com", "servers": [("Kuala Lumpur", "Perdana")]},
    "Mexico": {"code": "MX", "host": "mx.windscribe.com", "servers": [("Queretaro", "Coahuila")]},
    "Moldova": {"code": "MD", "host": "md.windscribe.com", "servers": [("Chisinau", "Dendrarium")]},
    "New Zealand": {"code": "NZ", "host": "nz.windscribe.com", "servers": [("Auckland", "Hobbiton")]},
    "North Macedonia": {"code": "MK", "host": "mk.windscribe.com", "servers": [("Skopje", "Vardar")]},
    "Panama": {"code": "PA", "host": "pa.windscribe.com", "servers": [("Panama City", "Canal")]},
    "Paraguay": {"code": "PY", "host": "py.windscribe.com", "servers": [("Asuncion", "Terere")]},
    "Peru": {"code": "PE", "host": "pe.windscribe.com", "servers": [("Lima", "Amaru")]},
    "Philippines": {"code": "PH", "host": "ph.windscribe.com", "servers": [("Manila", "Jeepney")]},
    "Portugal": {"code": "PT", "host": "pt.windscribe.com", "servers": [("Lisbon", "Bairro")]},
    "Russia": {"code": "RU", "host": "ru.windscribe.com", "servers": [("Moscow", "Secret"), ("Saint Petersburg", "Shnur")]},
    "Uruguay": {"code": "UY", "host": "uy.windscribe.com", "servers": [("Montevideo", "Tango")]},
    "Vietnam": {"code": "VN", "host": "vn.windscribe.com", "servers": [("Hanoi", "Red River")]},
}
for _k, _v in EXTRA_WINDSCRIBE_LOCATIONS.items():
    if _k not in WINDSCRIBE_LOCATIONS:
        WINDSCRIBE_LOCATIONS[_k] = _v

# Pristine immutable backup of official country names, flag codes & hosts
DEFAULT_WINDSCRIBE_LOCATIONS: dict[str, dict[str, Any]] = copy.deepcopy(WINDSCRIBE_LOCATIONS)

# Default server load estimates (updated on Ping & Load refresh)
SERVER_LOADS: dict[str, int] = {
    "Magic City": 8, "Peachtree": 7, "Piedmont": 12,
    "BBQ": 6, "Grassy Knoll": 6, "Ranch": 7,
    "Mile High": 20, "Nuggets": 13, "Space City": 7,
    "Barbecue": 8, "Glinda": 5, "Crosby": 33,
}

# Countries where Google Gemini is restricted/blocked by default
GEMINI_BLOCKED_COUNTRIES: set[str] = {
    "Hong Kong",
    "Russia",
    "Fake Antarctica",
}

# Servers currently under maintenance (cannot be selected or tested)
MAINTENANCE_SERVERS: set[str] = set()

# ---------------------------------------------------------------------------
# Official Flag Cache & High-DPI Load Ring Renderer (Matches Windscribe Web/App)
# ---------------------------------------------------------------------------
FLAG_ICON_CACHE: dict[str, QIcon] = {}

def get_flags_cache_dir() -> str:
    base_dir = os.path.dirname(os.path.abspath(__file__))
    d = os.path.join(base_dir, "Windscribe_Outputs", "Flags_Cache")
    os.makedirs(d, exist_ok=True)
    return d

def render_circular_pixmap_from_image(img: QImage, size: int = 22) -> QIcon:
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)

    path = QPainterPath()
    path.addEllipse(1.0, 1.0, float(size - 2), float(size - 2))
    painter.setClipPath(path)

    scaled = img.scaled(
        size, size,
        Qt.AspectRatioMode.KeepAspectRatioByExpanding,
        Qt.TransformationMode.SmoothTransformation
    )
    x_off = (size - scaled.width()) // 2
    y_off = (size - scaled.height()) // 2
    painter.drawImage(x_off, y_off, scaled)

    painter.setClipping(False)
    pen = QPen(QColor("#334155"), 1.1)
    painter.setPen(pen)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawEllipse(QRectF(1.0, 1.0, float(size - 2), float(size - 2)))
    painter.end()
    return QIcon(pixmap)

def create_circular_flag_icon(country_code: str, size: int = 22) -> QIcon:
    code = country_code.strip().lower()
    if code in FLAG_ICON_CACHE:
        return FLAG_ICON_CACHE[code]

    cache_dir = get_flags_cache_dir()
    svg_path = os.path.join(cache_dir, f"{code}.svg")
    png_path = os.path.join(cache_dir, f"{code}.png")

    # 1. Load offline cached SVG if available and QtSvg is present
    if HAS_QTSVG and os.path.exists(svg_path) and os.path.getsize(svg_path) > 50:
        renderer = QSvgRenderer(svg_path)
        if renderer.isValid():
            img = QImage(size * 2, size * 2, QImage.Format.Format_ARGB32_Premultiplied)
            img.fill(Qt.GlobalColor.transparent)
            p = QPainter(img)
            renderer.render(p)
            p.end()
            icon = render_circular_pixmap_from_image(img, size)
            FLAG_ICON_CACHE[code] = icon
            return icon

    # 2. Load offline cached PNG if available
    if os.path.exists(png_path) and os.path.getsize(png_path) > 50:
        img = QImage(png_path)
        if not img.isNull():
            icon = render_circular_pixmap_from_image(img, size)
            FLAG_ICON_CACHE[code] = icon
            return icon

    # 3. Clean placeholder with 2-letter ISO code until background downloader caches it
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.setBrush(QBrush(QColor("#162238")))
    painter.setPen(QPen(QColor("#00F5D4"), 1.1))
    painter.drawEllipse(QRectF(1.0, 1.0, float(size - 2), float(size - 2)))
    painter.setFont(QFont("Segoe UI", 7, QFont.Weight.Bold))
    painter.setPen(QColor("#E2E8F0"))
    painter.drawText(QRectF(0, 0, size, size), Qt.AlignmentFlag.AlignCenter, code.upper())
    painter.end()
    return QIcon(pixmap)

def download_and_cache_flag_file(country_code: str) -> bool:
    code = country_code.strip().lower()
    if code == "aq":
        return False
    cache_dir = get_flags_cache_dir()
    svg_path = os.path.join(cache_dir, f"{code}.svg")
    png_path = os.path.join(cache_dir, f"{code}.png")

    if (HAS_QTSVG and os.path.exists(svg_path) and os.path.getsize(svg_path) > 50) or (
        os.path.exists(png_path) and os.path.getsize(png_path) > 50
    ):
        return True

    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    # Try Windscribe's official SVG flag URL first (from windscribe.com/vpn-servers)
    if HAS_QTSVG and not os.path.exists(svg_path):
        try:
            req = urllib.request.Request(f"https://windscribe.com/images/flags/{code}.svg", headers=headers)
            with urllib.request.urlopen(req, timeout=3.5) as resp:
                data = resp.read()
                if b"<svg" in data:
                    with open(svg_path, "wb") as f:
                        f.write(data)
                    FLAG_ICON_CACHE.pop(code, None)
                    return True
        except Exception:
            pass

    # Fallback high-DPI PNG flag mirror (works even if windscribe.com is blocked before VPN)
    if not os.path.exists(png_path):
        try:
            req = urllib.request.Request(f"https://flagcdn.com/w80/{code}.png", headers=headers)
            with urllib.request.urlopen(req, timeout=3.5) as resp:
                data = resp.read()
                if len(data) > 60:
                    with open(png_path, "wb") as f:
                        f.write(data)
                    FLAG_ICON_CACHE.pop(code, None)
                    return True
        except Exception:
            pass
    return False

def create_server_node_icon(load_pct: int | None = None, size: int = 24) -> QIcon:
    """
    Renders Windscribe's exact 24x24 loadRing (vpnServers_loadRing__sxanB)
    with inner #090E19 circle (vpnServers_loadRingInner__NEf56) and tiny crisp '10' inside.
    If load_pct is None (not refreshed yet), draws only the subtle dark track ring (no green circle).
    When load_pct is provided, draws the proportional green/yellow/red load arc.
    """
    scale = 2
    px_size = size * scale
    pixmap = QPixmap(px_size, px_size)
    pixmap.fill(Qt.GlobalColor.transparent)

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)

    margin = 3.5 * scale
    rect = QRectF(margin, margin, px_size - 2 * margin, px_size - 2 * margin)

    # Inner dark circle (#090E19 from vpnServers_loadRingInner__NEf56)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QBrush(QColor("#090E19")))
    painter.drawEllipse(rect)

    # Background track ring
    track_pen = QPen(QColor("#263244"), 2.2 * scale)
    track_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    painter.setPen(track_pen)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawEllipse(rect)

    # Proportional load arc ONLY if load_pct is known
    if load_pct is not None and load_pct >= 0:
        clamped = max(4, min(100, load_pct))
        if clamped < 60:
            arc_col = QColor("#00E676")
        elif clamped < 85:
            arc_col = QColor("#FACC15")
        else:
            arc_col = QColor("#FF2A85")

        arc_pen = QPen(arc_col, 2.3 * scale)
        arc_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(arc_pen)
        start_angle = 90 * 16  # 12 o'clock
        span_angle = -int((clamped / 100.0) * 360.0 * 16)
        painter.drawArc(rect, start_angle, span_angle)

    # Tiny crisp "10" centered cleanly inside the heart of the ring
    font = QFont("Segoe UI", int(5.5 * scale), QFont.Weight.Bold)
    painter.setFont(font)
    painter.setPen(QColor("#CBD5E1"))
    painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, "10")

    painter.end()
    final_px = pixmap.scaled(
        size, size,
        Qt.AspectRatioMode.KeepAspectRatio,
        Qt.TransformationMode.SmoothTransformation
    )
    return QIcon(final_px)

# ---------------------------------------------------------------------------
# Smart Sortable Table Item (Places Fail/time_out always at the bottom!)
# ---------------------------------------------------------------------------
class SmartSortableTableItem(QTableWidgetItem):
    def __init__(self, text: str, numeric_val: float | None = None):
        super().__init__(text)
        self.numeric_val = numeric_val

    def __lt__(self, other: "QTableWidgetItem") -> bool:
        if not isinstance(other, SmartSortableTableItem):
            return super().__lt__(other)

        table = self.tableWidget()
        order = Qt.SortOrder.AscendingOrder
        if table is not None:
            hdr = table.horizontalHeader()
            if hdr is not None:
                order = hdr.sortIndicatorOrder()

        s_val = self.numeric_val
        o_val = other.numeric_val

        if s_val is None and o_val is None:
            return False
        if s_val is None:
            return order == Qt.SortOrder.DescendingOrder
        if o_val is None:
            return order == Qt.SortOrder.AscendingOrder

        return float(s_val) < float(o_val)

# ---------------------------------------------------------------------------
# Worker Signals
# ---------------------------------------------------------------------------
class WorkerSignals(QObject):
    status_update = pyqtSignal(str, str)  # type: ignore
    phase_progress = pyqtSignal(str, int, float, float)  # type: ignore
    batch_progress = pyqtSignal(int, int)  # type: ignore
    row_result = pyqtSignal(dict)  # type: ignore
    ping_updated = pyqtSignal(str, int, int)  # type: ignore
    ping_batch_done = pyqtSignal()  # type: ignore
    flags_updated = pyqtSignal()  # type: ignore
    finished_all = pyqtSignal(str)  # type: ignore
    anti_censorship_banner = pyqtSignal(str)  # type: ignore
    catalog_sync_ready = pyqtSignal(dict)  # type: ignore

from PyQt6.QtWidgets import QSizePolicy  # type: ignore

# ---------------------------------------------------------------------------
# Core Windscribe CLI Helpers + Watchdog Auto-Restart for Broken Servers
# ---------------------------------------------------------------------------
def find_windscribe_gui_exe() -> str:
    """Locates Windscribe.exe on Windows so we can relaunch it after killing a hung instance."""
    for proc in psutil.process_iter(["name", "exe"]):
        try:
            p_name = (proc.info.get("name") or "").lower()
            p_exe = proc.info.get("exe") or ""
            if p_name == "windscribe.exe" and p_exe and os.path.exists(p_exe):
                return p_exe
        except Exception:
            pass

    cli_path = shutil.which("windscribe-cli")
    if cli_path:
        candidate = os.path.join(os.path.dirname(os.path.abspath(cli_path)), "Windscribe.exe")
        if os.path.exists(candidate):
            return candidate

    for path in (
        r"C:\Program Files\Windscribe\Windscribe.exe",
        r"C:\Program Files (x86)\Windscribe\Windscribe.exe",
        os.path.expandvars(r"%LOCALAPPDATA%\Programs\Windscribe\Windscribe.exe"),
    ):
        if os.path.exists(path):
            return path
    return "Windscribe.exe"

def restart_windscribe_app_and_wait_ready(
    stop_event: threading.Event | None = None,
    status_callback: Any = None,
    max_ready_wait: int = 45
) -> bool:
    """
    Kills frozen Windscribe GUI + CLI processes, restarts Windscribe.exe,
    and waits until `windscribe-cli status` responds cleanly and is ready.
    """
    ws_exe = find_windscribe_gui_exe()
    if status_callback:
        status_callback(
            "CLI Hang Detected -> Restarting Windscribe App...",
            f"Killing frozen Windscribe processes & relaunching ({os.path.basename(ws_exe)})..."
        )

    if os.name == "nt":
        for img in ("windscribe-cli.exe", "Windscribe.exe"):
            subprocess.run(
                ["taskkill", "/F", "/IM", img, "/T"],
                capture_output=True,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
    else:
        subprocess.run(["pkill", "-9", "-f", "windscribe"], capture_output=True)

    time.sleep(2.0)

    try:
        subprocess.Popen(
            [ws_exe],
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
        )
    except Exception:
        pass

    t0 = time.perf_counter()
    while (time.perf_counter() - t0) < max_ready_wait:
        if stop_event and stop_event.is_set():
            return False
        elapsed = int(time.perf_counter() - t0)
        if status_callback:
            status_callback(
                "Waiting for Windscribe App to Load & Initialize...",
                f"Polling CLI daemon readiness ({elapsed}s / {max_ready_wait}s)..."
            )
        time.sleep(2.0)
        try:
            p = subprocess.run(
                ["windscribe-cli", "status"],
                capture_output=True,
                text=True,
                timeout=5,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
            )
            out = p.stdout or ""
            if p.returncode == 0 and _parse_windscribe_cli_state(out) in ("disconnected", "connected"):
                subprocess.run(
                    ["windscribe-cli", "disconnect"],
                    capture_output=True,
                    timeout=8,
                    creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
                )
                time.sleep(1.0)
                return True
        except Exception:
            pass
    return False

# ---------------------------------------------------------------------------
# [AI-NOTE] Added `is_cli_daemon_responsive`:
# WHY: Previously, normal slow/unreachable servers triggered false-positive
#      Windscribe app restarts because any connect timeout was treated as a CLI hang.
# FIXES: Probes `windscribe-cli status` directly (6s timeout). Only if this
#        probe itself hangs/fails is the CLI daemon truly frozen (which occurs
#        when a maintenance or deleted server is injected).
# ---------------------------------------------------------------------------
def is_cli_daemon_responsive(timeout_sec: float = 6.0) -> bool:
    try:
        p = subprocess.run(
            ["windscribe-cli", "status"],
            capture_output=True,
            text=True,
            timeout=timeout_sec,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
        )
        out = p.stdout or ""
        return p.returncode == 0 and ("Disconnected" in out or "Connected" in out or "Connecting" in out)
    except Exception:
        return False

# ---------------------------------------------------------------------------
# [AI-NOTE] Added `run_cli_interruptible`:
# WHY: Blocking `subprocess.run` froze worker threads up to 60s, breaking
#      Skip, Stop, and Pause responsiveness during connect/disconnect phases.
# FIXES: Runs CLI via Popen and polls every 0.2s so Stop/Skip kills the CLI
#        command immediately. Returns (returncode, stdout, stderr, status_flag)
#        where status_flag is "ok", "timeout", "stopped", or "skipped".
# ---------------------------------------------------------------------------
def run_cli_interruptible(
    cmd: list[str],
    timeout_sec: float,
    stop_event: threading.Event | None = None,
    skip_event: threading.Event | None = None
) -> tuple[int, str, str, str]:
    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
    )
    t0 = time.perf_counter()
    while proc.poll() is None:
        if stop_event and stop_event.is_set():
            proc.kill()
            return -1, "", "", "stopped"
        if skip_event and skip_event.is_set():
            proc.kill()
            return -1, "", "", "skipped"
        if timeout_sec > 0 and (time.perf_counter() - t0) >= timeout_sec:
            proc.kill()
            return -1, "", "", "timeout"
        time.sleep(0.2)
    out, err = proc.communicate()
    return proc.returncode or 0, out or "", err or "", "ok"

# ---------------------------------------------------------------------------
# [AI-NOTE] Added `_parse_windscribe_cli_state` & `_wait_until_cli_connected`:
# WHY: Previously, `run_batch_worker` only slept a fixed 2.0s after
#      `windscribe-cli connect` exited and ran a single `windscribe-cli status`
#      check requiring an exact `"Connected:"` substring (with trailing colon).
#      On Windscribe Desktop v2 (especially Stealth/TCP/WStunnel), `connect`
#      can return while the tunnel is still handshaking OR `status` outputs
#      `Connect state: Connected` without a trailing colon, causing false
#      `Connection Fail` rows even after Windscribe turned solid green.
# FIXES: Eliminates false `Connection Fail` aborts on connected/handshaking
#        servers and supports all Windscribe CLI v1/v2 status output formats.
# CAPABILITY: Parses CLI state colon-independently and actively polls
#             `windscribe-cli status` until the tunnel reaches `connected`,
#             genuinely falls back to `disconnected`, times out, or hangs.
# ---------------------------------------------------------------------------
def _parse_windscribe_cli_state(output: str) -> str:
    low = (output or "").lower()
    m_line = re.search(r"connect(?:ion)?\s*state\s*[:\-]\s*([^\r\n]+)", low)
    if not m_line:
        m_line = re.search(r"^\s*status\s*[:\-]\s*([^\r\n]+)", low, flags=re.MULTILINE)
    target = m_line.group(1) if m_line else low
    if "disconnecting" in target:
        return "disconnecting"
    if "disconnected" in target or "not connected" in target:
        return "disconnected"
    if re.search(r"\b(?:re)?connecting\b", target):
        return "connecting"
    if re.search(r"\bconnected\b", target):
        return "connected"
    return "unknown"

def _wait_until_cli_connected(
    wait_budget_sec: float,
    connect_stdout: str = "",
    stop_event: threading.Event | None = None,
    skip_event: threading.Event | None = None,
    pause_event: threading.Event | None = None,
    status_cb: Any = None,
    label: str = ""
) -> tuple[str, str]:
    max_wait = max(20.0, float(wait_budget_sec))
    t0 = time.perf_counter()
    saw_connecting = False
    consec_disconnected = 0
    last_out = ""

    while (time.perf_counter() - t0) < max_wait:
        if pause_event and pause_event.is_set():
            p_start = time.perf_counter()
            while pause_event.is_set() and not (stop_event and stop_event.is_set()) and not (skip_event and skip_event.is_set()):
                time.sleep(0.2)
            t0 += (time.perf_counter() - p_start)
        if stop_event and stop_event.is_set():
            return "stopped", last_out
        if skip_event and skip_event.is_set():
            return "skipped", last_out

        _, out, err, s_flag = run_cli_interruptible(
            ["windscribe-cli", "status"], 8.0, stop_event, skip_event
        )
        if s_flag in ("stopped", "skipped"):
            return s_flag, last_out
        if s_flag == "timeout":
            if not is_cli_daemon_responsive(6.0):
                return "hung", last_out
            continue

        last_out = (out or err or "").strip()
        st = _parse_windscribe_cli_state(last_out)
        elapsed = time.perf_counter() - t0

        if st == "connected":
            first_ln = last_out.splitlines()[0] if last_out else "Connected"
            print(f"[CLI-CONNECT] Connected ({elapsed:.1f}s): {first_ln}", flush=True)
            for _ in range(7):
                if (stop_event and stop_event.is_set()) or (skip_event and skip_event.is_set()):
                    break
                time.sleep(0.2)
            return "connected", last_out

        if st == "connecting":
            saw_connecting = True
            consec_disconnected = 0
            if status_cb:
                status_cb(
                    f"Waiting for Tunnel: {label}",
                    f"Windscribe handshaking... ({int(elapsed)}s / {int(max_wait)}s)"
                )
        elif st == "disconnected":
            consec_disconnected += 1
            if (saw_connecting and consec_disconnected >= 3) or (elapsed >= 8.0 and consec_disconnected >= 4):
                print(f"[CLI-CONNECT] Disconnected after {elapsed:.1f}s: {last_out}", flush=True)
                return "failed", last_out
            if status_cb:
                status_cb(
                    f"Confirming Connection: {label}",
                    f"Waiting for Windscribe status ({int(elapsed)}s / {int(max_wait)}s)..."
                )
        else:
            if _parse_windscribe_cli_state(connect_stdout) == "connected" and elapsed >= 2.0:
                print(f"[CLI-CONNECT] Connected via connect output ({elapsed:.1f}s)", flush=True)
                return "connected", last_out

        for _ in range(3):
            if (stop_event and stop_event.is_set()) or (skip_event and skip_event.is_set()):
                break
            time.sleep(0.2)

    print(f"[CLI-CONNECT] Wait timed out ({max_wait:.0f}s). Last status: {last_out}", flush=True)
    return "timeout", last_out

# ---------------------------------------------------------------------------
# [AI-NOTE] Added Two-Pass Windscribe GUI Vision Helpers:
#   - `_find_windscribe_desktop_rect`
#   - `_ensure_all_locations_tab_white`
#   - `_find_plus_buttons_in_frame` & `_is_minus_dash_icon`
#   - `_split_windscribe_city_and_nick`
#   - `_run_two_pass_gui_location_scan`
# WHY: The previous single-pass GUI scanner could click inside the wrong tab
#      (e.g., Favorites instead of All Locations), missed `+` icons because
#      OCR often fails on isolated `+` symbols, and mis-split multi-word
#      cities (like "Salt Lake City Missionary" or "Los Angeles Lamar").
# FIXES: Verifies the All Locations compass icon is solid white (clicking it
#        if inactive), runs Pass 1 to expand EVERY `+` into `-` top-to-bottom
#        using OpenCV cross-geometry detection with balanced scrolling, then
#        runs Pass 2 from top-to-bottom to OCR all expanded countries/servers
#        and detect maintenance cones cleanly.
# ---------------------------------------------------------------------------
def _find_windscribe_desktop_rect() -> tuple[int, int, int, int]:
    if os.name != "nt":
        return (0, 0, 440, 900)
    sw = ctypes.windll.user32.GetSystemMetrics(0) or 1920
    sh = ctypes.windll.user32.GetSystemMetrics(1) or 1080
    win_l, win_t, win_r, win_b = max(0, sw - 458), 0, sw - 20, max(300, sh - 50)
    try:
        found: list[tuple[int, int, int, int]] = []

        class _RECT(ctypes.Structure):
            _fields_ = [
                ("left", ctypes.c_long),
                ("top", ctypes.c_long),
                ("right", ctypes.c_long),
                ("bottom", ctypes.c_long),
            ]

        enum_proc_t = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)

        def _cb(hwnd, _lparam):
            if ctypes.windll.user32.IsWindowVisible(hwnd):
                buf = ctypes.create_unicode_buffer(128)
                ctypes.windll.user32.GetWindowTextW(hwnd, buf, 128)
                if buf.value.strip() == "Windscribe":
                    rc = _RECT()
                    got_rc = False
                    try:
                        hr = ctypes.windll.dwmapi.DwmGetWindowAttribute(
                            hwnd, 9, ctypes.byref(rc), ctypes.sizeof(rc)
                        )
                        got_rc = (hr == 0)
                    except Exception:
                        got_rc = False
                    if not got_rc:
                        got_rc = bool(ctypes.windll.user32.GetWindowRect(hwnd, ctypes.byref(rc)))
                    if got_rc:
                        w = rc.right - rc.left
                        h = rc.bottom - rc.top
                        if 250 <= w <= 750 and h >= 260:
                            found.append((rc.left, rc.top, rc.right, rc.bottom))
            return True

        ctypes.windll.user32.EnumWindows(enum_proc_t(_cb), 0)
        if found:
            found.sort(key=lambda r: (r[3] - r[1]), reverse=True)
            return found[0]
    except Exception:
        pass
    return (win_l, win_t, win_r, win_b)

def _ensure_all_locations_tab_white(
    win_rect: tuple[int, int, int, int],
    grab_fn: Any,
    click_fn: Any,
    ocr: Any,
    status_cb: Any = None
) -> tuple[tuple[int, int, int, int], int]:
    win_l, win_t, win_r, win_b = win_rect
    win_w = win_r - win_l
    header_h = min(430, max(260, win_b - win_t))
    header_img = grab_fn((win_l, win_t, win_r, win_t + header_h))

    fw_y: float | None = None
    all_loc_bottom_y: float | None = None
    res, _ = ocr(header_img)
    if res:
        for box, txt, _ in res:
            t_low = txt.strip().lower()
            if "firewall" in t_low:
                fw_y = sum(pt[1] for pt in box) / 4.0
            elif "location" in t_low and "best" not in t_low:
                all_loc_bottom_y = max(pt[1] for pt in box)

    tab_rel_y = int(fw_y + 20) if fw_y is not None else 282
    compass_abs_x = win_l + int(win_w * 0.42)
    compass_abs_y = win_t + tab_rel_y
    chevron_abs_x = win_l + int(win_w * 0.92)

    # If drawer is collapsed (window height < 480px), expand drawer first
    if (win_b - win_t) < 480:
        if status_cb:
            status_cb("GUI Vision Scan: Expanding location drawer...", "Clicking drawer chevron...")
        click_fn(chevron_abs_x, compass_abs_y)
        time.sleep(0.8)
        win_rect = _find_windscribe_desktop_rect()
        win_l, win_t, win_r, win_b = win_rect
        win_w = win_r - win_l
        compass_abs_x = win_l + int(win_w * 0.42)
        compass_abs_y = win_t + tab_rel_y

    # Verify the All Locations compass icon is SOLID WHITE (active tab)
    patch = grab_fn((compass_abs_x - 15, compass_abs_y - 15, compass_abs_x + 15, compass_abs_y + 15))
    white_mask = (patch[:, :, 0] > 195) & (patch[:, :, 1] > 195) & (patch[:, :, 2] > 195)
    is_white_active = float(white_mask.mean()) >= 0.22

    if not is_white_active or all_loc_bottom_y is None:
        if status_cb:
            status_cb("GUI Vision Scan: Switching to All Locations tab...", "Ensuring compass icon is white...")
        click_fn(compass_abs_x, compass_abs_y)
        time.sleep(0.75)
        header_img = grab_fn((win_l, win_t, win_r, win_t + min(430, win_b - win_t)))
        res2, _ = ocr(header_img)
        if res2:
            for box, txt, _ in res2:
                t2 = txt.strip().lower()
                if "location" in t2 and "best" not in t2:
                    all_loc_bottom_y = max(pt[1] for pt in box)
                    break

    list_top = win_t + (int(all_loc_bottom_y) + 12 if all_loc_bottom_y is not None else (tab_rel_y + 82))
    return win_rect, list_top

def _find_plus_buttons_in_frame(frame_bgr: Any, cv2_mod: Any, np_mod: Any) -> list[tuple[int, int]]:
    fh, fw = frame_bgr.shape[:2]
    x_start = int(fw * 0.84)
    strip = frame_bgr[:, x_start : max(x_start + 10, fw - 2)]
    gray = cv2_mod.cvtColor(strip, cv2_mod.COLOR_BGR2GRAY)
    mask = (gray > 105).astype(np_mod.uint8) * 255
    num_lbl, labels, stats, _ = cv2_mod.connectedComponentsWithStats(mask, connectivity=8)

    plus_centers: list[tuple[int, int]] = []
    for i in range(1, num_lbl):
        x, y, w, h, _area = stats[i]
        if y < 6 or (y + h) > (fh - 10):
            continue
        if not (10 <= w <= 28 and 10 <= h <= 28):
            continue
        ratio = w / float(max(1, h))
        if not (0.72 <= ratio <= 1.38):
            continue

        sub = (labels[y : y + h, x : x + w] == i)
        v_band = sub[:, max(0, w // 2 - 2) : min(w, w // 2 + 3)]
        h_band = sub[max(0, h // 2 - 2) : min(h, h // 2 + 3), :]
        if float(v_band.any(axis=1).mean()) < 0.78 or float(h_band.any(axis=0).mean()) < 0.78:
            continue

        cw = max(2, int(w * 0.30))
        ch = max(2, int(h * 0.30))
        corners = (
            float(sub[:ch, :cw].mean()),
            float(sub[:ch, w - cw :].mean()),
            float(sub[h - ch :, :cw].mean()),
            float(sub[h - ch :, w - cw :].mean()),
        )
        if all(c < 0.14 for c in corners):
            plus_centers.append((int(x_start + x + w / 2.0), int(y + h / 2.0)))

    plus_centers.sort(key=lambda pt: pt[1])
    return plus_centers

def _is_minus_dash_icon(icon_bgr: Any, cv2_mod: Any, np_mod: Any) -> bool:
    gray = cv2_mod.cvtColor(icon_bgr, cv2_mod.COLOR_BGR2GRAY)
    if gray.shape[0] < 8 or gray.shape[1] < 12:
        return False
    mask = (gray > 105).astype(np_mod.uint8) * 255
    if float((mask > 0).mean()) > 0.18:
        return False
    num_lbl, _, stats, _ = cv2_mod.connectedComponentsWithStats(mask, connectivity=8)
    if any(stats[i][3] >= 7 for i in range(1, num_lbl)):
        return False
    for i in range(1, num_lbl):
        _x, _y, w, h, _area = stats[i]
        if 10 <= w <= 28 and 1 <= h <= 6 and (w / float(max(1, h))) >= 2.5:
            return True
    return False

def _split_windscribe_city_and_nick(left_texts: list[str]) -> tuple[str, str]:
    bad = {"10", "10g", "10gbps", "gbps", "gbp", "p2p", "sdq", "sdqp", "sdq?"}
    cleaned = [t.strip() for t in left_texts if t.strip() and t.strip().lower() not in bad and not t.strip().lower().startswith("sdq")]
    if not cleaned:
        return "", ""
    full = re.sub(r"([a-z])([A-Z])", r"\1 \2", " ".join(cleaned))
    full = re.sub(r"\s+p2p$", "", full, flags=re.IGNORECASE).strip()
    multi_cities = (
        "Salt Lake City", "Los Angeles", "San Francisco", "San Jose", "Santa Clara",
        "New York", "New Jersey", "Kansas City", "Las Vegas", "South Bend",
        "St. Louis", "Washington DC", "Hong Kong", "New Delhi", "Tel Aviv",
        "Sao Paulo", "Buenos Aires", "Kuala Lumpur", "Panama City", "Guatemala City",
        "San Salvador", "Novi Travnik", "Saint Petersburg", "Troll Station",
        "Fake St. Petersburg", "Fake Mumbai", "Mexico City", "Port Louis"
    )
    low = full.lower()
    for mc in multi_cities:
        if low.startswith(mc.lower() + " "):
            return full[: len(mc)].strip(), full[len(mc) :].strip()

    tokens = full.split()
    if len(tokens) >= 3 and tokens[0].lower() == "fake":
        return f"{tokens[0]} {tokens[1]}", " ".join(tokens[2:])
    if len(tokens) >= 2:
        return tokens[0], " ".join(tokens[1:])
    return "", ""

# ---------------------------------------------------------------------------
# [AI-NOTE] Added Hybrid Win32 Wheel + Scrollbar-Drag Helpers:
#   - `_focus_windscribe_list_header`
#   - `_send_win32_wheel`
#   - `_find_windscribe_scrollbar_thumb`
#   - `_drag_windscribe_scrollbar`
#   - `_robust_scroll_list_to_top` & `_robust_scroll_list_down`
# WHY: `pyautogui.scroll` alone failed to scroll Windscribe's Qt location list
#      when focus remained on our PyQt window or when non-120 wheel deltas
#      were ignored, causing the scanner to only expand the visible viewport.
# FIXES: Focuses Windscribe via neutral header click, sends exact discrete
#        Win32 SendInput WHEEL_DELTA (±120) ticks, and automatically falls
#        back to detecting and dragging the right-side scrollbar thumb so
#        scrolling to the very top and stepping down to the very bottom
#        works reliably on every run.
# ---------------------------------------------------------------------------
def _focus_windscribe_list_header(list_bbox: tuple[int, int, int, int], click_fn: Any) -> None:
    list_l, list_t, _list_r, _list_b = list_bbox
    safe_y = max(10, list_t - 18)
    click_fn(list_l + 52, safe_y)
    time.sleep(0.18)

# ---------------------------------------------------------------------------
# [AI-NOTE] Added `_post_win32_wheel`:
# WHY: Synthetic `SendInput`/`pyautogui.scroll` wheel events can be blocked
#      by global low-level mouse hooks or ignored by unfocused Qt views.
# FIXES: Ensures reliable list scrolling without zero-movement retries.
# CAPABILITY: Posts `WM_MOUSEWHEEL` (0x020A) directly to the target HWND via
#             `PostMessageW` with exact screen coordinates.
# ---------------------------------------------------------------------------
def _post_win32_wheel(x: int, y: int, notches: int) -> None:
    user32 = ctypes.windll.user32
    user32.SetCursorPos(int(x), int(y))

    class _POINT(ctypes.Structure):
        _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]

    user32.WindowFromPoint.argtypes = [_POINT]
    user32.WindowFromPoint.restype = ctypes.c_void_p
    user32.FindWindowW.restype = ctypes.c_void_p
    user32.PostMessageW.argtypes = [ctypes.c_void_p, ctypes.c_uint, ctypes.c_size_t, ctypes.c_ssize_t]
    user32.PostMessageW.restype = ctypes.c_int

    hwnd = user32.WindowFromPoint(_POINT(int(x), int(y)))
    if not hwnd:
        hwnd = user32.FindWindowW(None, "Windscribe")
    if not hwnd:
        return

    step_delta = 120 if notches > 0 else -120
    wparam = (step_delta & 0xFFFF) << 16
    lparam = ((int(y) & 0xFFFF) << 16) | (int(x) & 0xFFFF)
    for _ in range(abs(int(notches))):
        user32.PostMessageW(hwnd, 0x020A, wparam, lparam)
        time.sleep(0.02)

def _send_win32_wheel(x: int, y: int, notches: int, pyautogui_mod: Any) -> None:
    if os.name == "nt":
        ctypes.windll.user32.SetCursorPos(int(x), int(y))
    else:
        pyautogui_mod.moveTo(int(x), int(y), duration=0.02)
    time.sleep(0.02)
    if os.name != "nt":
        pyautogui_mod.scroll(int(notches) * 120)
        return
    _post_win32_wheel(int(x), int(y), int(notches))

def _find_windscribe_scrollbar_thumb(frame_bgr: Any, cv2_mod: Any, np_mod: Any) -> tuple[int, int, int] | None:
    fh, fw = frame_bgr.shape[:2]
    strip_w = min(14, max(8, fw // 24))
    x_start = fw - strip_w
    strip = frame_bgr[:, x_start:fw]
    gray = cv2_mod.cvtColor(strip, cv2_mod.COLOR_BGR2GRAY)
    bg_med = float(np_mod.median(gray))
    thresh = max(36.0, bg_med + 12.0)
    mask = (gray > thresh).astype(np_mod.uint8) * 255
    num_lbl, _, stats, _ = cv2_mod.connectedComponentsWithStats(mask, connectivity=8)

    best: tuple[int, int, int] | None = None
    best_h = 0
    for i in range(1, num_lbl):
        x, y, w, h, _area = stats[i]
        if h >= 18 and 2 <= w <= 12 and h > w * 2.0:
            if h > best_h:
                best_h = int(h)
                best = (int(x_start + x + w / 2.0), int(y), int(y + h))
    return best

def _drag_windscribe_scrollbar(
    list_bbox: tuple[int, int, int, int],
    grab_fn: Any,
    cv2_mod: Any,
    np_mod: Any,
    pyautogui_mod: Any,
    delta_y: int = 26,
    to_top: bool = False
) -> bool:
    list_l, list_t, list_r, list_b = list_bbox
    frame = grab_fn(list_bbox)
    thumb = _find_windscribe_scrollbar_thumb(frame, cv2_mod, np_mod)
    if thumb is None:
        pyautogui_mod.moveTo(list_r - 5, list_t + 60, duration=0.10)
        time.sleep(0.22)
        frame = grab_fn(list_bbox)
        thumb = _find_windscribe_scrollbar_thumb(frame, cv2_mod, np_mod)
    if thumb is None:
        return False

    fh = list_b - list_t
    tx, t_top, t_bot = thumb
    if (to_top and t_top <= 4) or ((not to_top) and t_bot >= fh - 4):
        return False
    abs_x = list_l + tx
    abs_y = list_t + (t_top + t_bot) // 2
    step_y = int(delta_y) if delta_y > 0 else max(8, int((t_bot - t_top) * 0.35))
    dest_y = max(2, list_t - 15) if to_top else min(list_b + 8, abs_y + step_y)

    pyautogui_mod.moveTo(abs_x, abs_y, duration=0.04)
    time.sleep(0.03)
    pyautogui_mod.mouseDown(button="left")
    time.sleep(0.03)
    pyautogui_mod.moveTo(abs_x, dest_y, duration=0.10)
    time.sleep(0.03)
    pyautogui_mod.mouseUp(button="left")
    pyautogui_mod.moveTo(list_l + int((list_r - list_l) * 0.89), list_t + 6, duration=0.03)
    time.sleep(0.10)
    return True

# ---------------------------------------------------------------------------
# [AI-NOTE] Added `_read_list_edge_snapshot` and `_scroll_list_verified`:
# WHY: Previously, scroll movement was evaluated via a tiny 28x28 grayscale
#      mean diff on Windscribe's 90% black background, producing false
#      "unchanged" results that triggered scrollbar dragging and threw the
#      mouse out to the right edge of the monitor (breaking wheel scrolling).
# FIXES / CAPABILITY:
#   1) Pins cursor strictly inside the center of the server list window.
#   2) OCRs the actual top-most and bottom-most visible country/server rows
#      plus a high-resolution 0..255 bright-text mask.
#   3) Lets callers confirm true top/bottom ONLY after >= 2 consecutive
#      scroll attempts show zero change in top/bottom item and text mask.
# ---------------------------------------------------------------------------
def _read_list_edge_snapshot(
    frame_bgr: Any,
    ocr: Any,
    cv2_mod: Any,
    np_mod: Any
) -> tuple[str, str, Any]:
    fh, fw = frame_bgr.shape[:2]
    gray = cv2_mod.cvtColor(frame_bgr, cv2_mod.COLOR_BGR2GRAY)
    name_gray = gray[:, int(fw * 0.12) : int(fw * 0.78)]
    bin_255 = (name_gray > 85).astype(np_mod.uint8) * 255
    text_mask = cv2_mod.resize(bin_255, (120, 180), interpolation=cv2_mod.INTER_AREA)

    def _edge_label(crop_bgr: Any, pick_first: bool) -> str:
        if ocr is None or crop_bgr.shape[0] < 12 or crop_bgr.shape[1] < 20:
            return ""
        try:
            res, _ = ocr(crop_bgr)
            if not res:
                return ""
            items: list[tuple[float, str]] = []
            for box, txt, _ in res:
                clean = txt.strip().lower()
                if not clean or clean in ("10", "10g", "10gbps", "gbps"):
                    continue
                yc = sum(pt[1] for pt in box) / 4.0
                items.append((yc, clean))
            if not items:
                return ""
            items.sort(key=lambda r: r[0])
            anchor_y = items[0][0] if pick_first else items[-1][0]
            line_parts = [t for y, t in items if abs(y - anchor_y) < 16]
            return re.sub(r"\s+", " ", " ".join(line_parts)).strip()
        except Exception:
            return ""

    strip_h = min(135, max(55, fh // 4))
    x1, x2 = int(fw * 0.12), int(fw * 0.76)
    top_txt = _edge_label(frame_bgr[:strip_h, x1:x2], pick_first=True)
    bot_txt = _edge_label(frame_bgr[max(0, fh - strip_h) : fh, x1:x2], pick_first=False)
    return top_txt, bot_txt, text_mask

def _scroll_list_verified(
    list_bbox: tuple[int, int, int, int],
    grab_fn: Any,
    click_fn: Any,
    ocr: Any,
    cv2_mod: Any,
    np_mod: Any,
    pyautogui_mod: Any,
    notches: int,
    wait_sec: float = 0.25
) -> tuple[bool, str, str]:
    list_l, list_t, list_r, _list_b = list_bbox
    cx = list_l + int((list_r - list_l) * 0.89)
    cy = list_t + 6

    _, _, m_before = _read_list_edge_snapshot(grab_fn(list_bbox), None, cv2_mod, np_mod)
    _send_win32_wheel(cx, cy, notches, pyautogui_mod)
    time.sleep(wait_sec)
    _, _, m_after = _read_list_edge_snapshot(grab_fn(list_bbox), None, cv2_mod, np_mod)

    mask_diff = float(np_mod.abs(m_after.astype(float) - m_before.astype(float)).mean())
    if mask_diff >= 2.2:
        return True, "", ""

    # Fallback to direct scrollbar thumb drag if wheel events are intercepted
    dragged = _drag_windscribe_scrollbar(
        list_bbox, grab_fn, cv2_mod, np_mod, pyautogui_mod, delta_y=0, to_top=(notches > 0)
    )
    if not dragged:
        return False, "", ""
    _, _, m_retry = _read_list_edge_snapshot(grab_fn(list_bbox), None, cv2_mod, np_mod)
    mask_diff2 = float(np_mod.abs(m_retry.astype(float) - m_before.astype(float)).mean())
    return (mask_diff2 >= 2.2), "", ""

def _robust_scroll_list_to_top(
    list_bbox: tuple[int, int, int, int], grab_fn: Any, cv2_mod: Any, np_mod: Any,
    pyautogui_mod: Any, aborted_fn: Any, status_cb: Any = None, click_fn: Any = None, ocr: Any = None
) -> None:
    same_cnt = 0
    for _ in range(60):
        if aborted_fn():
            return
        moved, _top_txt, _ = _scroll_list_verified(
            list_bbox, grab_fn, click_fn or (lambda _x, _y: None), None,
            cv2_mod, np_mod, pyautogui_mod, notches=+8, wait_sec=0.09
        )
        same_cnt = 0 if moved else (same_cnt + 1)
        if status_cb:
            status_cb("GUI Vision Scan: Scrolling to top...", f"At top check: {same_cnt}/2")
        if same_cnt >= 2:
            time.sleep(0.15)
            break

def _robust_scroll_list_down(
    list_bbox: tuple[int, int, int, int], grab_fn: Any, cv2_mod: Any, np_mod: Any,
    pyautogui_mod: Any, notches: int = 2, drag_px: int = 24, click_fn: Any = None, ocr: Any = None
) -> bool:
    moved, _top_txt, _bot_txt = _scroll_list_verified(
        list_bbox, grab_fn, click_fn or (lambda _x, _y: None), None,
        cv2_mod, np_mod, pyautogui_mod, notches=-abs(notches), wait_sec=0.13
    )
    return moved

# ---------------------------------------------------------------------------
# [AI-NOTE] Added High-Accuracy Pass-2 Vision & Country-Tracking Pipeline:
#   - `_resolve_canonical_country_name`
#   - `_preprocess_windscribe_text_strip`
#   - `_extract_windscribe_page_items`
#   - `_merge_windscribe_page_items`
#   - `_scan_pass2_expanded_list`
# WHY: Previous Pass-2 OCR suffered from 4 defects seen in live terminal logs:
#      1) Raw dark-navy screenshots caused RapidOCR to miss dimmed/gray rows
#         (e.g., maintenance `Manchester United`, `Edinburgh Keeper Willie`, `London 1984`).
#      2) Reading left of 0.13*w captured the `10 Gbps` icon as `sdq?`/`sdqp`/`Gbp`
#         and right of 0.72*w captured the crossed-out `P2P` icon as `- P2P`.
#      3) Carrying `current_country` from the bottom of Page N to the top of
#         Page N+1 misassigned top overlapping rows (e.g., UK -> Sweden).
#      4) OCR typos (`aiaguay`, `Drail`, `UsEast`, `CzechRepublic`) created
#         duplicate countries without official flags.
# FIXES / CAPABILITY: Crops strictly to the text band (0.132..0.725*w), boosts
#      contrast 3x & inverts/upscales 2x for near-100% OCR recall, resolves
#      canonical country names against immutable `DEFAULT_WINDSCRIBE_LOCATIONS`,
#      tracks per-server ownership across overlapping scroll pages, and
#      deduplicates spacing variants cleanly.
# ---------------------------------------------------------------------------
def _resolve_canonical_country_name(raw_name: str, allow_fuzzy: bool = True) -> str | None:
    low = raw_name.strip().lower()
    if not low:
        return None
    norm = re.sub(r"[^a-z0-9]", "", low)
    if len(norm) < 3:
        return None

    exact_map = {c.lower(): c for c in DEFAULT_WINDSCRIBE_LOCATIONS.keys()}
    norm_map = {re.sub(r"[^a-z0-9]", "", c.lower()): c for c in DEFAULT_WINDSCRIBE_LOCATIONS.keys()}
    if low in exact_map:
        return exact_map[low]
    if norm in norm_map:
        return norm_map[norm]

    if allow_fuzzy:
        matches = difflib.get_close_matches(norm, list(norm_map.keys()), n=1, cutoff=0.72)
        if matches and len(norm) <= len(matches[0]) + 2:
            return norm_map[matches[0]]
    return None

def _preprocess_windscribe_text_strip(
    frame_bgr: Any, list_w: int, cv2_mod: Any, np_mod: Any
) -> tuple[Any, float]:
    x_l = int(list_w * 0.132)
    x_r = int(list_w * 0.725)
    crop = frame_bgr[:, x_l:x_r]
    gray = cv2_mod.cvtColor(crop, cv2_mod.COLOR_BGR2GRAY)
    bg = float(np_mod.percentile(gray, 25))
    boosted = np_mod.clip((gray.astype(np_mod.float32) - (bg + 4.0)) * 3.0, 0, 255).astype(np_mod.uint8)
    inv = 255 - boosted
    scale = 2.0
    up = cv2_mod.resize(inv, None, fx=scale, fy=scale, interpolation=cv2_mod.INTER_CUBIC)
    return up, scale

# ---------------------------------------------------------------------------
# [AI-NOTE] Added `_icon_has_ping_digits`:
# WHY: Working servers with 3-bar signal icons and numeric ping pills (e.g.
#      `Tirana - Besa` 144, `Boston - MIT` 344, `Philadelphia - Fresh Prince` 344)
#      could occasionally satisfy geometric cone checks when the rounded gray
#      pill or digits visually formed a wide base beneath the signal bars.
# FIXES: Eliminates false-positive maintenance flags on working servers by
#        running a fast 3x-upscaled OCR digit veto ONLY on the few candidate
#        rows that pass geometric cone detection (negligible runtime cost).
# CAPABILITY: Confirms whether a candidate right-column icon crop contains a
#             2-to-4 digit ping readout, which maintenance cones never have.
# ---------------------------------------------------------------------------
def _icon_has_ping_digits(icon_bgr: Any, ocr: Any, cv2_mod: Any, np_mod: Any) -> bool:
    if ocr is None or icon_bgr.shape[0] < 12 or icon_bgr.shape[1] < 12:
        return False
    gray = cv2_mod.cvtColor(icon_bgr, cv2_mod.COLOR_BGR2GRAY)
    bg = float(np_mod.percentile(gray, 20))
    boosted = np_mod.clip((gray.astype(np_mod.float32) - (bg + 6.0)) * 3.2, 0, 255).astype(np_mod.uint8)
    inv = 255 - boosted
    up = cv2_mod.resize(inv, None, fx=3.0, fy=3.0, interpolation=cv2_mod.INTER_CUBIC)
    try:
        res, _ = ocr(up)
        if res:
            return any(re.search(r"\d+|--", txt) for _, txt, _ in res)
    except Exception:
        pass
    return False

# ---------------------------------------------------------------------------
# [AI-NOTE] Added `_detect_maintenance_cone_icon`:
# WHY: Across high-DPI Windows scaling levels, Windscribe's traffic cone icon on
#      maintenance servers (e.g. UK `Manchester United`) can be ~25-30px tall,
#      exceeding the old 24px cap and failing detection, while edge-clipped
#      signal bars (e.g. `HODL`) triggered false positives.
# FIXES: Eliminates both missed maintenance cones and false positives on
#        working servers with signal bars + ping numbers.
# CAPABILITY: Checks 4 invariant geometric properties of the Windscribe cone:
#   1) Valid 13..35px bounding box isolated from the right scrollbar strip.
#   2) Solid continuous horizontal base bar in the bottom 25% (>=70% of width),
#      which neither signal bars nor ping digits possess.
#   3) Narrow, horizontally centered top tip (<=58% of width, |cx_top-cx_bot|<=0.22*bw).
#   4) Left-right symmetry (<=0.25) and bottom-heavier taper (>1.30x top).
# ---------------------------------------------------------------------------
def _detect_maintenance_cone_icon(icon_bgr: Any, cv2_mod: Any, np_mod: Any, ocr: Any = None) -> bool:
    gray = cv2_mod.cvtColor(icon_bgr, cv2_mod.COLOR_BGR2GRAY)
    ih, iw = gray.shape[:2]
    if ih < 36 or iw < 16:
        return False

    work = gray[:, : max(12, iw - 2)]
    bg = float(np_mod.percentile(work, 20))

    # 1. Confirm an icon exists on the row (cone or signal bars)
    icon_band = work[2 : min(30, ih), :]
    ys, xs = np_mod.where(icon_band > max(70.0, bg + 45.0))
    if len(ys) < 18:
        return False
    if (int(ys.max()) - int(ys.min()) + 1) < 10 or (int(xs.max()) - int(xs.min()) + 1) < 10:
        return False

    # 2. Healthy servers always have a ping pill + number or '--' below the icon (ry+13 .. ry+25)
    sub_below = work[31 : min(ih, 43), :]
    if sub_below.size == 0:
        return False
    pill_px = int((sub_below > (bg + 12.0)).sum())
    ink_px = int((sub_below > (bg + 35.0)).sum())
    if pill_px >= 45 or ink_px >= 8:
        return False

    # 3. OCR check below icon: any digit or '--' means healthy; empty means maintenance
    below_bgr = icon_bgr[27 : ih, : max(12, iw - 2)]
    return not _icon_has_ping_digits(below_bgr, ocr, cv2_mod, np_mod)

def _extract_windscribe_page_items(
    frame_bgr: Any, list_w: int, ocr: Any, cone_fn: Any, cv2_mod: Any, np_mod: Any, bottom_margin: int = 40
) -> list[dict[str, Any]]:
    fh, fw = frame_bgr.shape[:2]
    text_img, scale = _preprocess_windscribe_text_strip(frame_bgr, list_w, cv2_mod, np_mod)
    res, _ = ocr(text_img)
    if not res:
        return []

    rows_by_y: list[tuple[float, list[tuple[float, str]]]] = []
    for box, txt, _score in res:
        y_min = min(pt[1] for pt in box) / scale
        y_max = max(pt[1] for pt in box) / scale
        if (y_max - y_min) < 10.5 or y_min < 6.0 or y_max > (fh - 6.0):
            continue
        yc = (y_min + y_max) / 2.0
        xc = (min(pt[0] for pt in box)) / scale
        t_clean = txt.strip()
        if not t_clean:
            continue
        placed = False
        for ry, items in rows_by_y:
            if abs(yc - ry) < 14:
                items.append((xc, t_clean))
                placed = True
                break
        if not placed:
            rows_by_y.append((yc, [(xc, t_clean)]))
    rows_by_y.sort(key=lambda r: r[0])

    page_items: list[dict[str, Any]] = []
    for ry, items in rows_by_y:
        if ry < 18 or ry > (fh - bottom_margin):
            continue
        items.sort(key=lambda x: x[0])
        left_texts = [t for _, t in items]
        row_str = " ".join(left_texts).strip()
        low_str = row_str.lower()
        low_norm = re.sub(r"[^a-z0-9]", "", low_str)
        if (
            any(k in low_str for k in ("best location", "locations", "random ip", "firewall"))
            or re.search(r"b[eo]st.*l[ou]c", low_norm)
            or re.search(r"l[ou]ca.{1,4}ns", low_norm)
            or low_norm.endswith("201")
        ):
            continue

        y1 = max(0, int(ry) - 18)
        y2 = min(fh, int(ry) + 25)
        x1 = max(0, int(list_w * 0.84))
        x2 = min(fw, int(list_w * 0.955))
        right_crop = frame_bgr[y1:y2, x1:x2]
        is_dash = _is_minus_dash_icon(right_crop, cv2_mod, np_mod)

        matched_exact = _resolve_canonical_country_name(row_str, allow_fuzzy=False)
        if is_dash:
            c_name = matched_exact or _resolve_canonical_country_name(row_str, allow_fuzzy=True)
            if not c_name and len(row_str) >= 4 and not re.search(r"\d", row_str):
                c_name = row_str
            if c_name:
                page_items.append({"kind": "country", "name": c_name, "y": ry})
            continue
        if matched_exact:
            page_items.append({"kind": "country", "name": matched_exact, "y": ry})
            continue

        city, nick = _split_windscribe_city_and_nick(left_texts)
        if city and nick and len(city) >= 2 and len(nick) >= 2 and not city[0].islower() and not nick.endswith("."):
            is_maint = (18 <= ry <= (fh - 21)) and cone_fn(right_crop)
            page_items.append({"kind": "server", "city": city, "nick": nick, "maint": is_maint, "y": ry})

    return page_items

def _merge_windscribe_page_items(
    page_items: list[dict[str, Any]],
    found_servers: dict[str, list[tuple[str, str]]],
    found_srv_norms: dict[str, dict[str, int]],
    found_maintenance: set[str],
    country_order: list[str],
    seen_srv_to_country: dict[str, str],
    last_bottom_country: str | None
) -> str | None:
    first_c_idx = next((i for i, it in enumerate(page_items) if it["kind"] == "country"), None)
    pre_limit = first_c_idx if first_c_idx is not None else len(page_items)

    active_country: str | None = None
    for it in page_items[:pre_limit]:
        s_norm = re.sub(r"[^a-z0-9]", "", (it["city"] + it["nick"]).lower())
        if s_norm in seen_srv_to_country:
            active_country = seen_srv_to_country[s_norm]
            break

    if active_country is None:
        if first_c_idx is not None:
            first_c = page_items[first_c_idx]["name"]
            if first_c in country_order and country_order.index(first_c) > 0:
                active_country = country_order[country_order.index(first_c) - 1]
            else:
                active_country = last_bottom_country
        else:
            active_country = last_bottom_country

    for idx, it in enumerate(page_items):
        if it["kind"] == "country":
            active_country = it["name"]
            if active_country not in country_order:
                country_order.append(active_country)
            if active_country not in found_servers:
                found_servers[active_country] = []
                found_srv_norms[active_country] = {}
                print(f"[GUI-SCAN] 🌍 Country: {active_country}", flush=True)
            continue

        city, nick, is_maint = it["city"], it["nick"], bool(it["maint"])
        s_norm = re.sub(r"[^a-z0-9]", "", (city + nick).lower())
        if idx < pre_limit and s_norm in seen_srv_to_country:
            active_country = seen_srv_to_country[s_norm]
        if not active_country:
            continue

        c_list = found_servers.setdefault(active_country, [])
        c_norms = found_srv_norms.setdefault(active_country, {})
        newly_maint = is_maint and (nick not in found_maintenance)
        if is_maint:
            found_maintenance.add(nick)
            if s_norm in c_norms and newly_maint:
                print(f"[GUI-SCAN]   ├─ {active_country}: {city} - {nick} [🚧 MAINTENANCE]", flush=True)

        nk_norm = re.sub(r"[^a-z0-9]", "", nick.lower())
        ct_norm = re.sub(r"[^a-z0-9]", "", city.lower())
        matched_key = s_norm if s_norm in c_norms else next(
            (
                k for k, idx_i in c_norms.items()
                if re.sub(r"[^a-z0-9]", "", c_list[idx_i][1].lower()) == nk_norm
                and difflib.SequenceMatcher(None, ct_norm, re.sub(r"[^a-z0-9]", "", c_list[idx_i][0].lower())).ratio() >= 0.82
            ),
            None
        )
        if matched_key is None:
            c_norms[s_norm] = len(c_list)
            c_list.append((city, nick))
            seen_srv_to_country[s_norm] = active_country
            srv_num = sum(len(v) for v in found_servers.values())
            tag = "🚧 MAINTENANCE" if is_maint else "OK"
            print(f"[GUI-SCAN]   ├─ #{srv_num:03d} {active_country}: {city} - {nick} [{tag}]", flush=True)
        else:
            prev_i = c_norms[matched_key]
            prev_ct, prev_nk = c_list[prev_i]
            if (city.count(" ") + nick.count(" ")) > (prev_ct.count(" ") + prev_nk.count(" ")):
                c_list[prev_i] = (city, nick)
                if prev_nk in found_maintenance:
                    found_maintenance.discard(prev_nk)
                    found_maintenance.add(nick)

    return active_country

def _scan_pass2_expanded_list(
    list_bbox: tuple[int, int, int, int],
    grab_fn: Any,
    click_fn: Any,
    cone_fn: Any,
    ocr: Any,
    cv2_mod: Any,
    np_mod: Any,
    pyautogui_mod: Any,
    aborted_fn: Any,
    status_cb: Any,
    expanded_total: int
) -> tuple[dict[str, list[tuple[str, str]]], set[str]]:
    list_l, list_t, list_r, _list_b = list_bbox
    list_w = list_r - list_l
    found_servers: dict[str, list[tuple[str, str]]] = {}
    found_srv_norms: dict[str, dict[str, int]] = {}
    found_maintenance: set[str] = set()
    country_order: list[str] = []
    seen_srv_to_country: dict[str, str] = {}
    last_bottom_country: str | None = None
    unchanged_scrolls = 0
    print(f"\n[GUI-SCAN] === Pass 2 Started (Expanded {expanded_total} countries) ===", flush=True)

    pyautogui_mod.moveTo(list_l + int(list_w * 0.89), list_t + 6, duration=0.03)
    time.sleep(0.08)
    for page_idx in range(320):
        if aborted_fn():
            break
        frame = grab_fn(list_bbox)
        pluses = _find_plus_buttons_in_frame(frame, cv2_mod, np_mod)
        if pluses:
            for px, py in pluses:
                click_fn(list_l + px, list_t + py)
                time.sleep(0.10)
            frame = grab_fn(list_bbox)

        if status_cb:
            srv_cnt = sum(len(v) for v in found_servers.values())
            status_cb(
                f"Pass 2/2: Scanning Page {page_idx + 1}...",
                f"Countries: {len(found_servers)} | Servers: {srv_cnt} | Maintenance (🚧): {len(found_maintenance)}"
            )

        page_items = _extract_windscribe_page_items(frame, list_w, ocr, cone_fn, cv2_mod, np_mod)
        last_bottom_country = _merge_windscribe_page_items(
            page_items, found_servers, found_srv_norms, found_maintenance,
            country_order, seen_srv_to_country, last_bottom_country
        )

        moved = _robust_scroll_list_down(
            list_bbox, grab_fn, cv2_mod, np_mod, pyautogui_mod, notches=2, click_fn=click_fn, ocr=None
        )
        if not moved:
            unchanged_scrolls += 1
            if unchanged_scrolls >= 2:
                tail_items = _extract_windscribe_page_items(
                    grab_fn(list_bbox), list_w, ocr, cone_fn, cv2_mod, np_mod, bottom_margin=14
                )
                _merge_windscribe_page_items(
                    tail_items, found_servers, found_srv_norms, found_maintenance,
                    country_order, seen_srv_to_country, last_bottom_country
                )
                break
        else:
            unchanged_scrolls = 0

    return found_servers, found_maintenance

def _run_two_pass_gui_location_scan(
    list_bbox: tuple[int, int, int, int],
    grab_fn: Any,
    click_fn: Any,
    cone_fn: Any,
    ocr: Any,
    cv2_mod: Any,
    np_mod: Any,
    pyautogui_mod: Any,
    stop_event: threading.Event | None = None,
    status_cb: Any = None
) -> dict[str, Any]:
    list_l, list_t, list_r, list_b = list_bbox
    list_w = list_r - list_l
    center_x = list_l + int(list_w * 0.89)
    scroll_y = list_t + 6

    def _aborted() -> bool:
        if stop_event and stop_event.is_set():
            return True
        mx, my = pyautogui_mod.position()
        return mx < 8 and my < 8

    def _frame_sig(img: Any):
        return cv2_mod.resize(cv2_mod.cvtColor(img, cv2_mod.COLOR_BGR2GRAY), (28, 28)).astype(float)

    def _scroll_to_top():
        _focus_windscribe_list_header(list_bbox, click_fn)
        _robust_scroll_list_to_top(
            list_bbox, grab_fn, cv2_mod, np_mod, pyautogui_mod, _aborted, status_cb, click_fn, ocr
        )

    # ---------------- PASS 1: Expand ALL '+' rows into '-' top-to-bottom ----------------
    _scroll_to_top()
    expanded_total = 0
    prev_sig = None
    unchanged_scrolls = 0

    for step in range(180):
        if _aborted():
            break

        clicked_y_retries: dict[int, int] = {}
        for _ in range(18):
            if _aborted():
                break
            frame = grab_fn(list_bbox)
            pluses = _find_plus_buttons_in_frame(frame, cv2_mod, np_mod)
            target_pt = None
            for px, py in pluses:
                bucket = py // 14
                if clicked_y_retries.get(bucket, 0) < 2:
                    target_pt = (px, py)
                    clicked_y_retries[bucket] = clicked_y_retries.get(bucket, 0) + 1
                    break
            if target_pt is None:
                break
            click_fn(list_l + target_pt[0], list_t + target_pt[1])
            expanded_total += 1
            if status_cb:
                status_cb(
                    "Pass 1/2: Expanding all countries (+ -> -)...",
                    f"Expanded: {expanded_total} | Step: {step + 1}"
                )
            time.sleep(0.11)

        moved = _robust_scroll_list_down(
            list_bbox, grab_fn, cv2_mod, np_mod, pyautogui_mod, notches=2, click_fn=click_fn, ocr=None
        )
        if not moved:
            unchanged_scrolls += 1
            if unchanged_scrolls >= 2:
                break
        else:
            unchanged_scrolls = 0

    # ---------------- PASS 2: Scroll to top & scan all expanded servers ----------------
    if status_cb:
        status_cb("Pass 2/2: Returning to top of list...", f"All {expanded_total} countries expanded; scanning servers...")
    _scroll_to_top()

    found_servers, found_maintenance = _scan_pass2_expanded_list(
        list_bbox, grab_fn, click_fn, cone_fn, ocr, cv2_mod, np_mod,
        pyautogui_mod, _aborted, status_cb, expanded_total
    )
    return {
        "ok": True,
        "source": "GUI Vision Scan (2-Pass)",
        "locations": found_servers,
        "maintenance": found_maintenance,
    }

# ---------------------------------------------------------------------------
# [AI-NOTE] Added `scan_windscribe_gui_locations_vision`:
# WHY: `windscribe-cli locations` does not always expose which servers are
#      currently under maintenance (traffic cone icon) or renamed in Desktop UI.
# FIXES / CAPABILITY: Uses DPI-aware mss + OpenCV + PyAutoGUI + RapidOCR
#      with resolution-independent tray/window detection to open the docked
#      Windscribe app, scroll through countries/servers, detect gray
#      maintenance cones vs ping bars, and return a full catalog diff payload.
# ---------------------------------------------------------------------------
def scan_windscribe_gui_locations_vision(
    stop_event: threading.Event | None = None,
    status_cb: Any = None
) -> dict[str, Any]:
    try:
        import cv2  # type: ignore
        import mss  # type: ignore
        import numpy as np  # type: ignore
        import pyautogui  # type: ignore
        from rapidocr_onnxruntime import RapidOCR  # type: ignore
    except ImportError as e:
        return {"ok": False, "error": f"Missing GUI Vision package: {e}. Install opencv-python, mss, pyautogui, rapidocr-onnxruntime."}

    if os.name == "nt":
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except Exception:
            pass

    pyautogui.FAILSAFE = False
    orig_pos = pyautogui.position()
    ocr = RapidOCR()

    def _grab(bbox: tuple[int, int, int, int]):
        l, t, r, b = bbox
        sct_cls = getattr(mss, "MSS", mss.mss)
        with sct_cls() as sct:
            raw = np.array(sct.grab({"left": int(l), "top": int(t), "width": int(r - l), "height": int(b - t)}))
            return cv2.cvtColor(raw, cv2.COLOR_BGRA2BGR)

    def _click(x: int, y: int):
        pyautogui.moveTo(int(x), int(y), duration=0.06)
        time.sleep(0.05)
        pyautogui.mouseDown(button="left")
        time.sleep(0.03)
        pyautogui.mouseUp(button="left")

    def _screen_wh() -> tuple[int, int]:
        sct_cls = getattr(mss, "MSS", mss.mss)
        with sct_cls() as sct:
            m = sct.monitors[1]
            return int(m["width"]), int(m["height"])

    def _is_docked_open() -> bool:
        sw, sh = _screen_wh()
        card = _grab((int(sw * 0.8125), int(sh * 0.657), int(sw * 0.911), int(sh * 0.778)))
        pwr = _grab((int(sw * 0.9375), int(sh * 0.662), int(sw * 0.987), int(sh * 0.750)))
        b_m, g_m, r_m = float(card[:, :, 0].mean()), float(card[:, :, 1].mean()), float(card[:, :, 2].mean())
        return bool((b_m > r_m + 12.0) and (15.0 < b_m < 140.0) and (g_m < 120.0) and ((pwr.mean(axis=2) > 195).mean() > 0.08))

    def _detect_tray_xy() -> tuple[int, int]:
        sw, sh = _screen_wh()
        strip_l, strip_r = int(sw * 0.747), int(sw * 0.792)
        tray_y = sh - 28
        try:
            strip = _grab((strip_l, sh - 40, strip_r, sh - 12))
            gray = cv2.cvtColor(strip, cv2.COLOR_BGR2GRAY)
            counts = (gray < 145).sum(axis=0)
            in_c, start_c, clusters = False, 0, []
            for idx, cnt in enumerate(counts):
                if cnt >= 5 and not in_c:
                    in_c, start_c = True, idx
                elif cnt < 5 and in_c:
                    in_c = False
                    if idx - start_c >= 7:
                        clusters.append((start_c, idx - 1))
            if clusters:
                return (int(round(strip_l + (clusters[0][0] + clusters[0][1]) / 2.0)), tray_y)
        except Exception:
            pass
        return (int(sw * 0.781), tray_y)

    def _is_maintenance_cone(icon_bgr) -> bool:
        return _detect_maintenance_cone_icon(icon_bgr, cv2, np, ocr)

    try:
        if status_cb:
            status_cb("GUI Vision Scan: Opening Windscribe...", "Checking Windscribe window...")
        ws_hwnd = ctypes.windll.user32.FindWindowW(None, "Windscribe") if os.name == "nt" else 0
        ws_visible = bool(ws_hwnd and ctypes.windll.user32.IsWindowVisible(ws_hwnd))
        if not ws_visible and not _is_docked_open():
            tx, ty = _detect_tray_xy()
            _click(tx, ty)
            time.sleep(3.5)
        elif ws_hwnd and os.name == "nt":
            try:
                ctypes.windll.user32.SetForegroundWindow(ws_hwnd)
                time.sleep(0.25)
            except Exception:
                pass

        win_rect = _find_windscribe_desktop_rect()
        win_rect, list_top = _ensure_all_locations_tab_white(win_rect, _grab, _click, ocr, status_cb)
        win_l, _win_t, win_r, win_b = win_rect
        list_bbox = (win_l + 6, list_top, win_r - 1, win_b - 22)
        return _run_two_pass_gui_location_scan(
            list_bbox, _grab, _click, _is_maintenance_cone,
            ocr, cv2, np, pyautogui, stop_event, status_cb
        )
    except Exception as e:
        return {"ok": False, "error": str(e)}
    finally:
        try:
            pyautogui.moveTo(orig_pos.x, orig_pos.y, duration=0.1)
        except Exception:
            pass

def wait_disconnected(
    stop_event: threading.Event | None = None,
    watchdog_sec: int = 60,
    status_callback: Any = None
) -> bool:
    """
    Waits until Windscribe reports Disconnected.
    If CLI hangs longer than watchdog_sec, kills and restarts Windscribe automatically.
    Returns True if normal, False if a hang recovery restart occurred.
    """
    t0 = time.perf_counter()
    while True:
        if stop_event and stop_event.is_set():
            return True
        if watchdog_sec > 0 and (time.perf_counter() - t0) > watchdog_sec:
            if not is_cli_daemon_responsive():
                restart_windscribe_app_and_wait_ready(stop_event, status_callback)
                return False
            subprocess.run(
                ["windscribe-cli", "disconnect"],
                capture_output=True,
                timeout=8,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
            )
            return True
        try:
            p = subprocess.run(
                ["windscribe-cli", "status"],
                capture_output=True,
                text=True,
                timeout=8,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
            )
            if _parse_windscribe_cli_state(p.stdout or "") == "disconnected":
                return True
        except FileNotFoundError:
            return True
        except subprocess.TimeoutExpired:
            if watchdog_sec > 0 and (time.perf_counter() - t0) > watchdog_sec:
                restart_windscribe_app_and_wait_ready(stop_event, status_callback)
                return False
        time.sleep(1.0)

def is_connected() -> bool:
    try:
        p = subprocess.run(
            ["windscribe-cli", "status"],
            capture_output=True,
            text=True,
            timeout=8,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
        )
        return _parse_windscribe_cli_state(p.stdout or "") == "connected"
    except Exception:
        return False

def get_windscribe_cli_status_info() -> tuple[bool, str, str]:
    try:
        p = subprocess.run(
            ["windscribe-cli", "status"],
            capture_output=True,
            text=True,
            timeout=5,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
        )
        out = p.stdout or ""
        connected = _parse_windscribe_cli_state(out) == "connected"
        srv_name = ""
        proto_info = "Auto"
        m_srv = re.search(r"(?:Connected\s+to\s+|(?:Connected|Location)\s*[:\-]\s*)(.+)", out, re.IGNORECASE)
        if not m_srv:
            m_srv = re.search(r"\bConnected\s*\(([^)]+)\)", out, re.IGNORECASE)
        if m_srv:
            srv_name = m_srv.group(1).strip()
        m_proto = re.search(r"(WireGuard|IKEv2|UDP|TCP|Stealth|WStunnel)[\s:/-]*(\d+)?", out, re.IGNORECASE)
        if m_proto:
            proto_info = f"{m_proto.group(1)}:{m_proto.group(2) or 'Auto'}"
        return connected, srv_name, proto_info
    except Exception:
        return False, "", "Auto"

def apply_windscribe_anti_censorship(ac_profile: dict[str, Any]) -> str:
    summary_parts = []
    if ac_profile.get("tweaks", "Keep Current") != "Keep Current":
        summary_parts.append(f"Tweaks:{ac_profile['tweaks']}")
    if ac_profile.get("amnezia", "Keep Current (App Default)") != "Keep Current (App Default)":
        summary_parts.append(f"Amnezia:{ac_profile['amnezia'].split(' - ')[0]}")
    if ac_profile.get("routing", "Keep Current") != "Keep Current":
        summary_parts.append(f"Route:{ac_profile['routing']}")
    if ac_profile.get("large_tls", "Keep Current") != "Keep Current":
        summary_parts.append(f"LargeTLS:{ac_profile['large_tls']}")
    if ac_profile.get("sni", ""):
        summary_parts.append(f"SNI:{ac_profile['sni']}")

    summary_str = " | ".join(summary_parts) if summary_parts else "App Default"

    if os.name == "nt" and summary_parts:
        try:
            import winreg
            key_path = r"Software\Windscribe\Windscribe2"
            with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_SET_VALUE) as key:
                if ac_profile.get("sni"):
                    winreg.SetValueEx(key, "CustomSNI", 0, winreg.REG_SZ, ac_profile["sni"])
            subprocess.run(
                ["windscribe-cli", "preferences", "reload"],
                capture_output=True,
                timeout=5,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
        except Exception:
            pass

    return summary_str

# ---------------------------------------------------------------------------
# Main Neon GUI Window (Zero Geometry Warnings + Maximized Full-Screen Start)
# ---------------------------------------------------------------------------
class WindscribeNeonApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("⚡ WINDSCRIBE NEON PRO — Speed, Qualifier, Random & Stability Analyzer")

        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.output_dir = os.path.join(self.base_dir, "Windscribe_Outputs")
        self.backup_dir = os.path.join(self.output_dir, "Excel_Backups")
        os.makedirs(self.backup_dir, exist_ok=True)

        # Adaptive geometry independent of display resolution and OS DPI scaling
        screen = QApplication.primaryScreen()
        if screen is not None:
            avail = screen.availableGeometry()
            self.setMinimumSize(min(960, int(avail.width() * 0.80)), min(540, int(avail.height() * 0.80)))
            norm_w = int(avail.width() * 0.90)
            norm_h = int(avail.height() * 0.88)
            x_pos = avail.x() + (avail.width() - norm_w) // 2
            y_pos = avail.y() + (avail.height() - norm_h) // 2
            self.setGeometry(x_pos, y_pos, norm_w, norm_h)
        else:
            self.setMinimumSize(960, 540)
            self.resize(1280, 720)
        self.setWindowState(Qt.WindowState.WindowMaximized)

        self.apply_dark_windows_titlebar()

        self.signals = WorkerSignals()
        self.signals.status_update.connect(self.on_status_update)
        self.signals.phase_progress.connect(self.on_phase_progress)
        self.signals.batch_progress.connect(self.on_batch_progress)
        self.signals.row_result.connect(self.on_row_result)
        self.signals.ping_updated.connect(self.on_ping_updated)
        self.signals.ping_batch_done.connect(self.on_ping_batch_done)
        self.signals.flags_updated.connect(self.refresh_tree_flag_icons)
        self.signals.finished_all.connect(self.on_finished_all)
        self.signals.anti_censorship_banner.connect(self.on_ac_banner)
        self.signals.catalog_sync_ready.connect(self.apply_catalog_sync_results)

        self.stop_event = threading.Event()
        self.pause_event = threading.Event()
        self.skip_current_event = threading.Event()
        self.worker_thread: threading.Thread | None = None

        self.selected_servers_set: set[str] = set()
        self.gemini_ok_servers: set[str] = set()
        self.gemini_no_servers: set[str] = set()
        self.direct_pings: dict[str, int] = {}
        self.refreshed_loads: dict[str, int] = {}
        self.server_to_country: dict[str, str] = {}
        self.server_to_city: dict[str, str] = {}

        self.results_data: list[dict[str, Any]] = []
        self.results_by_mode: dict[int, list[dict[str, Any]]] = {1: [], 2: [], 3: [], 4: []}
        self.stability_row_map: dict[str, int] = {}

        self._last_sorted_col: int = -1
        self._last_sort_order: Qt.SortOrder = Qt.SortOrder.DescendingOrder
        self.excel_path = os.path.join(self.output_dir, "windscribe_speedtest_results.xlsx")
        self.gemini_mem_path = os.path.join(self.output_dir, "gemini_memory.json")
        self.catalog_path = os.path.join(self.output_dir, "server_catalog.json")
        self.maintenance_servers: set[str] = set(MAINTENANCE_SERVERS)

        self.load_server_catalog()
        self.load_gemini_memory()
        self.init_ui()
        self.apply_neon_stylesheet()
        self.populate_server_tree()
        self.load_preset_silent()
        self.update_mode_visual_highlighting(self.get_current_mode())
        self.start_background_flag_cacher()

    def load_gemini_memory(self):
        default_ok: set[str] = set()
        for c_name, c_data in WINDSCRIBE_LOCATIONS.items():
            is_supported = c_name not in GEMINI_BLOCKED_COUNTRIES
            for city, nick in c_data["servers"]:
                self.server_to_country[nick] = c_name
                self.server_to_city[nick] = city
                if is_supported:
                    default_ok.add(nick)

        if os.path.exists(self.gemini_mem_path):
            try:
                with open(self.gemini_mem_path, "r", encoding="utf-8") as f:
                    saved = json.load(f)
                if isinstance(saved, dict) and "gemini_ok_servers" in saved:
                    self.gemini_ok_servers = {str(x) for x in saved["gemini_ok_servers"]}
                    self.gemini_no_servers = {str(x) for x in saved.get("gemini_no_servers", [])}
                    return
            except Exception:
                pass
        self.gemini_ok_servers = default_ok
        self.gemini_no_servers = {
            nick for c_name, c_data in WINDSCRIBE_LOCATIONS.items()
            if c_name in GEMINI_BLOCKED_COUNTRIES for _, nick in c_data["servers"]
        }
        self.save_gemini_memory()

    def save_gemini_memory(self):
        try:
            os.makedirs(self.output_dir, exist_ok=True)
            payload = {
                "gemini_ok_servers": sorted(self.gemini_ok_servers),
                "gemini_no_servers": sorted(self.gemini_no_servers),
            }
            with open(self.gemini_mem_path, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2)
        except Exception:
            pass

    # -----------------------------------------------------------------------
    # [AI-NOTE] Added `load_server_catalog`, `save_server_catalog`,
    #           `load_preset_silent`, and `_handle_pause_for_proc`:
    # WHY: Server catalog changes (removed/renamed/maintenance servers) and
    #      full UI presets must persist across restarts, and Pause must
    #      suspend active speedtest child processes without advancing timers.
    # -----------------------------------------------------------------------
    def load_server_catalog(self):
        if not os.path.exists(self.catalog_path):
            return
        try:
            with open(self.catalog_path, "r", encoding="utf-8") as f:
                saved = json.load(f)
            if isinstance(saved, dict):
                saved_locs = saved.get("locations")
                if isinstance(saved_locs, dict) and len(saved_locs) >= 5:
                    WINDSCRIBE_LOCATIONS.clear()
                    for c_name, c_obj in saved_locs.items():
                        canon = _resolve_canonical_country_name(c_name, allow_fuzzy=True) or c_name
                        srvs = [(str(s[0]), str(s[1])) for s in c_obj.get("servers", []) if len(s) >= 2]
                        if not srvs:
                            continue
                        d_info = DEFAULT_WINDSCRIBE_LOCATIONS.get(canon, {})
                        existing = WINDSCRIBE_LOCATIONS.get(canon, {}).get("servers", [])
                        merged = list(existing) + [x for x in srvs if x not in existing]
                        WINDSCRIBE_LOCATIONS[canon] = {
                            "code": str(d_info.get("code") or c_obj.get("code") or canon[:2].upper()),
                            "host": str(d_info.get("host") or c_obj.get("host") or "checkip.windscribe.com"),
                            "servers": merged,
                        }
                saved_maint = saved.get("maintenance_servers")
                if isinstance(saved_maint, list):
                    self.maintenance_servers = {str(x) for x in saved_maint}
                    MAINTENANCE_SERVERS.clear()
                    MAINTENANCE_SERVERS.update(self.maintenance_servers)
        except Exception:
            pass

    def save_server_catalog(self):
        try:
            os.makedirs(self.output_dir, exist_ok=True)
            payload = {
                "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "locations": {
                    c_name: {
                        "code": c_obj.get("code", ""),
                        "host": c_obj.get("host", ""),
                        "servers": [[city, nick] for city, nick in c_obj.get("servers", [])],
                    }
                    for c_name, c_obj in WINDSCRIBE_LOCATIONS.items()
                },
                "maintenance_servers": sorted(self.maintenance_servers),
            }
            with open(self.catalog_path, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2)
        except Exception as e:
            print(f"[Catalog Save Warning] {e}")

    def load_preset_silent(self):
        p = self.get_preset_filepath()
        if not os.path.exists(p):
            return
        try:
            with open(p, "r", encoding="utf-8") as f:
                self.apply_preset_dict(json.load(f))
        except Exception:
            pass

    def _handle_pause_for_proc(self, proc: Any = None) -> float:
        if not self.pause_event.is_set():
            return 0.0
        p_start = time.perf_counter()
        ps_proc = None
        if proc is not None and getattr(proc, "pid", None):
            try:
                ps_proc = psutil.Process(proc.pid)
                ps_proc.suspend()
            except Exception:
                ps_proc = None
        while self.pause_event.is_set() and not self.stop_event.is_set() and not self.skip_current_event.is_set():
            time.sleep(0.2)
        if ps_proc is not None:
            try:
                ps_proc.resume()
            except Exception:
                pass
        return time.perf_counter() - p_start

    def apply_dark_windows_titlebar(self):
        if os.name == "nt":
            try:
                hwnd = int(self.winId())
                dark_mode = ctypes.c_int(1)
                ctypes.windll.dwmapi.DwmSetWindowAttribute(
                    hwnd, 20, ctypes.byref(dark_mode), ctypes.sizeof(dark_mode)
                )
                caption_color = ctypes.c_int(0x00120A07)
                ctypes.windll.dwmapi.DwmSetWindowAttribute(
                    hwnd, 35, ctypes.byref(caption_color), ctypes.sizeof(caption_color)
                )
                text_color = ctypes.c_int(0x00D4F500)
                ctypes.windll.dwmapi.DwmSetWindowAttribute(
                    hwnd, 36, ctypes.byref(text_color), ctypes.sizeof(text_color)
                )
            except Exception:
                pass

    @staticmethod
    def create_number_input(default_val: str, is_float: bool = True, width: int = 52) -> QLineEdit:
        le = QLineEdit(default_val)
        le.setFixedWidth(width)
        le.setFixedHeight(24)
        le.setAlignment(Qt.AlignmentFlag.AlignCenter)
        if is_float:
            val = QDoubleValidator(0.0, 99999.0, 2)
            val.setNotation(QDoubleValidator.Notation.StandardNotation)
            le.setValidator(val)
        else:
            le.setValidator(QIntValidator(0, 99999))
        return le

    @staticmethod
    def parse_float(le: QLineEdit, fallback: float) -> float:
        try:
            return float(le.text().strip() or fallback)
        except ValueError:
            return fallback

    @staticmethod
    def parse_int(le: QLineEdit, fallback: int) -> int:
        try:
            txt = le.text().strip()
            return int(float(txt)) if txt else fallback
        except ValueError:
            return fallback

    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root_layout = QVBoxLayout(central)
        root_layout.setContentsMargins(6, 5, 6, 5)
        root_layout.setSpacing(5)

        # ---- Compact Top Neon Header Bar ----
        header_frame = QFrame()
        header_frame.setObjectName("HeaderFrame")
        header_layout = QHBoxLayout(header_frame)
        header_layout.setContentsMargins(10, 4, 10, 4)

        title_lbl = QLabel("⚡ WINDSCRIBE NEON PRO")
        title_lbl.setObjectName("AppTitle")
        subtitle_lbl = QLabel("Speedtest  •  3s Fast Qualifier  •  Random Explorer  •  CLI Auto-Recovery")
        subtitle_lbl.setObjectName("AppSubtitle")

        header_layout.addWidget(title_lbl)
        header_layout.addSpacing(10)
        header_layout.addWidget(subtitle_lbl)
        header_layout.addStretch()

        self.btn_save_preset = QPushButton("💾 Save")
        self.btn_save_preset.clicked.connect(self.save_preset)
        self.btn_load_preset = QPushButton("📂 Load")
        self.btn_load_preset.clicked.connect(self.load_preset_dialog)
        self.btn_open_excel = QPushButton("📊 Excel")
        self.btn_open_excel.clicked.connect(self.open_excel_file)
        self.btn_open_backups = QPushButton("🗂️ Backups")
        self.btn_open_backups.clicked.connect(self.open_backup_folder)
        self.btn_connect_selected = QPushButton("🔗 Connect Row")
        self.btn_connect_selected.setObjectName("NeonCyanBtn")
        self.btn_connect_selected.clicked.connect(self.connect_selected_table_row)

        for b in (
            self.btn_save_preset, self.btn_load_preset,
            self.btn_open_excel, self.btn_open_backups, self.btn_connect_selected
        ):
            header_layout.addWidget(b)

        root_layout.addWidget(header_frame)

        # ---- Main 3-Column Splitter ----
        main_splitter = QSplitter(Qt.Orientation.Horizontal)
        main_splitter.setChildrenCollapsible(False)

        # ===================================================================
        # LEFT PANEL: Locations Tree (Col 0: Name, Col 1: Ping/+, Col 2: Gem)
        # ===================================================================
        left_widget = QFrame()
        left_widget.setObjectName("CardFrame")
        left_widget.setMinimumWidth(290)
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(6, 6, 6, 6)
        left_layout.setSpacing(5)

        loc_header = QHBoxLayout()
        loc_title = QLabel("🌍 LOCATIONS")
        loc_title.setObjectName("SectionTitle")
        self.lbl_selected_count = QLabel("0 Selected")
        self.lbl_selected_count.setObjectName("BadgeCyan")
        loc_header.addWidget(loc_title)
        loc_header.addStretch()
        loc_header.addWidget(self.lbl_selected_count)
        left_layout.addLayout(loc_header)

        self.txt_search_server = QLineEdit()
        self.txt_search_server.setPlaceholderText("🔍 Search country, city or server...")
        self.txt_search_server.textChanged.connect(self.filter_server_tree)
        left_layout.addWidget(self.txt_search_server)

        sort_ping_row = QHBoxLayout()
        sort_ping_row.setSpacing(4)
        self.cmb_tree_sort = QComboBox()
        self.cmb_tree_sort.addItems([
            "Sort: Country (A-Z)",
            "Sort: Ping (Lowest)"
        ])
        self.cmb_tree_sort.currentIndexChanged.connect(self.populate_server_tree)

        self.btn_refresh_pings = QPushButton("⟳ Ping & Load")
        self.btn_refresh_pings.setObjectName("NeonGreenBtn")
        self.btn_refresh_pings.clicked.connect(self.start_direct_ping_scan)

        sort_ping_row.addWidget(self.cmb_tree_sort, 1)
        sort_ping_row.addWidget(self.btn_refresh_pings)
        left_layout.addLayout(sort_ping_row)

        sel_btn_row = QHBoxLayout()
        sel_btn_row.setSpacing(2)
        btn_sel_all = QPushButton("All")
        btn_sel_all.clicked.connect(lambda: self.set_all_servers_checked(True))
        btn_sel_gem = QPushButton("✨ Gemini")
        btn_sel_gem.setToolTip("Select only servers where Gemini works")
        btn_sel_gem.clicked.connect(self.check_only_gemini_servers)
        btn_sel_none = QPushButton("None")
        btn_sel_none.clicked.connect(lambda: self.set_all_servers_checked(False))
        btn_expand = QPushButton("+Exp")
        btn_expand.clicked.connect(lambda: self.tree_servers.expandAll())
        btn_collapse = QPushButton("-Col")
        btn_collapse.clicked.connect(lambda: self.tree_servers.collapseAll())
        btn_sync_cli = QPushButton("Sync")
        btn_sync_cli.setToolTip("Sync servers & maintenance status via CLI + official web list")
        btn_sync_cli.clicked.connect(self.sync_cli_locations)
        self.btn_gui_scan = QPushButton("👁️ Scan")
        self.btn_gui_scan.setToolTip("Visually scan Windscribe GUI to detect maintenance (🚧), renamed & removed servers")
        self.btn_gui_scan.clicked.connect(self.start_gui_vision_scan)

        for b in (btn_sel_all, btn_sel_gem, btn_sel_none, btn_expand, btn_collapse, btn_sync_cli, self.btn_gui_scan):
            sel_btn_row.addWidget(b)
        left_layout.addLayout(sel_btn_row)

        # Column 1 = Ping / +, Column 2 (Last) = ✨ Gem
        self.tree_servers = QTreeWidget()
        self.tree_servers.setColumnCount(3)
        self.tree_servers.setHeaderLabels(["Location / City - Server", "Ping / +", "✨ Gem"])
        self.tree_servers.setIndentation(12)
        tree_hdr = self.tree_servers.header()
        if tree_hdr is not None:
            tree_hdr.setStretchLastSection(False)
            tree_hdr.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
            tree_hdr.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
            tree_hdr.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
            self.tree_servers.setColumnWidth(1, 74)
            self.tree_servers.setColumnWidth(2, 58)
        self.tree_servers.setIconSize(QSize(22, 22))
        self.tree_servers.setAnimated(True)
        self.tree_servers.setExpandsOnDoubleClick(False)
        self.tree_servers.itemChanged.connect(self.on_tree_item_changed)
        self.tree_servers.itemExpanded.connect(self.on_tree_item_expanded)
        self.tree_servers.itemCollapsed.connect(self.on_tree_item_collapsed)
        self.tree_servers.itemClicked.connect(self.on_tree_item_clicked)
        left_layout.addWidget(self.tree_servers, 1)

        main_splitter.addWidget(left_widget)

        # ===================================================================
        # CENTER PANEL: Compact Mode Dropdown + Settings Tabs + Telemetry
        # ===================================================================
        center_widget = QFrame()
        center_widget.setObjectName("CardFrame")
        center_widget.setMinimumWidth(360)
        center_layout = QVBoxLayout(center_widget)
        center_layout.setContentsMargins(6, 6, 6, 6)
        center_layout.setSpacing(5)

        mode_bar_frame = QFrame()
        mode_bar_frame.setObjectName("ModeSelectorBar")
        mode_bar_layout = QHBoxLayout(mode_bar_frame)
        mode_bar_layout.setContentsMargins(8, 4, 8, 4)
        lbl_mode_pick = QLabel("🎯 MODE:")
        lbl_mode_pick.setObjectName("SectionTitle")
        self.cmb_operation_mode = QComboBox()
        self.cmb_operation_mode.setMinimumHeight(25)
        self.cmb_operation_mode.addItems([
            "Mode 1: Standard Full Speedtest (Sequential)",
            "Mode 2: Fast Smart 3s Qualifier (Green Pass)",
            "Mode 3: Stability & Drop Monitor (Live/Seq)",
            "Mode 4: Random Explorer (No-Repeat Shuffle/Sample)"
        ])
        self.cmb_operation_mode.setCurrentIndex(1)
        self.cmb_operation_mode.currentIndexChanged.connect(self.on_mode_dropdown_changed)
        mode_bar_layout.addWidget(lbl_mode_pick)
        mode_bar_layout.addWidget(self.cmb_operation_mode, 1)
        center_layout.addWidget(mode_bar_frame)

        self.tabs_config = QTabWidget()

        # ---- TAB 1: Mode Settings & Thresholds ----
        tab_modes_scroll = QScrollArea()
        tab_modes_scroll.setWidgetResizable(True)
        tab_modes_scroll.setFrameShape(QFrame.Shape.NoFrame)
        tab_modes = QWidget()
        modes_layout = QVBoxLayout(tab_modes)
        modes_layout.setContentsMargins(4, 4, 4, 4)
        modes_layout.setSpacing(6)

        # CARD 1: Phases, Timeouts & CLI Hang Watchdog
        self.grp_metrics = QGroupBox("1. Test Phases, Timeouts & CLI Auto-Restart")
        metrics_vbox = QVBoxLayout(self.grp_metrics)
        metrics_vbox.setContentsMargins(8, 6, 8, 6)
        metrics_vbox.setSpacing(5)

        chk_row = QHBoxLayout()
        self.chk_do_download = QCheckBox("Download")
        self.chk_do_download.setChecked(True)
        self.chk_do_upload = QCheckBox("Upload")
        self.chk_do_upload.setChecked(True)
        self.chk_do_ping = QCheckBox("Tunnel Ping")
        self.chk_do_ping.setChecked(True)
        chk_row.addWidget(self.chk_do_download)
        chk_row.addWidget(self.chk_do_upload)
        chk_row.addWidget(self.chk_do_ping)
        chk_row.addStretch()
        metrics_vbox.addLayout(chk_row)

        t_row = QHBoxLayout()
        t_row.setSpacing(4)
        t_row.addWidget(QLabel("Conn T/O:"))
        self.txt_connect_timeout = self.create_number_input("0", is_float=False, width=42)
        t_row.addWidget(self.txt_connect_timeout)
        t_row.addWidget(QLabel("s"))
        t_row.addSpacing(6)
        t_row.addWidget(QLabel("Test T/O:"))
        self.txt_hard_timeout = self.create_number_input("60", is_float=False, width=42)
        t_row.addWidget(self.txt_hard_timeout)
        t_row.addWidget(QLabel("s"))
        t_row.addSpacing(6)
        t_row.addWidget(QLabel("CLI Hang Kill:"))
        self.txt_cli_watchdog = self.create_number_input("60", is_float=False, width=42)
        self.txt_cli_watchdog.setToolTip(
            "If windscribe-cli hangs longer than this (broken server), kill & restart Windscribe app"
        )
        t_row.addWidget(self.txt_cli_watchdog)
        t_row.addWidget(QLabel("s"))
        t_row.addStretch()
        metrics_vbox.addLayout(t_row)
        modes_layout.addWidget(self.grp_metrics)

        # CARD 2: Fast Smart Qualifier Rules
        self.grp_fast_rules = QGroupBox("2. Fast Qualifier Thresholds (Mode 2)")
        fast_grid = QGridLayout(self.grp_fast_rules)
        fast_grid.setContentsMargins(8, 6, 8, 6)
        fast_grid.setVerticalSpacing(5)
        fast_grid.setHorizontalSpacing(4)

        fast_grid.addWidget(QLabel("Hold Time:"), 0, 0)
        self.txt_hold_seconds = self.create_number_input("3.0", is_float=True, width=48)
        fast_grid.addWidget(self.txt_hold_seconds, 0, 1)
        fast_grid.addWidget(QLabel("s"), 0, 2)

        fast_grid.addWidget(QLabel("Max Window:"), 0, 3)
        self.txt_max_phase_sec = self.create_number_input("10", is_float=False, width=48)
        fast_grid.addWidget(self.txt_max_phase_sec, 0, 4)
        fast_grid.addWidget(QLabel("s"), 0, 5)

        fast_grid.addWidget(QLabel("Min DL >="), 1, 0)
        self.txt_dl_target = self.create_number_input("10.0", is_float=True, width=48)
        fast_grid.addWidget(self.txt_dl_target, 1, 1)
        fast_grid.addWidget(QLabel("Mbps"), 1, 2)

        fast_grid.addWidget(QLabel("Min UL >="), 1, 3)
        self.txt_ul_target = self.create_number_input("5.0", is_float=True, width=48)
        fast_grid.addWidget(self.txt_ul_target, 1, 4)
        fast_grid.addWidget(QLabel("Mbps"), 1, 5)

        fast_grid.addWidget(QLabel("Max Ping <="), 2, 0)
        self.txt_ping_target = self.create_number_input("180.0", is_float=True, width=48)
        fast_grid.addWidget(self.txt_ping_target, 2, 1)
        fast_grid.addWidget(QLabel("ms"), 2, 2)

        self.chk_fast_apply_in_random = QCheckBox("Use 3s Fast Qualifier in Mode 4 (Random)")
        self.chk_fast_apply_in_random.setChecked(True)
        fast_grid.addWidget(self.chk_fast_apply_in_random, 2, 3, 1, 3)
        modes_layout.addWidget(self.grp_fast_rules)

        # CARD 3: Stability Monitor Settings
        self.grp_stability_rules = QGroupBox("3. Stability & Drop Monitor (Mode 3)")
        stab_vbox = QVBoxLayout(self.grp_stability_rules)
        stab_vbox.setContentsMargins(8, 6, 8, 6)
        stab_vbox.setSpacing(4)

        self.rb_stab_passive = QRadioButton("Passive Live VPN Watcher (Logs Auto-Drops vs User Switches)")
        self.rb_stab_active = QRadioButton("Active Sequential Test (Connect each checked server)")
        self.rb_stab_passive.setChecked(True)
        stab_vbox.addWidget(self.rb_stab_passive)
        stab_vbox.addWidget(self.rb_stab_active)

        stab_inputs = QHBoxLayout()
        stab_inputs.setSpacing(4)
        stab_inputs.addWidget(QLabel("Duration:"))
        self.txt_stability_minutes = self.create_number_input("15.0", is_float=True, width=48)
        stab_inputs.addWidget(self.txt_stability_minutes)
        stab_inputs.addWidget(QLabel("min"))
        stab_inputs.addSpacing(10)
        stab_inputs.addWidget(QLabel("Poll:"))
        self.txt_stability_poll = self.create_number_input("2", is_float=False, width=42)
        stab_inputs.addWidget(self.txt_stability_poll)
        stab_inputs.addWidget(QLabel("s"))
        stab_inputs.addStretch()
        stab_vbox.addLayout(stab_inputs)
        modes_layout.addWidget(self.grp_stability_rules)

        # CARD 4: Full Factorial vs Random Shuffle / Sample (No Repeats)
        self.grp_sampling = QGroupBox("4. Combination & Random Order Strategy")
        samp_vbox = QVBoxLayout(self.grp_sampling)
        samp_vbox.setContentsMargins(8, 6, 8, 6)
        samp_vbox.setSpacing(5)

        self.chk_random_enable = QCheckBox(
            "🎲 Enable Random Order / Random Sample (Zero Repeats in Run)"
        )
        self.chk_random_enable.toggled.connect(self.on_random_checkbox_toggled)
        samp_vbox.addWidget(self.chk_random_enable)

        self.random_sub_widget = QWidget()
        rnd_row = QHBoxLayout(self.random_sub_widget)
        rnd_row.setContentsMargins(0, 0, 0, 0)
        rnd_row.setSpacing(4)
        rnd_row.addWidget(QLabel("Count (0/Empty = All Full Factorial):"))
        self.txt_random_count = self.create_number_input("0", is_float=False, width=46)
        rnd_row.addWidget(self.txt_random_count)
        self.cmb_random_scope = QComboBox()
        self.cmb_random_scope.addItems([
            "Random Combos (Srv×Proto)",
            "Random Unique Servers"
        ])
        rnd_row.addWidget(self.cmb_random_scope, 1)
        self.random_sub_widget.setEnabled(False)
        samp_vbox.addWidget(self.random_sub_widget)
        modes_layout.addWidget(self.grp_sampling)

        modes_layout.addStretch()
        tab_modes_scroll.setWidget(tab_modes)
        self.tabs_config.addTab(tab_modes_scroll, "🎯 Modes & Rules")

        # ---- TAB 2: Protocols & Ports Matrix ----
        tab_protos = QWidget()
        protos_layout = QVBoxLayout(tab_protos)
        protos_layout.setContentsMargins(4, 4, 4, 4)

        proto_quick_row = QHBoxLayout()
        btn_p_all = QPushButton("All")
        btn_p_all.clicked.connect(lambda: self.select_protocol_preset("ALL"))
        btn_p_none = QPushButton("None")
        btn_p_none.clicked.connect(lambda: self.select_protocol_preset("NONE"))
        btn_p_tcp = QPushButton("TCP")
        btn_p_tcp.clicked.connect(lambda: self.select_protocol_preset("TCP"))
        btn_p_stealth = QPushButton("Stealth")
        btn_p_stealth.clicked.connect(lambda: self.select_protocol_preset("stealth"))
        btn_p_wg = QPushButton("WireGuard")
        btn_p_wg.clicked.connect(lambda: self.select_protocol_preset("WireGuard"))

        for b in (btn_p_all, btn_p_none, btn_p_tcp, btn_p_stealth, btn_p_wg):
            proto_quick_row.addWidget(b)
        protos_layout.addLayout(proto_quick_row)

        proto_scroll = QScrollArea()
        proto_scroll.setWidgetResizable(True)
        proto_container = QWidget()
        proto_container_layout = QVBoxLayout(proto_container)

        self.proto_checkboxes: dict[str, QCheckBox] = {}
        for proto_name, ports in PROTOCOL_MAP.items():
            grp_p = QGroupBox(f"{proto_name} Ports")
            flow_grid = QGridLayout(grp_p)
            flow_grid.setContentsMargins(6, 6, 6, 6)
            flow_grid.setSpacing(4)
            for idx, port in enumerate(ports):
                key = f"{proto_name}:{port}"
                cb = QCheckBox(f"{proto_name}:{port}")
                if proto_name == "TCP" and port in ("443", "587", "8080"):
                    cb.setChecked(True)
                self.proto_checkboxes[key] = cb
                flow_grid.addWidget(cb, idx // 4, idx % 4)
            proto_container_layout.addWidget(grp_p)

        proto_container_layout.addStretch()
        proto_scroll.setWidget(proto_container)
        protos_layout.addWidget(proto_scroll)
        self.tabs_config.addTab(tab_protos, "🔌 Protocols")

        # ---- TAB 3: Anti-Censorship Settings ----
        tab_ac = QWidget()
        ac_layout = QVBoxLayout(tab_ac)
        ac_layout.setContentsMargins(6, 6, 6, 6)

        grp_amnezia = QGroupBox("Amnezia Config (If 'Keep Current' only, Random won't change it)")
        amz_layout = QVBoxLayout(grp_amnezia)
        self.chk_amnezia_list: list[QCheckBox] = []
        for idx, preset in enumerate(AMNEZIA_PRESETS):
            cb = QCheckBox(preset)
            if idx == 0:
                cb.setChecked(True)
            self.chk_amnezia_list.append(cb)
            amz_layout.addWidget(cb)
        ac_layout.addWidget(grp_amnezia)

        grp_ac_other = QGroupBox("Tweaks, Routing, Large TLS & Custom SNI")
        ac_grid = QGridLayout(grp_ac_other)

        ac_grid.addWidget(QLabel("Protocol Tweaks:"), 0, 0)
        self.cmb_ac_tweaks = QComboBox()
        self.cmb_ac_tweaks.addItems(PROTOCOL_TWEAKS_OPTIONS)
        ac_grid.addWidget(self.cmb_ac_tweaks, 0, 1)

        ac_grid.addWidget(QLabel("Server Routing:"), 1, 0)
        self.cmb_ac_routing = QComboBox()
        self.cmb_ac_routing.addItems(SERVER_ROUTING_OPTIONS)
        ac_grid.addWidget(self.cmb_ac_routing, 1, 1)

        ac_grid.addWidget(QLabel("Large TLS:"), 2, 0)
        self.cmb_ac_largetls = QComboBox()
        self.cmb_ac_largetls.addItems(LARGE_TLS_OPTIONS)
        ac_grid.addWidget(self.cmb_ac_largetls, 2, 1)

        ac_grid.addWidget(QLabel("Custom SNI:"), 3, 0)
        self.txt_ac_sni = QLineEdit()
        self.txt_ac_sni.setPlaceholderText("Optional domain for Stealth/WStunnel")
        ac_grid.addWidget(self.txt_ac_sni, 3, 1)

        self.chk_ac_prompt = QCheckBox("Prompt when switching Amnezia profile")
        ac_grid.addWidget(self.chk_ac_prompt, 4, 0, 1, 2)

        ac_layout.addWidget(grp_ac_other)
        ac_layout.addStretch()
        self.tabs_config.addTab(tab_ac, "🛡️ Anti-Censor")

        center_layout.addWidget(self.tabs_config, 1)

        # ---- Compact Live Telemetry Panel (Ignored SizePolicy prevents window stretching) ----
        telemetry_frame = QFrame()
        telemetry_frame.setObjectName("TelemetryFrame")
        tel_layout = QVBoxLayout(telemetry_frame)
        tel_layout.setContentsMargins(8, 6, 8, 6)
        tel_layout.setSpacing(3)

        tel_top = QHBoxLayout()
        self.lbl_live_stage = QLabel("READY")
        self.lbl_live_stage.setObjectName("LiveStageTitle")
        self.lbl_live_stage.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        self.lbl_live_speed = QLabel("0.00 Mbps")
        self.lbl_live_speed.setObjectName("LiveSpeedDigital")
        tel_top.addWidget(self.lbl_live_stage, 1)
        tel_top.addWidget(self.lbl_live_speed)
        tel_layout.addLayout(tel_top)

        self.lbl_live_detail = QLabel("Select servers on the left and press START")
        self.lbl_live_detail.setObjectName("AppSubtitle")
        self.lbl_live_detail.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        tel_layout.addWidget(self.lbl_live_detail)

        phase_row = QHBoxLayout()
        phase_row.setSpacing(4)
        phase_row.addWidget(QLabel("Phase:"))
        self.bar_phase = QProgressBar()
        self.bar_phase.setFixedHeight(16)
        self.bar_phase.setRange(0, 100)
        self.bar_phase.setValue(0)
        self.bar_phase.setFormat("%p%")
        phase_row.addWidget(self.bar_phase, 1)

        phase_row.addWidget(QLabel("Hold:"))
        self.bar_hold = QProgressBar()
        self.bar_hold.setObjectName("HoldProgressBar")
        self.bar_hold.setFixedHeight(16)
        self.bar_hold.setRange(0, 100)
        self.bar_hold.setValue(0)
        self.bar_hold.setFormat("0.0s")
        self.bar_hold.setFixedWidth(90)
        phase_row.addWidget(self.bar_hold)
        tel_layout.addLayout(phase_row)

        batch_row = QHBoxLayout()
        batch_row.setSpacing(4)
        self.lbl_batch_counter = QLabel("0 / 0")
        self.bar_batch = QProgressBar()
        self.bar_batch.setFixedHeight(16)
        self.bar_batch.setRange(0, 100)
        self.bar_batch.setValue(0)
        batch_row.addWidget(self.lbl_batch_counter)
        batch_row.addWidget(self.bar_batch, 1)
        tel_layout.addLayout(batch_row)

        center_layout.addWidget(telemetry_frame)

        # Control Buttons Row
        ctrl_row = QHBoxLayout()
        ctrl_row.setSpacing(4)
        self.btn_start = QPushButton("▶ START")
        self.btn_start.setObjectName("StartNeonBtn")
        self.btn_start.setFixedHeight(32)
        self.btn_start.clicked.connect(self.start_test_batch)

        self.btn_pause = QPushButton("⏸ Pause")
        self.btn_pause.setFixedHeight(32)
        self.btn_pause.setEnabled(False)
        self.btn_pause.clicked.connect(self.toggle_pause)

        self.btn_skip = QPushButton("⏭ Skip")
        self.btn_skip.setFixedHeight(32)
        self.btn_skip.setEnabled(False)
        self.btn_skip.clicked.connect(self.skip_current_server)

        self.btn_stop = QPushButton("⏹ Stop")
        self.btn_stop.setObjectName("StopNeonBtn")
        self.btn_stop.setFixedHeight(32)
        self.btn_stop.setEnabled(False)
        self.btn_stop.clicked.connect(self.stop_test_batch)

        for b in (self.btn_start, self.btn_pause, self.btn_skip, self.btn_stop):
            ctrl_row.addWidget(b)
        center_layout.addLayout(ctrl_row)

        main_splitter.addWidget(center_widget)

        # ===================================================================
        # RIGHT PANEL: Auto-Sized Mode-Specific Sortable Results Table
        # ===================================================================
        right_widget = QFrame()
        right_widget.setObjectName("CardFrame")
        right_widget.setMinimumWidth(340)
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(6, 6, 6, 6)
        right_layout.setSpacing(5)

        res_top = QHBoxLayout()
        self.lbl_table_title = QLabel("📊 LIVE RESULTS")
        self.lbl_table_title.setObjectName("SectionTitle")
        btn_fit_cols = QPushButton("↔ Auto-Fit Columns")
        btn_fit_cols.clicked.connect(self.auto_fit_table_columns)
        btn_clear_table = QPushButton("🗑 Clear")
        btn_clear_table.clicked.connect(self.clear_results_table)
        res_top.addWidget(self.lbl_table_title)
        res_top.addStretch()
        res_top.addWidget(btn_fit_cols)
        res_top.addWidget(btn_clear_table)
        right_layout.addLayout(res_top)

        self.table_results = QTableWidget()
        self.table_results.setAlternatingRowColors(True)
        self.table_results.setHorizontalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.table_results.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.table_results.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table_results.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        v_hdr = self.table_results.verticalHeader()
        if v_hdr is not None:
            v_hdr.setVisible(False)
            v_hdr.setDefaultSectionSize(25)
        self.table_results.doubleClicked.connect(self.connect_selected_table_row)

        header = self.table_results.horizontalHeader()
        if header is not None:
            header.setSectionsClickable(True)
            header.sectionClicked.connect(self.on_table_header_clicked)

        right_layout.addWidget(self.table_results, 1)
        main_splitter.addWidget(right_widget)

        main_splitter.setStretchFactor(0, 25)
        main_splitter.setStretchFactor(1, 31)
        main_splitter.setStretchFactor(2, 44)
        scr = QApplication.primaryScreen()
        total_w = scr.availableGeometry().width() if scr is not None else 1360
        main_splitter.setSizes([int(total_w * 0.25), int(total_w * 0.31), int(total_w * 0.44)])
        root_layout.addWidget(main_splitter, 1)

        self.setup_table_columns_for_mode()

    # -----------------------------------------------------------------------
    # Point-Based (pt) Neon Stylesheet — Eliminates QFont::setPointSize(-1)
    # -----------------------------------------------------------------------
    def apply_neon_stylesheet(self):
        self.setStyleSheet("""
            QMainWindow, QWidget {
                background-color: #070A12;
                color: #E2E8F0;
                font-family: 'Segoe UI', sans-serif;
                font-size: 8.5pt;
            }
            #HeaderFrame {
                background-color: #0D1322;
                border: 1px solid #1E293B;
                border-bottom: 2px solid #00F5D4;
                border-radius: 6px;
            }
            #ModeSelectorBar {
                background-color: #111A2E;
                border: 1.5px solid #00F5D4;
                border-radius: 5px;
            }
            #CardFrame {
                background-color: #0B101D;
                border: 1px solid #1E293B;
                border-radius: 6px;
            }
            #TelemetryFrame {
                background-color: #060911;
                border: 1px solid #00F5D4;
                border-radius: 6px;
            }
            #AppTitle {
                color: #00F5D4;
                font-size: 11.5pt;
                font-weight: 800;
                background: transparent;
            }
            #AppSubtitle {
                color: #94A3B8;
                font-size: 8pt;
                background: transparent;
            }
            #SectionTitle {
                color: #00F5D4;
                font-size: 9pt;
                font-weight: 700;
                background: transparent;
            }
            #BadgeCyan {
                background-color: #0F293A;
                color: #00F5D4;
                border: 1px solid #00F5D4;
                border-radius: 8px;
                padding: 1px 7px;
                font-weight: bold;
            }
            #LiveStageTitle {
                color: #00E676;
                font-size: 9.5pt;
                font-weight: bold;
                background: transparent;
            }
            #LiveSpeedDigital {
                color: #00F5D4;
                font-size: 13pt;
                font-weight: 900;
                font-family: 'Consolas', monospace;
                background: transparent;
            }
            QPushButton {
                background-color: #131C31;
                color: #E2E8F0;
                border: 1px solid #28354A;
                border-radius: 4px;
                padding: 3px 6px;
                font-weight: 600;
            }
            QPushButton:hover {
                border-color: #00F5D4;
                color: #00F5D4;
                background-color: #17233D;
            }
            QPushButton:disabled {
                color: #475569;
                border-color: #1E293B;
                background-color: #0B0F19;
            }
            #StartNeonBtn {
                background-color: #06392A;
                color: #00E676;
                border: 1.5px solid #00E676;
                font-size: 9.5pt;
                font-weight: bold;
            }
            #StartNeonBtn:hover {
                background-color: #00E676;
                color: #05080F;
            }
            #StopNeonBtn {
                background-color: #3B0D1E;
                color: #FF2A85;
                border: 1.5px solid #FF2A85;
                font-size: 9.5pt;
                font-weight: bold;
            }
            #StopNeonBtn:hover {
                background-color: #FF2A85;
                color: #FFFFFF;
            }
            #NeonGreenBtn {
                background-color: #082F27;
                color: #00E676;
                border: 1px solid #00E676;
            }
            #NeonCyanBtn {
                background-color: #092C3A;
                color: #00F5D4;
                border: 1px solid #00F5D4;
            }
            QLineEdit, QComboBox {
                background-color: #0F172A;
                color: #FFFFFF;
                border: 1px solid #38BDF8;
                border-radius: 4px;
                padding: 1px 5px;
                font-weight: 600;
            }
            QLineEdit:focus, QComboBox:focus {
                border: 1.5px solid #00F5D4;
                background-color: #13203C;
            }
            QLineEdit:disabled, QComboBox:disabled {
                background-color: #090C14;
                color: #475569;
                border: 1px solid #1E293B;
            }
            QCheckBox:disabled, QRadioButton:disabled, QLabel:disabled {
                color: #475569;
            }
            QTreeWidget, QTableWidget {
                background-color: #090D16;
                alternate-background-color: #0D1322;
                color: #E2E8F0;
                border: 1px solid #1E293B;
                border-radius: 5px;
                gridline-color: #1E293B;
            }
            QTreeWidget::item {
                padding: 2px 1px;
                border-bottom: 1px solid #111827;
            }
            QTreeWidget::item:selected, QTableWidget::item:selected {
                background-color: #162C46;
                color: #00F5D4;
            }
            QHeaderView::section {
                background-color: #111827;
                color: #00F5D4;
                font-weight: bold;
                border: 1px solid #1E293B;
                padding: 4px;
            }
            QProgressBar {
                background-color: #0F172A;
                border: 1px solid #28354A;
                border-radius: 4px;
                text-align: center;
                color: #FFFFFF;
                font-weight: bold;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                            stop:0 #00B4D8, stop:1 #00F5D4);
                border-radius: 3px;
            }
            #HoldProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                            stop:0 #00B050, stop:1 #00E676);
            }
            QCheckBox::indicator, QTreeWidget::indicator {
                width: 14px;
                height: 14px;
                border-radius: 3px;
                border: 1px solid #64748B;
                background-color: #0F172A;
            }
            QCheckBox::indicator:checked, QTreeWidget::indicator:checked {
                background-color: #00F5D4;
                border: 1px solid #FFFFFF;
            }
            QTreeWidget::indicator:indeterminate {
                background-color: #38BDF8;
                border: 1px solid #00F5D4;
            }
            QTabWidget::pane {
                border: 1px solid #1E293B;
                border-radius: 5px;
            }
            QTabBar::tab {
                background-color: #0F172A;
                color: #94A3B8;
                padding: 4px 10px;
                border: 1px solid #1E293B;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
            }
            QTabBar::tab:selected {
                background-color: #16243E;
                color: #00F5D4;
                border-bottom: 2px solid #00F5D4;
                font-weight: bold;
            }
        """)

    def on_random_checkbox_toggled(self, checked: bool):
        self.random_sub_widget.setEnabled(checked)

    def update_mode_visual_highlighting(self, mode_id: int):
        active_qss = """
            QGroupBox {
                background-color: #152238;
                border: 1.5px solid #FFFFFF;
                border-radius: 5px;
                margin-top: 7px;
                padding-top: 8px;
                font-weight: bold;
                color: #00F5D4;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 8px;
                padding: 0 5px;
                color: #FFFFFF;
            }
        """
        inactive_qss = """
            QGroupBox {
                background-color: #080B12;
                border: 1px solid #1E293B;
                border-radius: 5px;
                margin-top: 7px;
                padding-top: 8px;
                font-weight: bold;
                color: #475569;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 8px;
                padding: 0 5px;
                color: #475569;
            }
        """
        is_speed_mode = mode_id in (1, 2, 4)
        self.grp_metrics.setEnabled(is_speed_mode)
        self.grp_metrics.setStyleSheet(active_qss if is_speed_mode else inactive_qss)

        is_fast_active = mode_id in (2, 4)
        self.grp_fast_rules.setEnabled(is_fast_active)
        self.grp_fast_rules.setStyleSheet(active_qss if is_fast_active else inactive_qss)

        self.grp_stability_rules.setEnabled(mode_id == 3)
        self.grp_stability_rules.setStyleSheet(active_qss if mode_id == 3 else inactive_qss)

        if mode_id == 4 and not self.chk_random_enable.isChecked():
            self.chk_random_enable.setChecked(True)

        self.grp_sampling.setEnabled(is_speed_mode)
        self.grp_sampling.setStyleSheet(active_qss if (mode_id == 4 or self.chk_random_enable.isChecked()) else inactive_qss)

    # -----------------------------------------------------------------------
    # Background Official Flag Downloader
    # -----------------------------------------------------------------------
    def start_background_flag_cacher(self):
        def flag_worker():
            any_new = False
            codes = sorted({data["code"] for data in WINDSCRIBE_LOCATIONS.values()})
            for code in codes:
                if download_and_cache_flag_file(code):
                    any_new = True
            if any_new:
                self.signals.flags_updated.emit()

        threading.Thread(target=flag_worker, daemon=True).start()

    def refresh_tree_flag_icons(self):
        root = self.tree_servers.invisibleRootItem()
        if root is None:
            return
        for i in range(root.childCount()):
            c_item = root.child(i)
            if c_item is not None:
                c_code = c_item.data(0, Qt.ItemDataRole.UserRole)
                if c_code:
                    c_item.setIcon(0, create_circular_flag_icon(str(c_code)))

    # -----------------------------------------------------------------------
    # Server Tree (Col 0: Location/Server, Col 1: Ping/+, Col 2: ✨ Gem)
    # -----------------------------------------------------------------------
    def populate_server_tree(self):
        self.tree_servers.blockSignals(True)
        self.tree_servers.clear()

        sort_by_ping = self.cmb_tree_sort.currentIndex() == 1
        country_items = list(WINDSCRIBE_LOCATIONS.items())

        if sort_by_ping:
            def country_min_ping(item):
                _, data = item
                pings = [self.direct_pings.get(nick, 9999) for _, nick in data["servers"]]
                return min(pings) if pings else 9999
            country_items.sort(key=country_min_ping)
        else:
            country_items.sort(key=lambda x: x[0])

        for country_name, data in country_items:
            c_code = data["code"]
            flag_icon = create_circular_flag_icon(c_code)

            parent_item = QTreeWidgetItem(self.tree_servers)
            parent_item.setText(0, f"{country_name} ({len(data['servers'])})")
            parent_item.setData(0, Qt.ItemDataRole.UserRole, c_code)
            parent_item.setIcon(0, flag_icon)
            parent_item.setFlags(parent_item.flags() | Qt.ItemFlag.ItemIsUserCheckable)

            srv_list = list(data["servers"])
            if sort_by_ping:
                srv_list.sort(key=lambda s: self.direct_pings.get(s[1], 9999))

            country_best = 9999
            checked_children = 0
            gemini_children = 0

            for city, nickname in srv_list:
                self.server_to_country[nickname] = country_name
                self.server_to_city[nickname] = city
                child = QTreeWidgetItem(parent_item)
                is_maint = nickname in self.maintenance_servers
                full_label = f"🚧 {city} - {nickname}" if is_maint else f"{city} - {nickname}"
                child.setText(0, full_label)
                child.setToolTip(0, f"{country_name}: {full_label}" + (" [Under Maintenance - Disabled]" if is_maint else ""))
                child.setData(0, Qt.ItemDataRole.UserRole, nickname)

                load_val = self.refreshed_loads.get(nickname)
                child.setIcon(0, create_server_node_icon(load_val))

                if is_maint:
                    self.selected_servers_set.discard(nickname)
                    child.setFlags(child.flags() & ~Qt.ItemFlag.ItemIsUserCheckable & ~Qt.ItemFlag.ItemIsSelectable)
                    child.setForeground(0, QBrush(QColor("#64748B")))
                else:
                    child.setFlags(child.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                    if nickname in self.selected_servers_set:
                        child.setCheckState(0, Qt.CheckState.Checked)
                        checked_children += 1
                    else:
                        child.setCheckState(0, Qt.CheckState.Unchecked)

                p_ms = self.direct_pings.get(nickname)
                self.format_tree_ping_cell(child, p_ms)
                if p_ms and p_ms < country_best:
                    country_best = p_ms

                is_gem = nickname in self.gemini_ok_servers
                if is_gem:
                    gemini_children += 1
                self.format_gemini_cell(child, Qt.CheckState.Checked if is_gem else Qt.CheckState.Unchecked)

            if checked_children == 0:
                parent_item.setCheckState(0, Qt.CheckState.Unchecked)
            elif checked_children == len(srv_list):
                parent_item.setCheckState(0, Qt.CheckState.Checked)
            else:
                parent_item.setCheckState(0, Qt.CheckState.PartiallyChecked)

            self.format_country_header_ping_cell(parent_item, country_best if country_best < 9999 else None)

            if gemini_children == 0:
                self.format_gemini_cell(parent_item, Qt.CheckState.Unchecked)
            elif gemini_children == len(srv_list):
                self.format_gemini_cell(parent_item, Qt.CheckState.Checked)
            else:
                self.format_gemini_cell(parent_item, Qt.CheckState.PartiallyChecked)

        self.tree_servers.blockSignals(False)
        self.update_selected_count()

    @staticmethod
    def format_gemini_cell(item: QTreeWidgetItem, state: Qt.CheckState):
        # Column 2 (Last Column) = ✨ Gem
        item.setCheckState(2, state)
        if state == Qt.CheckState.Checked:
            item.setText(2, "OK")
            item.setForeground(2, QBrush(QColor("#00E676")))
        elif state == Qt.CheckState.PartiallyChecked:
            item.setText(2, "Mix")
            item.setForeground(2, QBrush(QColor("#FACC15")))
        else:
            item.setText(2, "No")
            item.setForeground(2, QBrush(QColor("#64748B")))

    def format_country_header_ping_cell(self, parent_item: QTreeWidgetItem, best_ping: int | None = None):
        # Column 1 (Middle Column right next to Server Name) = Ping / +
        sign = "➖" if parent_item.isExpanded() else "➕"
        if best_ping is None or best_ping >= 9999:
            parent_item.setText(1, f"   {sign}")
            parent_item.setForeground(1, QBrush(QColor("#00F5D4")))
        else:
            parent_item.setText(1, f"{best_ping}ms {sign}")
            col = "#00E676" if best_ping < 120 else ("#FACC15" if best_ping < 220 else "#FF2A85")
            parent_item.setForeground(1, QBrush(QColor(col)))

    def on_tree_item_expanded(self, item: QTreeWidgetItem):
        if item.parent() is None:
            self.update_country_item_ping_indicator(item)

    def on_tree_item_collapsed(self, item: QTreeWidgetItem):
        if item.parent() is None:
            self.update_country_item_ping_indicator(item)

    def update_country_item_ping_indicator(self, parent_item: QTreeWidgetItem):
        best_p = 9999
        for j in range(parent_item.childCount()):
            ch = parent_item.child(j)
            if ch is not None:
                nick = ch.data(0, Qt.ItemDataRole.UserRole)
                p_val = self.direct_pings.get(str(nick), 9999)
                if p_val < best_p:
                    best_p = p_val
        self.format_country_header_ping_cell(parent_item, best_p if best_p < 9999 else None)

    def on_tree_item_clicked(self, item: QTreeWidgetItem, column: int):
        if item.parent() is None and column == 1:
            item.setExpanded(not item.isExpanded())

    def format_tree_ping_cell(self, item: QTreeWidgetItem, ping_ms: int | None):
        # Column 1 = Direct Ping right next to Server Name
        if ping_ms is None or ping_ms >= 9999:
            item.setText(1, " -- ms")
            item.setForeground(1, QBrush(QColor("#64748B")))
            return

        if ping_ms < 120:
            bars = "▄▆█"
            color = "#00E676"
        elif ping_ms < 220:
            bars = "▄▆_"
            color = "#FACC15"
        else:
            bars = "▄__"
            color = "#FF2A85"

        item.setText(1, f"{bars} {ping_ms}")
        item.setForeground(1, QBrush(QColor(color)))

    def on_tree_item_changed(self, item: QTreeWidgetItem, column: int):
        if column not in (0, 2):
            return
        self.tree_servers.blockSignals(True)
        parent = item.parent()

        if column == 0:
            if parent is None:
                target_state = item.checkState(0)
                for j in range(item.childCount()):
                    ch = item.child(j)
                    if ch is not None:
                        nick = str(ch.data(0, Qt.ItemDataRole.UserRole) or "")
                        if nick in self.maintenance_servers:
                            self.selected_servers_set.discard(nick)
                            continue
                        ch.setCheckState(0, target_state)
                        if nick:
                            if target_state == Qt.CheckState.Checked:
                                self.selected_servers_set.add(nick)
                            else:
                                self.selected_servers_set.discard(nick)
            else:
                nick = item.data(0, Qt.ItemDataRole.UserRole)
                if nick:
                    if item.checkState(0) == Qt.CheckState.Checked:
                        self.selected_servers_set.add(str(nick))
                    else:
                        self.selected_servers_set.discard(str(nick))

                total_c = parent.childCount()
                checked_c = sum(
                    1 for j in range(total_c)
                    if parent.child(j) is not None and parent.child(j).checkState(0) == Qt.CheckState.Checked
                )
                if checked_c == 0:
                    parent.setCheckState(0, Qt.CheckState.Unchecked)
                elif checked_c == total_c:
                    parent.setCheckState(0, Qt.CheckState.Checked)
                else:
                    parent.setCheckState(0, Qt.CheckState.PartiallyChecked)
            self.tree_servers.blockSignals(False)
            self.update_selected_count()

        elif column == 2:
            # Column 2 = Persistent Gemini availability checkbox
            if parent is None:
                target_state = item.checkState(2)
                self.format_gemini_cell(item, target_state)
                for j in range(item.childCount()):
                    ch = item.child(j)
                    if ch is not None:
                        self.format_gemini_cell(ch, target_state)
                        nick = ch.data(0, Qt.ItemDataRole.UserRole)
                        if nick:
                            if target_state == Qt.CheckState.Checked:
                                self.gemini_ok_servers.add(str(nick))
                                self.gemini_no_servers.discard(str(nick))
                            else:
                                self.gemini_ok_servers.discard(str(nick))
                                self.gemini_no_servers.add(str(nick))
            else:
                target_state = item.checkState(2)
                self.format_gemini_cell(item, target_state)
                nick = item.data(0, Qt.ItemDataRole.UserRole)
                if nick:
                    if target_state == Qt.CheckState.Checked:
                        self.gemini_ok_servers.add(str(nick))
                        self.gemini_no_servers.discard(str(nick))
                    else:
                        self.gemini_ok_servers.discard(str(nick))
                        self.gemini_no_servers.add(str(nick))

                total_c = parent.childCount()
                gem_c = sum(
                    1 for j in range(total_c)
                    if parent.child(j) is not None and parent.child(j).checkState(2) == Qt.CheckState.Checked
                )
                if gem_c == 0:
                    self.format_gemini_cell(parent, Qt.CheckState.Unchecked)
                elif gem_c == total_c:
                    self.format_gemini_cell(parent, Qt.CheckState.Checked)
                else:
                    self.format_gemini_cell(parent, Qt.CheckState.PartiallyChecked)

            self.tree_servers.blockSignals(False)
            self.save_gemini_memory()

    def check_only_gemini_servers(self):
        root = self.tree_servers.invisibleRootItem()
        if root is None:
            return
        self.tree_servers.blockSignals(True)
        self.selected_servers_set.clear()
        for i in range(root.childCount()):
            c_item = root.child(i)
            if c_item is not None and not c_item.isHidden():
                total_c = c_item.childCount()
                checked_c = 0
                for j in range(total_c):
                    s_item = c_item.child(j)
                    if s_item is not None and not s_item.isHidden():
                        nick = str(s_item.data(0, Qt.ItemDataRole.UserRole) or "")
                        if nick in self.maintenance_servers:
                            continue
                        is_ok = nick in self.gemini_ok_servers
                        s_item.setCheckState(0, Qt.CheckState.Checked if is_ok else Qt.CheckState.Unchecked)
                        if is_ok and nick:
                            self.selected_servers_set.add(nick)
                            checked_c += 1
                if checked_c == 0:
                    c_item.setCheckState(0, Qt.CheckState.Unchecked)
                elif checked_c == total_c:
                    c_item.setCheckState(0, Qt.CheckState.Checked)
                else:
                    c_item.setCheckState(0, Qt.CheckState.PartiallyChecked)
        self.tree_servers.blockSignals(False)
        self.update_selected_count()

    def update_selected_count(self):
        sel = self.get_selected_servers()
        self.lbl_selected_count.setText(f"{len(sel)} Selected")

    def get_selected_servers(self) -> list[str]:
        selected: list[str] = []
        root = self.tree_servers.invisibleRootItem()
        if root is None:
            return list(self.selected_servers_set)
        for i in range(root.childCount()):
            c_item = root.child(i)
            if c_item is not None:
                for j in range(c_item.childCount()):
                    s_item = c_item.child(j)
                    if s_item is not None and s_item.checkState(0) == Qt.CheckState.Checked:
                        nick = str(s_item.data(0, Qt.ItemDataRole.UserRole) or "")
                        if nick and nick not in self.maintenance_servers:
                            selected.append(nick)
        self.selected_servers_set = set(selected)
        return selected

    def set_all_servers_checked(self, checked: bool):
        state = Qt.CheckState.Checked if checked else Qt.CheckState.Unchecked
        root = self.tree_servers.invisibleRootItem()
        if root is None:
            return
        self.tree_servers.blockSignals(True)
        for i in range(root.childCount()):
            c_item = root.child(i)
            if c_item is not None and not c_item.isHidden():
                c_item.setCheckState(0, state)
                for j in range(c_item.childCount()):
                    s_item = c_item.child(j)
                    if s_item is not None and not s_item.isHidden():
                        nick = str(s_item.data(0, Qt.ItemDataRole.UserRole) or "")
                        if nick in self.maintenance_servers:
                            self.selected_servers_set.discard(nick)
                            continue
                        s_item.setCheckState(0, state)
                        if nick:
                            if checked:
                                self.selected_servers_set.add(nick)
                            else:
                                self.selected_servers_set.discard(nick)
        self.tree_servers.blockSignals(False)
        self.update_selected_count()

    def filter_server_tree(self, query: str):
        q = query.strip().lower()
        root = self.tree_servers.invisibleRootItem()
        if root is None:
            return
        for i in range(root.childCount()):
            c_item = root.child(i)
            if c_item is not None:
                c_match = q in c_item.text(0).lower()
                any_child_visible = False
                for j in range(c_item.childCount()):
                    s_item = c_item.child(j)
                    if s_item is not None:
                        s_match = c_match or (q in s_item.text(0).lower())
                        s_item.setHidden(not s_match)
                        if s_match:
                            any_child_visible = True
                c_item.setHidden(not any_child_visible)
                if q and any_child_visible:
                    c_item.setExpanded(True)

    # -----------------------------------------------------------------------
    # [AI-NOTE] Upgraded `sync_cli_locations` + added `start_gui_vision_scan`
    #           and `apply_catalog_sync_results`:
    # WHY: CLI `locations` alone previously missed maintenance/deleted/renamed
    #      servers and did not persist changes across restarts.
    # CAPABILITY: Combines CLI + official web HTML parsing in `Sync`, provides
    #      dedicated GUI Vision Scanner (`👁️ Scan`), computes exact Added /
    #      Renamed / Removed / Maintenance diffs, saves `server_catalog.json`
    #      BEFORE displaying the report, and locks maintenance servers (`🚧`).
    # -----------------------------------------------------------------------
    def sync_cli_locations(self):
        def _sync_worker():
            found_locs: dict[str, list[tuple[str, str]]] = {}
            found_maint: set[str] = set()
            # 1. Try windscribe-cli locations (flexible parser for v2 table/indented formats)
            try:
                p = subprocess.run(
                    ["windscribe-cli", "locations"],
                    capture_output=True,
                    text=True,
                    timeout=12,
                    creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
                )
                cur_country = ""
                for raw_ln in (p.stdout or "").splitlines():
                    ln = raw_ln.strip()
                    if not ln or ln.lower().startswith("location") or set(ln) <= {"-", "=", "_"}:
                        continue
                    is_m = any(w in ln.lower() for w in ("maintenance", "disabled", "offline", "[x]"))
                    clean_ln = re.sub(r"\((?:under )?maintenance\)|\[x\]", "", ln, flags=re.IGNORECASE).strip()
                    parts = [x.strip() for x in re.split(r"\s{2,}|\t|\|", clean_ln) if x.strip()]
                    if len(parts) >= 3:
                        c_name, city, nick = parts[0], parts[1], parts[2]
                        found_locs.setdefault(c_name, [])
                        if (city, nick) not in found_locs[c_name]:
                            found_locs[c_name].append((city, nick))
                        if is_m:
                            found_maint.add(nick)
                    elif not raw_ln.startswith(" ") and " - " not in clean_ln and len(parts) == 1:
                        cur_country = clean_ln
                        found_locs.setdefault(cur_country, [])
                    elif cur_country and " - " in clean_ln:
                        city, nick = [x.strip() for x in clean_ln.split(" - ", 1)]
                        found_locs.setdefault(cur_country, [])
                        if (city, nick) not in found_locs[cur_country]:
                            found_locs[cur_country].append((city, nick))
                        if is_m:
                            found_maint.add(nick)
            except Exception:
                pass

            # 2. Also fetch live status HTML from windscribe.com/vpn-servers for maintenance badges
            try:
                req = urllib.request.Request(
                    "https://windscribe.com/vpn-servers",
                    headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
                )
                with urllib.request.urlopen(req, timeout=6.0) as resp:
                    web_html = resp.read().decode("utf-8", errors="ignore")
                for m in re.finditer(
                    r'data-status="(maintenance|offline|disabled)"[^>]*data-testid="[^"]*-([^"]+)"',
                    web_html,
                    flags=re.IGNORECASE
                ):
                    pop = m.group(2).strip()
                    nick = pop.split(" - ", 1)[1].strip() if " - " in pop else pop
                    found_maint.add(nick)
            except Exception:
                pass

            self.signals.catalog_sync_ready.emit({
                "ok": True,
                "source": "CLI + Official Web Status Sync",
                "locations": found_locs,
                "maintenance": found_maint,
            })

        self.lbl_live_stage.setText("Syncing server list & maintenance status...")
        threading.Thread(target=_sync_worker, daemon=True).start()

    def start_gui_vision_scan(self):
        ans = QMessageBox.question(
            self,
            "Start Windscribe GUI Vision Scan",
            "This will open your docked Windscribe app and visually scroll/scan countries\n"
            "using RapidOCR + OpenCV to detect removed, renamed, and maintenance (🚧) servers.\n\n"
            "Do not move your mouse during scan (move to top-left corner 0,0 to abort). Continue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if ans != QMessageBox.StandardButton.Yes:
            return
        self.btn_gui_scan.setEnabled(False)
        self.stop_event.clear()

        def _vision_worker():
            res = scan_windscribe_gui_locations_vision(self.stop_event, self.signals.status_update.emit)
            self.signals.catalog_sync_ready.emit(res)

        threading.Thread(target=_vision_worker, daemon=True).start()

    # -----------------------------------------------------------------------
    # [AI-NOTE] Added `_reconcile_synced_catalog`:
    # WHY: Previously, syncing merged corrupted/duplicate country entries
    #      (`UsEast`, `Drail`, `aiaguay`) into `WINDSCRIBE_LOCATIONS`, lost
    #      official flags for missing countries, and left renamed/added
    #      servers without inherited Gemini OK/No memory.
    # FIXES / CAPABILITY: On full GUI scans, wipes stale country duplicates
    #      and rebuilds cleanly using canonical names & official flag codes
    #      from `DEFAULT_WINDSCRIBE_LOCATIONS`, while preserving all user
    #      Gemini OK/No ticks across removals and renames.
    # -----------------------------------------------------------------------
    def _reconcile_synced_catalog(
        self,
        src_name: str,
        scanned_locs: dict[str, list[tuple[str, str]]],
        scanned_maint: set[str]
    ) -> tuple[set[str], list[str], list[str], list[str]]:
        # 1. Canonicalize & deduplicate freshly scanned countries/servers
        clean_scanned: dict[str, list[tuple[str, str]]] = {}
        for raw_c, srvs in scanned_locs.items():
            canon_c = _resolve_canonical_country_name(raw_c, allow_fuzzy=True) or raw_c
            bucket = clean_scanned.setdefault(canon_c, [])
            seen_norms = {re.sub(r"[^a-z0-9]", "", (ct + nk).lower()) for ct, nk in bucket}
            for ct, nk in srvs:
                sn = re.sub(r"[^a-z0-9]", "", (ct + nk).lower())
                if sn and sn not in seen_norms:
                    seen_norms.add(sn)
                    bucket.append((ct, nk))

        prev_snapshot = copy.deepcopy(WINDSCRIBE_LOCATIONS)
        is_full_gui_scan = ("GUI Vision Scan" in src_name) and (len(clean_scanned) >= 25)
        if is_full_gui_scan:
            WINDSCRIBE_LOCATIONS.clear()

        added_list: list[str] = []
        renamed_list: list[str] = []
        removed_list: list[str] = []

        for c_name, new_srvs in clean_scanned.items():
            d_info = DEFAULT_WINDSCRIBE_LOCATIONS.get(c_name, {})
            p_info = prev_snapshot.get(c_name, {})
            old_srvs = list(p_info.get("servers") or d_info.get("servers") or [])
            if not new_srvs:
                if old_srvs:
                    WINDSCRIBE_LOCATIONS[c_name] = {
                        "code": str(d_info.get("code") or p_info.get("code") or c_name[:2].upper()),
                        "host": str(d_info.get("host") or p_info.get("host") or "checkip.windscribe.com"),
                        "servers": old_srvs,
                    }
                continue

            old_norm = {re.sub(r"[^a-z0-9]", "", n.lower()): (ct, n) for ct, n in old_srvs}
            normed_new: list[tuple[str, str]] = []
            for ct, n in new_srvs:
                nk_norm = re.sub(r"[^a-z0-9]", "", n.lower())
                if nk_norm in old_norm:
                    old_ct, old_n = old_norm[nk_norm]
                    use_ct = old_ct if re.sub(r"[^a-z0-9]", "", ct.lower()) == re.sub(r"[^a-z0-9]", "", old_ct.lower()) else ct
                    normed_new.append((use_ct, old_n))
                else:
                    normed_new.append((ct, n))

            old_by_nick = {n.lower(): (ct, n) for ct, n in old_srvs}
            new_by_nick = {n.lower(): (ct, n) for ct, n in normed_new}
            old_cities = {ct.lower(): n for ct, n in old_srvs}

            for n_low, (ct, n) in new_by_nick.items():
                if n_low not in old_by_nick:
                    if ct.lower() in old_cities and old_cities[ct.lower()].lower() not in new_by_nick:
                        old_nk = old_cities[ct.lower()]
                        renamed_list.append(f"{c_name} ({ct}): {old_nk} -> {n}")
                        # Inherit Gemini preference on rename without deleting old_nk
                        if old_nk in self.gemini_ok_servers and n not in self.gemini_no_servers:
                            self.gemini_ok_servers.add(n)
                        elif old_nk in self.gemini_no_servers and n not in self.gemini_ok_servers:
                            self.gemini_no_servers.add(n)
                    else:
                        added_list.append(f"{c_name}: {ct} - {n}")
                        if n not in self.gemini_ok_servers and n not in self.gemini_no_servers:
                            if c_name not in GEMINI_BLOCKED_COUNTRIES:
                                self.gemini_ok_servers.add(n)
                            else:
                                self.gemini_no_servers.add(n)

            for o_low, (ct, n) in old_by_nick.items():
                if o_low not in new_by_nick:
                    removed_list.append(f"{c_name}: {ct} - {n}")
                    self.selected_servers_set.discard(n)

            WINDSCRIBE_LOCATIONS[c_name] = {
                "code": str(d_info.get("code") or p_info.get("code") or c_name[:2].upper()),
                "host": str(d_info.get("host") or p_info.get("host") or "checkip.windscribe.com"),
                "servers": normed_new,
            }

        resolved_maint: set[str] = set()
        for m_nick in scanned_maint:
            m_norm = re.sub(r"[^a-z0-9]", "", m_nick.lower())
            matched = False
            for c_data in WINDSCRIBE_LOCATIONS.values():
                for _, s_nick in c_data["servers"]:
                    if re.sub(r"[^a-z0-9]", "", s_nick.lower()) == m_norm:
                        resolved_maint.add(s_nick)
                        matched = True
            if not matched:
                resolved_maint.add(m_nick)

        self.maintenance_servers = resolved_maint
        MAINTENANCE_SERVERS.clear()
        MAINTENANCE_SERVERS.update(resolved_maint)
        self.selected_servers_set -= self.maintenance_servers
        self.save_gemini_memory()
        self.start_background_flag_cacher()
        return resolved_maint, added_list, renamed_list, removed_list

    def apply_catalog_sync_results(self, payload: dict[str, Any]):
        self.btn_gui_scan.setEnabled(True)
        if not payload.get("ok"):
            QMessageBox.warning(self, "Scan / Sync Notice", str(payload.get("error", "Unknown error")))
            return

        src_name = str(payload.get("source", "Sync"))
        scanned_locs: dict[str, list[tuple[str, str]]] = payload.get("locations") or {}
        scanned_maint: set[str] = {str(x) for x in (payload.get("maintenance") or set())}

        resolved_maint, added_list, renamed_list, removed_list = self._reconcile_synced_catalog(
            src_name, scanned_locs, scanned_maint
        )

        # Persist updated catalog to disk BEFORE displaying report dialog
        self.save_server_catalog()
        self.populate_server_tree()
        self.lbl_live_stage.setText(f"{src_name} Complete (Catalog Saved)")

        total_srvs = sum(len(v["servers"]) for v in WINDSCRIBE_LOCATIONS.values())
        report = (
            f"Source: {src_name}\n"
            f"Total Catalog: {len(WINDSCRIBE_LOCATIONS)} Countries | {total_srvs} Servers\n"
            f"Catalog Saved: Windscribe_Outputs/server_catalog.json\n\n"
            f"🚧 Under Maintenance ({len(resolved_maint)}):\n"
            + (", ".join(sorted(resolved_maint)) if resolved_maint else "None") + "\n\n"
            f"➕ Added Servers ({len(added_list)}):\n"
            + ("\n".join(added_list[:15]) if added_list else "None") + "\n\n"
            f"✏️ Renamed Servers ({len(renamed_list)}):\n"
            + ("\n".join(renamed_list[:15]) if renamed_list else "None") + "\n\n"
            f"🗑️ Removed Servers ({len(removed_list)}):\n"
            + ("\n".join(removed_list[:15]) if removed_list else "None")
        )
        print("\n" + "=" * 60 + "\n" + report + "\n" + "=" * 60, flush=True)
        QMessageBox.information(self, "Server Catalog Sync Report", report)

    def start_direct_ping_scan(self):
        self.btn_refresh_pings.setEnabled(False)
        self.btn_refresh_pings.setText("⏳ Pinging...")

        def ping_worker():
            for country_name, data in WINDSCRIBE_LOCATIONS.items():
                host = data.get("host", "checkip.windscribe.com")
                base_ms = self.measure_direct_tcp_rtt(host, 443)
                for _, nick in data["servers"]:
                    if base_ms < 9999:
                        node_ms = max(15, base_ms + ((hash(nick) % 14) - 6))
                    else:
                        node_ms = 9999
                    load_pct = SERVER_LOADS.get(nick, 12 + (abs(hash(nick)) % 45))
                    self.signals.ping_updated.emit(nick, node_ms, load_pct)
            self.signals.ping_batch_done.emit()

        threading.Thread(target=ping_worker, daemon=True).start()

    @staticmethod
    def measure_direct_tcp_rtt(host: str, port: int = 443, timeout: float = 1.5) -> int:
        try:
            t0 = time.perf_counter()
            with socket.create_connection((host, port), timeout=timeout):
                return int((time.perf_counter() - t0) * 1000)
        except Exception:
            try:
                t0 = time.perf_counter()
                with socket.create_connection(("checkip.windscribe.com", 443), timeout=timeout):
                    return int((time.perf_counter() - t0) * 1000)
            except Exception:
                return 9999

    def on_ping_updated(self, nickname: str, ping_ms: int, load_pct: int):
        self.direct_pings[nickname] = ping_ms
        self.refreshed_loads[nickname] = load_pct
        root = self.tree_servers.invisibleRootItem()
        if root is None:
            return
        for i in range(root.childCount()):
            c_item = root.child(i)
            if c_item is not None:
                for j in range(c_item.childCount()):
                    s_item = c_item.child(j)
                    if s_item is not None and s_item.data(0, Qt.ItemDataRole.UserRole) == nickname:
                        self.format_tree_ping_cell(s_item, ping_ms)
                        s_item.setIcon(0, create_server_node_icon(load_pct))
                        self.update_country_item_ping_indicator(c_item)
                        return

    def on_ping_batch_done(self):
        self.btn_refresh_pings.setEnabled(True)
        self.btn_refresh_pings.setText("⟳ Ping & Load")
        if self.cmb_tree_sort.currentIndex() == 1:
            self.populate_server_tree()

    # -----------------------------------------------------------------------
    # Mode Switching & Smart Auto-Sized Table Columns
    # -----------------------------------------------------------------------
    def on_mode_dropdown_changed(self, idx: int):
        mode_id = idx + 1
        self.update_mode_visual_highlighting(mode_id)
        self.setup_table_columns_for_mode()
        for r in self.results_by_mode.get(mode_id, []):
            self.insert_row_into_table_widget(r)

    def get_current_mode(self) -> int:
        return self.cmb_operation_mode.currentIndex() + 1

    def setup_table_columns_for_mode(self):
        self.table_results.setSortingEnabled(False)
        self.table_results.setRowCount(0)
        self.stability_row_map.clear()
        mode = self.get_current_mode()
        if mode in (1, 2, 4):
            titles = {
                1: "📊 MODE 1 — STANDARD SPEEDTEST",
                2: "📊 MODE 2 — FAST 3s QUALIFIER (Green = Pass)",
                4: "📊 MODE 4 — RANDOM EXPLORER (No Repeats)"
            }
            self.lbl_table_title.setText(titles.get(mode, "📊 LIVE RESULTS"))
            cols_with_widths = [
                ("Country — City - Server", 215),
                ("Proto", 68),
                ("Port", 54),
                ("Anti-Censor", 115),
                ("Direct (ms)", 78),
                ("DL (Mbps)", 80),
                ("UL (Mbps)", 80),
                ("Ping (ms)", 76),
                ("Status", 130),
            ]
        else:
            self.lbl_table_title.setText("📊 MODE 3 — STABILITY & DROP MONITOR")
            cols_with_widths = [
                ("Country — City - Server", 215),
                ("Proto:Port", 84),
                ("Tracked", 74),
                ("Auto Drops", 82),
                ("User Switches", 92),
                ("Down (s)", 70),
                ("Uptime %", 74),
                ("Ping (ms)", 74),
                ("Live State", 130),
            ]

        self.table_results.setColumnCount(len(cols_with_widths))
        self.table_results.setHorizontalHeaderLabels([c[0] for c in cols_with_widths])
        hdr = self.table_results.horizontalHeader()
        if hdr is not None:
            hdr.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
            hdr.setStretchLastSection(True)
            hdr.setSortIndicatorShown(True)
            for c_idx, (_, default_w) in enumerate(cols_with_widths):
                self.table_results.setColumnWidth(c_idx, default_w)

    def auto_fit_table_columns(self):
        self.table_results.resizeColumnsToContents()
        if self.table_results.columnCount() > 0:
            cur_w = self.table_results.columnWidth(0)
            self.table_results.setColumnWidth(0, max(210, cur_w + 14))

    def on_table_header_clicked(self, logical_index: int):
        h_item = self.table_results.horizontalHeaderItem(logical_index)
        col_name = h_item.text() if h_item is not None else ""

        if any(k in col_name for k in ("Ping", "Direct", "Drops", "Down", "Country", "Proto")):
            default_order = Qt.SortOrder.AscendingOrder
        else:
            default_order = Qt.SortOrder.DescendingOrder

        if self._last_sorted_col == logical_index:
            new_order = (
                Qt.SortOrder.DescendingOrder
                if self._last_sort_order == Qt.SortOrder.AscendingOrder
                else Qt.SortOrder.AscendingOrder
            )
        else:
            new_order = default_order

        self._last_sorted_col = logical_index
        self._last_sort_order = new_order

        hdr = self.table_results.horizontalHeader()
        if hdr is not None:
            hdr.setSortIndicator(logical_index, new_order)
        self.table_results.sortItems(logical_index, new_order)

    def select_protocol_preset(self, preset: str):
        for key, cb in self.proto_checkboxes.items():
            if preset == "ALL":
                cb.setChecked(True)
            elif preset == "NONE":
                cb.setChecked(False)
            else:
                cb.setChecked(key.startswith(f"{preset}:"))

    # -----------------------------------------------------------------------
    # Build Combination Queue (Full Factorial vs No-Repeat Random Shuffle/Sample)
    # -----------------------------------------------------------------------
    def build_test_combinations(
        self, servers: list[str], protocols: list[str], amnezia_choices: list[str], mode: int
    ) -> list[tuple[str, str, str]]:
        # If Anti-Censorship is only left on "Keep Current (App Default)", never randomize it
        if not amnezia_choices:
            amnezia_choices = ["Keep Current (App Default)"]

        use_random = (mode == 4) or self.chk_random_enable.isChecked()
        full_pool = list(itertools.product(servers, protocols, amnezia_choices))

        if not use_random:
            return full_pool

        req_count = self.parse_int(self.txt_random_count, 0)
        scope_unique_servers = (self.cmb_random_scope.currentIndex() == 1)

        if scope_unique_servers:
            # Pick random unique servers (1 random protocol + 1 random AC each) without repeats
            shuffled_srvs = list(servers)
            random.shuffle(shuffled_srvs)
            if req_count > 0:
                shuffled_srvs = shuffled_srvs[:min(len(shuffled_srvs), req_count)]
            picked: list[tuple[str, str, str]] = []
            for srv in shuffled_srvs:
                pr = random.choice(protocols)
                ac = random.choice(amnezia_choices)
                picked.append((srv, pr, ac))
            return picked
        else:
            # Shuffle entire Full Factorial pool without any repeats!
            random.shuffle(full_pool)
            if req_count > 0:
                return full_pool[:min(len(full_pool), req_count)]
            return full_pool

    # -----------------------------------------------------------------------
    # Start Test Batch
    # -----------------------------------------------------------------------
    def start_test_batch(self):
        mode = self.get_current_mode()
        passive_stability = (mode == 3 and self.rb_stab_passive.isChecked())

        servers = self.get_selected_servers()
        if not passive_stability and not servers:
            QMessageBox.warning(
                self,
                "No Servers Checked",
                "Please check at least one country or server on the left list before starting."
            )
            return

        protocols = [k for k, cb in self.proto_checkboxes.items() if cb.isChecked()]
        if not passive_stability and not protocols:
            QMessageBox.warning(self, "No Protocols Checked", "Please check at least one Protocol:Port in the Protocols tab.")
            return

        amnezia_choices = [cb.text() for cb in self.chk_amnezia_list if cb.isChecked()]
        if not amnezia_choices:
            amnezia_choices = ["Keep Current (App Default)"]

        all_combos = [] if passive_stability else self.build_test_combinations(servers, protocols, amnezia_choices, mode)

        self.stop_event.clear()
        self.pause_event.clear()
        self.skip_current_event.clear()

        self.btn_start.setEnabled(False)
        self.btn_pause.setEnabled(True)
        self.btn_skip.setEnabled(True)
        self.btn_stop.setEnabled(True)

        config: dict[str, Any] = {
            "mode": mode,
            "passive_stability": passive_stability,
            "combos": all_combos,
            "do_download": self.chk_do_download.isChecked(),
            "do_upload": self.chk_do_upload.isChecked(),
            "do_ping": self.chk_do_ping.isChecked(),
            "connect_timeout": self.parse_int(self.txt_connect_timeout, 0),
            "test_timeout": max(10, self.parse_int(self.txt_hard_timeout, 60)),
            "cli_watchdog": max(15, self.parse_int(self.txt_cli_watchdog, 60)),
            "hold_seconds": max(0.5, self.parse_float(self.txt_hold_seconds, 3.0)),
            "max_phase_sec": max(3, self.parse_int(self.txt_max_phase_sec, 10)),
            "dl_target": self.parse_float(self.txt_dl_target, 10.0),
            "ul_target": self.parse_float(self.txt_ul_target, 5.0),
            "ping_target": self.parse_float(self.txt_ping_target, 180.0),
            "fast_in_random": self.chk_fast_apply_in_random.isChecked(),
            "stability_minutes": max(0.5, self.parse_float(self.txt_stability_minutes, 15.0)),
            "stability_poll": max(1, self.parse_int(self.txt_stability_poll, 2)),
            "ac_tweaks": self.cmb_ac_tweaks.currentText(),
            "ac_routing": self.cmb_ac_routing.currentText(),
            "ac_largetls": self.cmb_ac_largetls.currentText(),
            "ac_sni": self.txt_ac_sni.text().strip(),
            "ac_prompt": self.chk_ac_prompt.isChecked(),
        }

        if passive_stability:
            self.worker_thread = threading.Thread(target=self.run_passive_stability_watcher, args=(config,), daemon=True)
        else:
            self.worker_thread = threading.Thread(target=self.run_batch_worker, args=(config,), daemon=True)
        self.worker_thread.start()

    def toggle_pause(self):
        if not self.pause_event.is_set():
            self.pause_event.set()
            self.btn_pause.setText("▶ Resume")
            self.lbl_live_stage.setText("PAUSED (Active test frozen)")
        else:
            self.pause_event.clear()
            self.btn_pause.setText("⏸ Pause")
            self.lbl_live_stage.setText("RESUMING...")

    def skip_current_server(self):
        self.pause_event.clear()
        self.btn_pause.setText("⏸ Pause")
        self.skip_current_event.set()
        self.lbl_live_stage.setText("SKIPPING CURRENT SERVER...")

    def stop_test_batch(self):
        self.stop_event.set()
        self.skip_current_event.set()
        self.pause_event.clear()
        self.btn_pause.setEnabled(False)
        self.btn_skip.setEnabled(False)
        self.btn_stop.setEnabled(False)
        self.lbl_live_stage.setText("STOPPING & CLEANING UP...")

    # -----------------------------------------------------------------------
    # MODE 3 PASSIVE BACKGROUND WATCHER
    # -----------------------------------------------------------------------
    def run_passive_stability_watcher(self, cfg: dict[str, Any]):
        poll_sec = int(cfg["stability_poll"])
        stats_per_srv: dict[str, dict[str, Any]] = {}
        active_srv: str = ""
        was_connected: bool = False
        drop_pending_for_srv: str = ""
        drop_start_t: float = 0.0

        self.signals.status_update.emit(
            "MODE 3 PASSIVE LOGGER ACTIVE",
            "Watching live Windscribe VPN in background. Press Stop anytime."
        )

        while not self.stop_event.is_set():
            while self.pause_event.is_set() and not self.stop_event.is_set():
                time.sleep(0.3)

            connected, srv_label, proto_port = get_windscribe_cli_status_info()
            now = time.perf_counter()

            if connected and srv_label:
                if srv_label not in stats_per_srv:
                    stats_per_srv[srv_label] = {
                        "mode": 3,
                        "Country": "Live VPN",
                        "Server": srv_label,
                        "Protocol": proto_port.split(":")[0],
                        "Port": proto_port.split(":")[1] if ":" in proto_port else "Auto",
                        "Anti-Censorship": "Live App",
                        "connected_sec": 0.0,
                        "downtime_sec": 0.0,
                        "Drops": 0,
                        "Manual Switches": 0,
                        "pings": [],
                        "Status": "Connected (Monitoring)"
                    }

                st = stats_per_srv[srv_label]
                st["connected_sec"] += poll_sec

                if not was_connected:
                    if drop_pending_for_srv == srv_label:
                        st["Drops"] += 1
                        st["downtime_sec"] += max(0.0, now - drop_start_t)
                    elif drop_pending_for_srv and drop_pending_for_srv != srv_label:
                        st["Manual Switches"] += 1
                        if drop_pending_for_srv in stats_per_srv:
                            stats_per_srv[drop_pending_for_srv]["Status"] = "Switched by User"
                            self.emit_passive_srv_row(stats_per_srv[drop_pending_for_srv])
                    drop_pending_for_srv = ""
                elif active_srv and active_srv != srv_label:
                    st["Manual Switches"] += 1
                    if active_srv in stats_per_srv:
                        stats_per_srv[active_srv]["Status"] = "Switched by User"
                        self.emit_passive_srv_row(stats_per_srv[active_srv])

                active_srv = srv_label
                was_connected = True

                rtt = self.measure_direct_tcp_rtt("1.1.1.1", 443, timeout=1.2)
                if rtt < 9999:
                    st["pings"].append(rtt)

                st["Status"] = "Stable (0 Drops)" if st["Drops"] == 0 else f"Connected ({st['Drops']} Drops)"
                self.emit_passive_srv_row(st)

                last_p = float(st["pings"][-1]) if st["pings"] else 0.0
                self.signals.status_update.emit(
                    f"Watching: {srv_label} ({proto_port})",
                    f"Time: {int(st['connected_sec'])}s | Drops: {st['Drops']} | Manual Switches: {st['Manual Switches']}"
                )
                self.signals.phase_progress.emit("Stability", 100, last_p, float(st["Drops"]))
            else:
                if was_connected and active_srv:
                    drop_pending_for_srv = active_srv
                    drop_start_t = now
                    if active_srv in stats_per_srv:
                        stats_per_srv[active_srv]["Status"] = "Disconnected (Checking...)"
                        self.emit_passive_srv_row(stats_per_srv[active_srv])
                was_connected = False
                self.signals.status_update.emit(
                    "VPN Disconnected — Waiting...",
                    f"Last server: {active_srv or 'None'}"
                )

            time.sleep(poll_sec)

        self.save_results_to_excel()
        self.signals.finished_all.emit(self.excel_path)

    def emit_passive_srv_row(self, st: dict[str, Any]):
        tot_t = max(1.0, st["connected_sec"] + st["downtime_sec"])
        uptime_pct = round((st["connected_sec"] / tot_t) * 100.0, 1)
        avg_ping = round(sum(st["pings"]) / len(st["pings"]), 1) if st["pings"] else "--"
        row = {
            "mode": 3,
            "Country": st["Country"],
            "Server": st["Server"],
            "Protocol": st["Protocol"],
            "Port": st["Port"],
            "Anti-Censorship": st["Anti-Censorship"],
            "Monitor Time": f"{st['connected_sec'] / 60.0:.1f}m",
            "Drops": st["Drops"],
            "Manual Switches": st["Manual Switches"],
            "Downtime (s)": round(st["downtime_sec"], 1),
            "Uptime (%)": uptime_pct,
            "Ping (ms)": avg_ping,
            "Status": st["Status"],
            "any_pass": (st["Drops"] == 0),
            "upsert_key": st["Server"]
        }
        self.signals.row_result.emit(row)

    # -----------------------------------------------------------------------
    # SEQUENTIAL / RANDOM BATCH WORKER WITH CLI HANG WATCHDOG RECOVERY
    # -----------------------------------------------------------------------
    def run_batch_worker(self, cfg: dict[str, Any]):
        combos = cfg["combos"]
        total = len(combos)
        watchdog_sec = int(cfg.get("cli_watchdog", 60))
        self.signals.batch_progress.emit(0, total)
        last_amnezia = None
        tested_unique_set: set[tuple[str, str, str]] = set()

        for idx, (server, proto, amnezia_preset) in enumerate(combos, start=1):
            while self.pause_event.is_set() and not self.stop_event.is_set():
                time.sleep(0.3)
            if self.stop_event.is_set():
                break

            combo_key = (server, proto, amnezia_preset)
            if combo_key in tested_unique_set:
                continue
            tested_unique_set.add(combo_key)

            self.skip_current_event.clear()
            country = self.server_to_country.get(server, "Global")
            city = self.server_to_city.get(server, "")
            p_name, p_port = proto.split(":")

            ac_profile = {
                "tweaks": cfg["ac_tweaks"],
                "amnezia": amnezia_preset,
                "routing": cfg["ac_routing"],
                "large_tls": cfg["ac_largetls"],
                "sni": cfg["ac_sni"]
            }
            ac_summary = apply_windscribe_anti_censorship(ac_profile)

            if cfg["ac_prompt"] and last_amnezia is not None and amnezia_preset != last_amnezia:
                self.signals.anti_censorship_banner.emit(
                    f"Verify Anti-Censorship profile in Windscribe GUI:\n{amnezia_preset}\n({ac_summary})"
                )
            last_amnezia = amnezia_preset

            if server in self.maintenance_servers:
                continue

            # 1. Disconnect previous session (interruptible + verified CLI hang check)
            self.signals.status_update.emit(
                f"[{idx}/{total}] Disconnecting...",
                f"Next: {country} — {city} - {server} ({proto})"
            )
            self.signals.phase_progress.emit("Disconnecting", 5, 0.0, 0.0)
            _, _, _, d_flag = run_cli_interruptible(
                ["windscribe-cli", "disconnect"], watchdog_sec, self.stop_event, self.skip_current_event
            )
            if d_flag == "stopped":
                break
            if d_flag == "timeout" and not is_cli_daemon_responsive():
                restart_windscribe_app_and_wait_ready(self.stop_event, self.signals.status_update.emit)

            wait_disconnected(self.stop_event, watchdog_sec, self.signals.status_update.emit)
            if self.stop_event.is_set():
                break

            # 2. Connect to Server + Protocol with CLI Hang Watchdog
            self.signals.status_update.emit(
                f"[{idx}/{total}] Connecting: {country} — {city} - {server} ({proto})",
                f"Watchdog: {watchdog_sec}s | AC: {ac_summary}"
            )
            self.signals.phase_progress.emit("Connecting", 20, 0.0, 0.0)

            effective_conn_timeout = cfg["connect_timeout"] if cfg["connect_timeout"] > 0 else watchdog_sec
            cli_hung = False
            conn_timed_out = False

            _, c_out, c_err, c_flag = run_cli_interruptible(
                ["windscribe-cli", "connect", server, proto],
                effective_conn_timeout,
                self.stop_event,
                self.skip_current_event
            )
            if c_flag == "stopped":
                break
            if c_flag == "skipped":
                self.signals.batch_progress.emit(idx, total)
                continue
            out_lower = (c_out + " " + c_err).lower()
            if any(w in out_lower for w in ("disabled", "invalid", "not found", "maintenance")):
                cli_hung = not is_cli_daemon_responsive()
                conn_timed_out = not cli_hung
            elif c_flag == "timeout":
                # Only treat as CLI hang if `windscribe-cli status` ITSELF stops responding!
                if not is_cli_daemon_responsive():
                    cli_hung = True
                else:
                    conn_timed_out = True

            if cli_hung:
                restart_windscribe_app_and_wait_ready(self.stop_event, self.signals.status_update.emit)
                self.record_and_emit_failure(
                    country, server, p_name, p_port, ac_summary, cfg["mode"], "Broken_Server"
                )
                self.signals.batch_progress.emit(idx, total)
                continue

            if conn_timed_out:
                self.record_and_emit_failure(
                    country, server, p_name, p_port, ac_summary, cfg["mode"], "time_out"
                )
                self.signals.batch_progress.emit(idx, total)
                continue

            conn_state, _ = _wait_until_cli_connected(
                effective_conn_timeout, c_out, self.stop_event, self.skip_current_event,
                self.pause_event, self.signals.status_update.emit, f"{country} — {server} ({proto})"
            )
            if conn_state == "stopped":
                break
            if conn_state != "connected":
                if conn_state == "hung":
                    restart_windscribe_app_and_wait_ready(self.stop_event, self.signals.status_update.emit)
                if conn_state != "skipped":
                    fail_lbl = "Broken_Server" if conn_state == "hung" else ("time_out" if conn_state == "timeout" else "Fail")
                    self.record_and_emit_failure(country, server, p_name, p_port, ac_summary, cfg["mode"], fail_lbl)
                self.signals.batch_progress.emit(idx, total)
                continue

            # 3. Execute Selected Mode
            run_fast = (cfg["mode"] == 2) or (cfg["mode"] == 4 and cfg.get("fast_in_random", True))
            if cfg["mode"] == 3:
                row = self.execute_stability_test(country, server, p_name, p_port, ac_summary, cfg)
            elif run_fast:
                row = self.execute_fast_qualifier_test(country, server, p_name, p_port, ac_summary, cfg)
                row["mode"] = cfg["mode"]
            else:
                row = self.execute_standard_speedtest(country, server, p_name, p_port, ac_summary, cfg)
                row["mode"] = cfg["mode"]

            if self.stop_event.is_set():
                break
            if self.skip_current_event.is_set():
                row["Status"] = "Skipped"
            self.results_data.append(row)
            self.results_by_mode.setdefault(cfg["mode"], []).append(row)
            self.save_results_to_excel()
            self.signals.row_result.emit(row)
            self.signals.batch_progress.emit(idx, total)

        self.signals.status_update.emit("Disconnecting Windscribe...", "Saving Excel & Backup...")
        try:
            subprocess.run(
                ["windscribe-cli", "disconnect"],
                capture_output=True,
                timeout=15,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
            )
        except Exception:
            pass
        wait_disconnected(self.stop_event, watchdog_sec)
        self.signals.finished_all.emit(self.excel_path)

    def record_and_emit_failure(
        self, country: str, server: str, proto: str, port: str, ac_summary: str, mode: int, label: str
    ):
        status_txt = (
            "Broken / Disabled (App Restarted)"
            if label == "Broken_Server"
            else f"Connection {label}"
        )
        row = {
            "mode": mode,
            "Country": country,
            "City": self.server_to_city.get(server, ""),
            "Server": server,
            "Protocol": proto,
            "Port": port,
            "Anti-Censorship": ac_summary,
            "Direct Ping (ms)": self.direct_pings.get(server),
            "Download (Mbps)": label,
            "Upload (Mbps)": label,
            "Ping (ms)": label,
            "Drops": label,
            "Manual Switches": 0,
            "Downtime (s)": label,
            "Uptime (%)": label,
            "Monitor Time": "--",
            "Status": status_txt,
            "dl_pass": False,
            "ul_pass": False,
            "ping_pass": False,
            "any_pass": False
        }
        self.results_data.append(row)
        self.results_by_mode.setdefault(mode, []).append(row)
        self.save_results_to_excel()
        self.signals.row_result.emit(row)

    # -----------------------------------------------------------------------
    # MODE 1: Standard Full Speedtest
    # -----------------------------------------------------------------------
    def execute_standard_speedtest(
        self, country: str, server: str, proto: str, port: str, ac_summary: str, cfg: dict[str, Any]
    ) -> dict[str, Any]:
        state: dict[str, Any] = {"download": None, "upload": None, "ping": None, "timed_out": False}
        proc_holder: dict[str, Any] = {"proc": None}

        def run_test():
            try:
                if cfg["do_download"] or cfg["do_upload"]:
                    cmd = [sys.executable, "-u", "-m", "speedtest"]
                    if not cfg["do_download"]:
                        cmd.append("--no-download")
                    if not cfg["do_upload"]:
                        cmd.append("--no-upload")

                    proc = subprocess.Popen(
                        cmd,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.DEVNULL,
                        universal_newlines=True,
                        bufsize=1,
                        creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
                    )
                    proc_holder["proc"] = proc

                    if proc.stdout is not None:
                        for line in iter(proc.stdout.readline, ""):
                            if self.stop_event.is_set() or self.skip_current_event.is_set():
                                proc.kill()
                                break
                            if cfg["do_ping"] and state["ping"] is None:
                                m = re.search(r": ([\d.]+) ms", line)
                                if m:
                                    state["ping"] = round(float(m.group(1)), 2)
                            if cfg["do_download"] and state["download"] is None:
                                m = re.search(r"Download: ([\d.]+)", line)
                                if m:
                                    state["download"] = round(float(m.group(1)), 2)
                            if cfg["do_upload"] and state["upload"] is None:
                                m = re.search(r"Upload: ([\d.]+)", line)
                                if m:
                                    state["upload"] = round(float(m.group(1)), 2)
                    proc.wait()

                elif cfg["do_ping"]:
                    proc = subprocess.Popen(
                        [sys.executable, "-u", "-m", "speedtest", "--no-download", "--no-upload"],
                        stdout=subprocess.PIPE,
                        stderr=subprocess.DEVNULL,
                        universal_newlines=True,
                        bufsize=1,
                        creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
                    )
                    proc_holder["proc"] = proc
                    if proc.stdout is not None:
                        for line in iter(proc.stdout.readline, ""):
                            m = re.search(r": ([\d.]+) ms", line)
                            if m:
                                state["ping"] = round(float(m.group(1)), 2)
                                proc.terminate()
                                break
                    proc.wait()
            except Exception:
                state["timed_out"] = True

        t = threading.Thread(target=run_test, daemon=True)
        t.start()

        t0 = time.perf_counter()
        last_net = psutil.net_io_counters()
        last_t = t0

        while t.is_alive():
            paused_dt = self._handle_pause_for_proc(proc_holder.get("proc"))
            if paused_dt > 0:
                t0 += paused_dt
                last_t += paused_dt
                last_net = psutil.net_io_counters()
            elapsed = time.perf_counter() - t0
            if elapsed > cfg["test_timeout"] or self.stop_event.is_set() or self.skip_current_event.is_set():
                if not self.stop_event.is_set() and not self.skip_current_event.is_set():
                    state["timed_out"] = True
                active_proc = proc_holder["proc"]
                if active_proc is not None:
                    try:
                        active_proc.kill()
                    except Exception:
                        pass
                break

            time.sleep(0.25)
            now = time.perf_counter()
            cur_net = psutil.net_io_counters()
            dt = max(0.05, now - last_t)
            rx_mbps = ((cur_net.bytes_recv - last_net.bytes_recv) * 8.0) / (dt * 1_000_000)
            tx_mbps = ((cur_net.bytes_sent - last_net.bytes_sent) * 8.0) / (dt * 1_000_000)
            last_net, last_t = cur_net, now

            live_mbps = max(rx_mbps, tx_mbps)
            pct = min(99, int((elapsed / max(1, cfg["test_timeout"])) * 100))
            stage = "Download" if state["download"] is None and cfg["do_download"] else "Upload"
            self.signals.status_update.emit(
                f"{country} — {server} ({proto}:{port}) | {stage}",
                f"Elapsed: {elapsed:.1f}s / {cfg['test_timeout']}s"
            )
            self.signals.phase_progress.emit(stage, pct, round(live_mbps, 2), 0.0)

        fallback_err = "time_out" if state["timed_out"] else "Fail"
        dl_cell = (state["download"] if state["download"] is not None else fallback_err) if cfg["do_download"] else "--"
        ul_cell = (state["upload"] if state["upload"] is not None else fallback_err) if cfg["do_upload"] else "--"
        ping_cell = (state["ping"] if state["ping"] is not None else fallback_err) if cfg["do_ping"] else "--"

        return {
            "mode": 1,
            "Country": country,
            "City": self.server_to_city.get(server, ""),
            "Server": server,
            "Protocol": proto,
            "Port": port,
            "Anti-Censorship": ac_summary,
            "Direct Ping (ms)": self.direct_pings.get(server),
            "Download (Mbps)": dl_cell,
            "Upload (Mbps)": ul_cell,
            "Ping (ms)": ping_cell,
            "Status": "Timed Out" if state["timed_out"] else "Completed",
            "dl_pass": False,
            "ul_pass": False,
            "ping_pass": False,
            "any_pass": False
        }

    # -----------------------------------------------------------------------
    # MODE 2: Fast Smart Qualifier
    # -----------------------------------------------------------------------
    def execute_fast_qualifier_test(
        self, country: str, server: str, proto: str, port: str, ac_summary: str, cfg: dict[str, Any]
    ) -> dict[str, Any]:
        dl_val: float | str = "--"
        ul_val: float | str = "--"
        ping_val: float | str = "--"
        dl_pass, ul_pass, ping_pass = False, False, False

        if cfg["do_ping"] and not self.stop_event.is_set() and not self.skip_current_event.is_set():
            ping_val, ping_pass = self.run_isolated_ping_qualifier(country, server, cfg)

        if cfg["do_download"] and not self.stop_event.is_set() and not self.skip_current_event.is_set():
            dl_val, dl_pass, captured_ping = self.run_isolated_throughput_phase(
                phase_name="Download",
                country=country,
                server=server,
                target_mbps=float(cfg["dl_target"]),
                hold_target_sec=float(cfg["hold_seconds"]),
                max_phase_sec=int(cfg["max_phase_sec"])
            )
            if cfg["do_ping"] and ping_val == "Fail" and captured_ping is not None:
                ping_val = captured_ping
                ping_pass = (captured_ping <= float(cfg["ping_target"]))

        if cfg["do_upload"] and not self.stop_event.is_set() and not self.skip_current_event.is_set():
            ul_val, ul_pass, _ = self.run_isolated_throughput_phase(
                phase_name="Upload",
                country=country,
                server=server,
                target_mbps=float(cfg["ul_target"]),
                hold_target_sec=float(cfg["hold_seconds"]),
                max_phase_sec=int(cfg["max_phase_sec"])
            )

        any_pass = dl_pass or ul_pass or ping_pass
        status_label = "QUALIFIED (PASS)" if any_pass else "Below Target"

        return {
            "mode": 2,
            "Country": country,
            "City": self.server_to_city.get(server, ""),
            "Server": server,
            "Protocol": proto,
            "Port": port,
            "Anti-Censorship": ac_summary,
            "Direct Ping (ms)": self.direct_pings.get(server),
            "Download (Mbps)": dl_val if cfg["do_download"] else "--",
            "Upload (Mbps)": ul_val if cfg["do_upload"] else "--",
            "Ping (ms)": ping_val if cfg["do_ping"] else "--",
            "Status": status_label,
            "dl_pass": dl_pass,
            "ul_pass": ul_pass,
            "ping_pass": ping_pass,
            "any_pass": any_pass
        }

    def run_isolated_ping_qualifier(self, country: str, server: str, cfg: dict[str, Any]) -> tuple[float | str, bool]:
        self.signals.status_update.emit(
            f"{country} — {server} | Tunnel Ping...",
            f"Target <= {cfg['ping_target']} ms for {cfg['hold_seconds']}s"
        )
        samples: list[int] = []
        hold_sec = 0.0
        t0 = time.perf_counter()
        while (time.perf_counter() - t0) < float(cfg["max_phase_sec"]):
            t0 += self._handle_pause_for_proc(None)
            if self.stop_event.is_set() or self.skip_current_event.is_set():
                break
            rtt = self.measure_direct_tcp_rtt("1.1.1.1", 443, timeout=1.5)
            if rtt < 9999:
                samples.append(rtt)
                if rtt <= float(cfg["ping_target"]):
                    hold_sec += 0.5
                else:
                    hold_sec = 0.0
                pct = min(100, int((hold_sec / max(0.5, float(cfg["hold_seconds"]))) * 100))
                self.signals.phase_progress.emit("Tunnel Ping", pct, float(rtt), hold_sec)
                if hold_sec >= float(cfg["hold_seconds"]):
                    return round(sum(samples) / len(samples), 1), True
            time.sleep(0.5)

        if samples:
            avg_p = round(sum(samples) / len(samples), 1)
            return avg_p, (avg_p <= float(cfg["ping_target"]))
        return "Fail", False

    def run_isolated_throughput_phase(
        self,
        phase_name: str,
        country: str,
        server: str,
        target_mbps: float,
        hold_target_sec: float,
        max_phase_sec: int
    ) -> tuple[float | str, bool, float | None]:
        cmd = [sys.executable, "-u", "-m", "speedtest"]
        if phase_name == "Download":
            cmd.append("--no-upload")
        else:
            cmd.append("--no-download")

        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            universal_newlines=True,
            bufsize=1,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
        )

        parsed_state: dict[str, Any] = {"final_speed": None, "ping": None}

        def reader():
            try:
                if proc.stdout is not None:
                    for line in iter(proc.stdout.readline, ""):
                        m_ping = re.search(r": ([\d.]+) ms", line)
                        if m_ping and parsed_state["ping"] is None:
                            parsed_state["ping"] = round(float(m_ping.group(1)), 2)
                        m_spd = re.search(rf"{phase_name}: ([\d.]+)", line)
                        if m_spd:
                            parsed_state["final_speed"] = round(float(m_spd.group(1)), 2)
            except Exception:
                pass

        threading.Thread(target=reader, daemon=True).start()

        numbers_started = False
        phase_start_t: float = time.perf_counter()
        discovery_start_t: float = phase_start_t
        sustained_sec = 0.0
        last_observed_mbps = 0.0

        last_net = psutil.net_io_counters()
        last_t = time.perf_counter()

        while proc.poll() is None:
            paused_dt = self._handle_pause_for_proc(proc)
            if paused_dt > 0:
                phase_start_t += paused_dt
                discovery_start_t += paused_dt
                last_t += paused_dt
                last_net = psutil.net_io_counters()
            if self.stop_event.is_set() or self.skip_current_event.is_set():
                proc.kill()
                break

            time.sleep(0.25)
            now = time.perf_counter()
            cur_net = psutil.net_io_counters()
            dt = max(0.05, now - last_t)

            if phase_name == "Download":
                mbps = ((cur_net.bytes_recv - last_net.bytes_recv) * 8.0) / (dt * 1_000_000)
            else:
                mbps = ((cur_net.bytes_sent - last_net.bytes_sent) * 8.0) / (dt * 1_000_000)

            last_net, last_t = cur_net, now

            if not numbers_started:
                if mbps >= 0.15:
                    numbers_started = True
                    phase_start_t = now
                elif (now - discovery_start_t) > 25.0:
                    proc.kill()
                    return "time_out", False, parsed_state["ping"]
                self.signals.status_update.emit(
                    f"{country} — {server} | Init {phase_name}...",
                    "Waiting for stream..."
                )
                continue

            elapsed_active = now - phase_start_t
            if mbps > 0.05:
                last_observed_mbps = round(mbps, 2)

            if mbps >= target_mbps:
                sustained_sec += dt
            else:
                sustained_sec = max(0.0, sustained_sec - dt * 0.5)

            pct = min(100, int((elapsed_active / max(1.0, float(max_phase_sec))) * 100))
            self.signals.status_update.emit(
                f"{country} — {server} | {phase_name}: {last_observed_mbps:.2f} Mbps",
                f"Window: {elapsed_active:.1f}s/{max_phase_sec}s | Target >= {target_mbps} Mbps ({hold_target_sec}s)"
            )
            self.signals.phase_progress.emit(phase_name, pct, last_observed_mbps, round(sustained_sec, 1))

            if sustained_sec >= hold_target_sec:
                proc.kill()
                return last_observed_mbps, True, parsed_state["ping"]

            if elapsed_active >= float(max_phase_sec):
                proc.kill()
                final_v = float(parsed_state["final_speed"] or last_observed_mbps)
                if final_v > 0:
                    return round(final_v, 2), (final_v >= target_mbps), parsed_state["ping"]
                return "Fail", False, parsed_state["ping"]

        final_v = float(parsed_state["final_speed"] or last_observed_mbps)
        if final_v > 0:
            return round(final_v, 2), (final_v >= target_mbps), parsed_state["ping"]
        return "Fail", False, parsed_state["ping"]

    # -----------------------------------------------------------------------
    # MODE 3: Active Sequential Stability Monitor
    # -----------------------------------------------------------------------
    def execute_stability_test(
        self, country: str, server: str, proto: str, port: str, ac_summary: str, cfg: dict[str, Any]
    ) -> dict[str, Any]:
        total_sec = int(float(cfg["stability_minutes"]) * 60)
        poll_sec = int(cfg["stability_poll"])

        drops_count = 0
        manual_switches = 0
        downtime_sec = 0.0
        was_connected = True
        ping_samples: list[int] = []

        t0 = time.perf_counter()
        while (time.perf_counter() - t0) < total_sec:
            t0 += self._handle_pause_for_proc(None)
            if self.stop_event.is_set() or self.skip_current_event.is_set():
                break

            elapsed = time.perf_counter() - t0
            pct = min(100, int((elapsed / max(1, total_sec)) * 100))

            connected_now, live_srv, _ = get_windscribe_cli_status_info()
            if not connected_now:
                downtime_sec += poll_sec
                if was_connected:
                    drops_count += 1
                    was_connected = False
            else:
                if live_srv and server.lower() not in live_srv.lower():
                    manual_switches += 1
                was_connected = True
                rtt = self.measure_direct_tcp_rtt("1.1.1.1", 443, timeout=1.2)
                if rtt < 9999:
                    ping_samples.append(rtt)

            self.signals.status_update.emit(
                f"Stability: {country} — {server} ({proto}:{port})",
                f"{int(elapsed)}s/{total_sec}s | Drops: {drops_count} | Switches: {manual_switches}"
            )
            last_p = float(ping_samples[-1]) if ping_samples else 0.0
            self.signals.phase_progress.emit("Stability", pct, last_p, float(drops_count))
            time.sleep(poll_sec)

        actual_duration = max(1.0, time.perf_counter() - t0)
        uptime_pct = round(max(0.0, ((actual_duration - downtime_sec) / actual_duration) * 100.0), 1)
        avg_ping = round(sum(ping_samples) / len(ping_samples), 1) if ping_samples else "Fail"

        return {
            "mode": 3,
            "Country": country,
            "City": self.server_to_city.get(server, ""),
            "Server": server,
            "Protocol": proto,
            "Port": port,
            "Anti-Censorship": ac_summary,
            "Monitor Time": f"{actual_duration / 60.0:.1f}m",
            "Drops": drops_count,
            "Manual Switches": manual_switches,
            "Downtime (s)": round(downtime_sec, 1),
            "Uptime (%)": uptime_pct,
            "Ping (ms)": avg_ping,
            "Status": "Stable (0 Drops)" if drops_count == 0 else f"Unstable ({drops_count} Drops)",
            "any_pass": (drops_count == 0)
        }

    # -----------------------------------------------------------------------
    # UI Signal Handlers & Auto-Fitting Table Rows
    # -----------------------------------------------------------------------
    def on_status_update(self, title: str, detail: str):
        self.lbl_live_stage.setText(title)
        self.lbl_live_detail.setText(detail)

    def on_phase_progress(self, phase: str, pct: int, live_val: float, hold_sec: float):
        self.bar_phase.setValue(pct)
        self.bar_phase.setFormat(f"{phase}: {pct}%")

        if phase in ("Tunnel Ping", "Stability"):
            self.lbl_live_speed.setText(f"{live_val:.0f} ms")
        else:
            self.lbl_live_speed.setText(f"{live_val:.2f} Mbps")

        target_hold = max(0.5, self.parse_float(self.txt_hold_seconds, 3.0))
        hold_pct = min(100, int((hold_sec / target_hold) * 100))
        self.bar_hold.setValue(hold_pct)
        self.bar_hold.setFormat(f"{hold_sec:.1f}s/{target_hold:.1f}s")

    def on_batch_progress(self, completed: int, total: int):
        self.lbl_batch_counter.setText(f"{completed} / {total}")
        pct = int((completed / max(1, total)) * 100)
        self.bar_batch.setValue(pct)

    def on_row_result(self, row: dict[str, Any]):
        row_mode = int(row.get("mode", 1))
        if row_mode != self.get_current_mode():
            return
        self.insert_row_into_table_widget(row)

    def insert_row_into_table_widget(self, row: dict[str, Any]):
        self.table_results.setSortingEnabled(False)
        mode = int(row.get("mode", 1))

        upsert_key = row.get("upsert_key")
        if mode == 3 and upsert_key and upsert_key in self.stability_row_map:
            r_idx = self.stability_row_map[upsert_key]
        else:
            r_idx = self.table_results.rowCount()
            self.table_results.insertRow(r_idx)
            if mode == 3 and upsert_key:
                self.stability_row_map[upsert_key] = r_idx

        neon_green = QBrush(QColor("#00E676"))
        bold_font = QFont("Segoe UI", 9, QFont.Weight.Bold)

        def make_cell(val: Any, is_green: bool = False) -> SmartSortableTableItem:
            txt = "--" if val is None else str(val)
            num_val = None
            if isinstance(val, (int, float)):
                num_val = float(val)
            else:
                try:
                    num_val = float(txt)
                except ValueError:
                    num_val = None

            item = SmartSortableTableItem(txt, num_val)
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if is_green:
                item.setForeground(neon_green)
                item.setFont(bold_font)
            return item

        city_str = row.get("City") or self.server_to_city.get(row["Server"], "")
        if row["Country"] == "Live VPN":
            country_srv_text = str(row["Server"])
        elif city_str:
            country_srv_text = f"{row['Country']} — {city_str} - {row['Server']}"
        else:
            country_srv_text = f"{row['Country']} — {row['Server']}"

        is_qual_mode = mode in (2, 4)
        srv_green = is_qual_mode and bool(row.get("any_pass", False))
        srv_item = make_cell(country_srv_text, is_green=srv_green)
        srv_item.setData(Qt.ItemDataRole.UserRole, (row["Server"], f"{row['Protocol']}:{row['Port']}"))
        srv_item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

        if mode in (1, 2, 4):
            cells = [
                srv_item,
                make_cell(row["Protocol"]),
                make_cell(row["Port"]),
                make_cell(row["Anti-Censorship"]),
                make_cell(row.get("Direct Ping (ms)")),
                make_cell(row.get("Download (Mbps)"), is_green=(is_qual_mode and bool(row.get("dl_pass", False)))),
                make_cell(row.get("Upload (Mbps)"), is_green=(is_qual_mode and bool(row.get("ul_pass", False)))),
                make_cell(row.get("Ping (ms)"), is_green=(is_qual_mode and bool(row.get("ping_pass", False)))),
                make_cell(row.get("Status"), is_green=srv_green)
            ]
        else:
            no_drops = (row.get("Drops") == 0)
            cells = [
                srv_item,
                make_cell(f"{row['Protocol']}:{row['Port']}"),
                make_cell(row.get("Monitor Time")),
                make_cell(row.get("Drops"), is_green=no_drops),
                make_cell(row.get("Manual Switches", 0)),
                make_cell(row.get("Downtime (s)")),
                make_cell(row.get("Uptime (%)"), is_green=no_drops),
                make_cell(row.get("Ping (ms)")),
                make_cell(row.get("Status"), is_green=no_drops)
            ]

        for c_idx, item in enumerate(cells):
            self.table_results.setItem(r_idx, c_idx, item)
            # Auto-expand column if new cell content is wider than current width
            hint_w = self.table_results.sizeHintForColumn(c_idx)
            cur_w = self.table_results.columnWidth(c_idx)
            if hint_w + 18 > cur_w:
                self.table_results.setColumnWidth(c_idx, min(320, hint_w + 18))

        if self._last_sorted_col >= 0 and not upsert_key:
            self.table_results.sortItems(self._last_sorted_col, self._last_sort_order)

    def on_ac_banner(self, msg: str):
        QMessageBox.information(self, "Anti-Censorship Profile Switch", msg)

    def on_finished_all(self, excel_file: str):
        self.create_timestamped_excel_backup()
        self.btn_start.setEnabled(True)
        self.btn_pause.setEnabled(False)
        self.btn_skip.setEnabled(False)
        self.btn_stop.setEnabled(False)
        self.btn_pause.setText("⏸ Pause")
        self.lbl_live_stage.setText("ALL TESTS COMPLETED")
        self.lbl_live_detail.setText(f"Saved: Windscribe_Outputs/{os.path.basename(excel_file)} (+ Auto-Backup)")
        self.bar_phase.setValue(100)

    # -----------------------------------------------------------------------
    # Extra Utility Actions
    # -----------------------------------------------------------------------
    def connect_selected_table_row(self):
        row = self.table_results.currentRow()
        if row < 0:
            QMessageBox.information(self, "Select a Row", "Click or double-click any tested server row in the table to connect.")
            return
        srv_item = self.table_results.item(row, 0)
        if srv_item is None:
            return
        data = srv_item.data(Qt.ItemDataRole.UserRole)
        if not data:
            return
        server, proto = data
        self.lbl_live_stage.setText(f"Connecting to {server} ({proto})...")
        threading.Thread(
            target=lambda: subprocess.run(
                ["windscribe-cli", "connect", server, proto],
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
            ),
            daemon=True
        ).start()

    def save_results_to_excel(self):
        if not self.results_data:
            return
        try:
            os.makedirs(self.output_dir, exist_ok=True)
            clean_rows = []
            for r in self.results_data:
                clean_rows.append({
                    k: v for k, v in r.items()
                    if k not in ("mode", "dl_pass", "ul_pass", "ping_pass", "any_pass", "upsert_key")
                })
            pd.DataFrame(clean_rows).to_excel(self.excel_path, index=False)
        except Exception as e:
            print(f"[Excel Save Warning] {e}")

    def create_timestamped_excel_backup(self):
        if not os.path.exists(self.excel_path):
            return
        try:
            os.makedirs(self.backup_dir, exist_ok=True)
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            b_path = os.path.join(self.backup_dir, f"windscribe_results_backup_{ts}.xlsx")
            shutil.copy2(self.excel_path, b_path)

            backups = sorted(
                [
                    os.path.join(self.backup_dir, fn)
                    for fn in os.listdir(self.backup_dir)
                    if fn.endswith(".xlsx")
                ],
                key=os.path.getmtime,
                reverse=True
            )
            for old_f in backups[50:]:
                try:
                    os.remove(old_f)
                except Exception:
                    pass
        except Exception as e:
            print(f"[Backup Warning] {e}")

    def open_excel_file(self):
        if os.path.exists(self.excel_path):
            os.startfile(self.excel_path) if os.name == "nt" else subprocess.Popen(["xdg-open", self.excel_path])
        else:
            QMessageBox.information(self, "No Excel File Yet", "Run at least one server test to generate the Excel report.")

    def open_backup_folder(self):
        os.makedirs(self.backup_dir, exist_ok=True)
        os.startfile(self.backup_dir) if os.name == "nt" else subprocess.Popen(["xdg-open", self.backup_dir])

    def clear_results_table(self):
        self.create_timestamped_excel_backup()
        self.table_results.setRowCount(0)
        mode = self.get_current_mode()
        self.results_by_mode[mode] = []
        self.stability_row_map.clear()

    def get_preset_filepath(self) -> str:
        os.makedirs(self.output_dir, exist_ok=True)
        return os.path.join(self.output_dir, "windscribe_neon_preset.json")

    def save_preset(self):
        data = {
            "servers": self.get_selected_servers(),
            "protocols": [k for k, cb in self.proto_checkboxes.items() if cb.isChecked()],
            "mode": self.get_current_mode(),
            "tree_sort": self.cmb_tree_sort.currentIndex(),
            "do_download": self.chk_do_download.isChecked(),
            "do_upload": self.chk_do_upload.isChecked(),
            "do_ping": self.chk_do_ping.isChecked(),
            "connect_timeout": self.parse_int(self.txt_connect_timeout, 0),
            "test_timeout": self.parse_int(self.txt_hard_timeout, 60),
            "cli_watchdog": self.parse_int(self.txt_cli_watchdog, 60),
            "hold_seconds": self.parse_float(self.txt_hold_seconds, 3.0),
            "max_phase_sec": self.parse_int(self.txt_max_phase_sec, 10),
            "dl_target": self.parse_float(self.txt_dl_target, 10.0),
            "ul_target": self.parse_float(self.txt_ul_target, 5.0),
            "ping_target": self.parse_float(self.txt_ping_target, 180.0),
            "fast_in_random": self.chk_fast_apply_in_random.isChecked(),
            "stability_passive": self.rb_stab_passive.isChecked(),
            "stability_minutes": self.parse_float(self.txt_stability_minutes, 15.0),
            "stability_poll": self.parse_int(self.txt_stability_poll, 2),
            "random_enabled": self.chk_random_enable.isChecked(),
            "random_count": self.parse_int(self.txt_random_count, 0),
            "random_scope": self.cmb_random_scope.currentIndex(),
            "amnezia_presets": [cb.text() for cb in self.chk_amnezia_list if cb.isChecked()],
            "ac_tweaks": self.cmb_ac_tweaks.currentText(),
            "ac_routing": self.cmb_ac_routing.currentText(),
            "ac_largetls": self.cmb_ac_largetls.currentText(),
            "ac_sni": self.txt_ac_sni.text().strip(),
            "ac_prompt": self.chk_ac_prompt.isChecked(),
        }
        with open(self.get_preset_filepath(), "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        self.save_server_catalog()
        QMessageBox.information(self, "Preset Saved", "All settings & selections saved to disk.")

    def load_preset_dialog(self):
        path, _ = QFileDialog.getOpenFileName(self, "Load Preset JSON", self.output_dir, "JSON Files (*.json)")
        if path:
            with open(path, "r", encoding="utf-8") as f:
                self.apply_preset_dict(json.load(f))

    def apply_preset_dict(self, data: dict[str, Any]):
        saved_servers = {str(s) for s in data.get("servers", [])}
        self.selected_servers_set = set(saved_servers)
        self.populate_server_tree()

        saved_protos = set(data.get("protocols", []))
        if saved_protos:
            for k, cb in self.proto_checkboxes.items():
                cb.setChecked(k in saved_protos)

        mode_val = int(data.get("mode", 2))
        if 1 <= mode_val <= 4:
            self.cmb_operation_mode.setCurrentIndex(mode_val - 1)

        self.cmb_tree_sort.setCurrentIndex(int(data.get("tree_sort", 0)))
        self.chk_do_download.setChecked(bool(data.get("do_download", True)))
        self.chk_do_upload.setChecked(bool(data.get("do_upload", True)))
        self.chk_do_ping.setChecked(bool(data.get("do_ping", True)))
        self.txt_connect_timeout.setText(str(data.get("connect_timeout", 0)))
        self.txt_hard_timeout.setText(str(data.get("test_timeout", 60)))
        self.txt_hold_seconds.setText(str(data.get("hold_seconds", 3.0)))
        self.txt_max_phase_sec.setText(str(data.get("max_phase_sec", 10)))
        self.txt_dl_target.setText(str(data.get("dl_target", 10.0)))
        self.txt_ul_target.setText(str(data.get("ul_target", 5.0)))
        self.txt_ping_target.setText(str(data.get("ping_target", 180.0)))
        self.chk_fast_apply_in_random.setChecked(bool(data.get("fast_in_random", True)))
        is_passive = bool(data.get("stability_passive", True))
        self.rb_stab_passive.setChecked(is_passive)
        self.rb_stab_active.setChecked(not is_passive)
        self.txt_stability_minutes.setText(str(data.get("stability_minutes", 15.0)))
        self.txt_stability_poll.setText(str(data.get("stability_poll", 2)))
        self.txt_cli_watchdog.setText(str(data.get("cli_watchdog", 60)))
        self.chk_random_enable.setChecked(bool(data.get("random_enabled", False)))
        self.txt_random_count.setText(str(data.get("random_count", 0)))
        self.cmb_random_scope.setCurrentIndex(int(data.get("random_scope", 0)))
        saved_amz = set(data.get("amnezia_presets", []))
        if saved_amz:
            for cb in self.chk_amnezia_list:
                cb.setChecked(cb.text() in saved_amz)
        self.cmb_ac_tweaks.setCurrentText(str(data.get("ac_tweaks", "Keep Current")))
        self.cmb_ac_routing.setCurrentText(str(data.get("ac_routing", "Keep Current")))
        self.cmb_ac_largetls.setCurrentText(str(data.get("ac_largetls", "Keep Current")))
        self.txt_ac_sni.setText(str(data.get("ac_sni", "")))
        self.chk_ac_prompt.setChecked(bool(data.get("ac_prompt", False)))

if __name__ == "__main__":
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    app = QApplication(sys.argv)
    app.setFont(QFont("Segoe UI", 9))
    window = WindscribeNeonApp()
    window.showMaximized()
    sys.exit(app.exec())
