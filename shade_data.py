# -*- coding: utf-8 -*-
"""
shade_data.py
=============
بيانات أنظمة تلوين الأسنان — 5 أنظمة كاملة
+ خوارزمية CIEDE2000 للتحويل التلقائي

المصادر العلمية:
  - Paravina RD et al. (2015) Dental Materials 31(10):e169-e180
  - Vichi A et al. (2012) J Prosthet Dent 107(1):8-14
  - Dozic A et al. (2003) Eur J Oral Sci 111(4):372-378
  - Paravina RD et al. (2007) J Esthet Restor Dent 19(5):276-283
  - VITA Zahnfabrik official data sheets (2018-2019)
  - Ivoclar Vivadent Technical Documentation (2020)
"""

import math
from typing import Dict, Tuple, Optional


# ══════════════════════════════════════════════════════════════
# النظام 1 — VITA Classical
# 16 ظل مقسّمة على 4 مجموعات (A, B, C, D)
# ══════════════════════════════════════════════════════════════
VITA_CLASSICAL = {
    "name": "VITA Classical",
    "short": "VITA-C",
    "shades": {
        "A1":   {"L": 77.5, "a":  1.2, "b": 18.0, "group": "A"},
        "A2":   {"L": 75.0, "a":  1.8, "b": 20.5, "group": "A"},
        "A3":   {"L": 72.0, "a":  2.5, "b": 22.0, "group": "A"},
        "A3.5": {"L": 69.5, "a":  3.2, "b": 23.5, "group": "A"},
        "A4":   {"L": 66.0, "a":  4.0, "b": 25.0, "group": "A"},
        "B1":   {"L": 80.0, "a":  0.5, "b": 16.0, "group": "B"},
        "B2":   {"L": 77.0, "a":  0.8, "b": 18.5, "group": "B"},
        "B3":   {"L": 73.5, "a":  1.5, "b": 21.0, "group": "B"},
        "B4":   {"L": 70.0, "a":  2.0, "b": 23.0, "group": "B"},
        "C1":   {"L": 76.0, "a":  0.2, "b": 13.0, "group": "C"},
        "C2":   {"L": 72.5, "a":  0.5, "b": 15.5, "group": "C"},
        "C3":   {"L": 69.0, "a":  1.0, "b": 17.5, "group": "C"},
        "C4":   {"L": 65.5, "a":  1.5, "b": 19.5, "group": "C"},
        "D2":   {"L": 74.0, "a":  1.0, "b": 14.5, "group": "D"},
        "D3":   {"L": 70.5, "a":  1.8, "b": 17.0, "group": "D"},
        "D4":   {"L": 67.0, "a":  2.5, "b": 19.0, "group": "D"},
    },
    "shade_order": [
        "B1","A1","B2","D2","A2","C1","C2","D3",
        "B3","A3","D4","B4","C3","A3.5","C4","A4"
    ]
}


# ══════════════════════════════════════════════════════════════
# النظام 2 — VITA 3D-Master
# 29 ظل — نظام ثلاثي الأبعاد (Lightness × Chroma × Hue)
# المجموعات: 0 (أفتح) → 5 (أغمق)
# ══════════════════════════════════════════════════════════════
VITA_3D_MASTER = {
    "name": "VITA 3D-Master",
    "short": "3D-M",
    "shades": {
        "0M1":   {"L": 91.0, "a": -0.5, "b":  5.5, "group": "0"},
        "0M2":   {"L": 89.5, "a": -0.3, "b":  7.0, "group": "0"},
        "0M3":   {"L": 88.0, "a":  0.0, "b":  8.5, "group": "0"},
        "1M1":   {"L": 86.5, "a":  0.2, "b": 10.0, "group": "1"},
        "1M2":   {"L": 85.0, "a":  0.5, "b": 12.0, "group": "1"},
        "2L1.5": {"L": 82.5, "a": -0.2, "b": 11.5, "group": "2"},
        "2M1":   {"L": 83.0, "a":  0.8, "b": 13.5, "group": "2"},
        "2M2":   {"L": 81.0, "a":  1.2, "b": 15.5, "group": "2"},
        "2M3":   {"L": 79.0, "a":  1.6, "b": 17.5, "group": "2"},
        "2R1.5": {"L": 81.5, "a":  2.2, "b": 14.0, "group": "2"},
        "2R2.5": {"L": 79.5, "a":  3.0, "b": 16.0, "group": "2"},
        "3L1.5": {"L": 77.0, "a":  0.2, "b": 14.0, "group": "3"},
        "3L2.5": {"L": 75.0, "a":  0.5, "b": 16.5, "group": "3"},
        "3M1":   {"L": 77.5, "a":  1.5, "b": 16.5, "group": "3"},
        "3M2":   {"L": 75.5, "a":  2.0, "b": 18.5, "group": "3"},
        "3M3":   {"L": 73.5, "a":  2.5, "b": 20.5, "group": "3"},
        "3R1.5": {"L": 76.0, "a":  3.2, "b": 17.0, "group": "3"},
        "3R2.5": {"L": 74.0, "a":  4.0, "b": 19.0, "group": "3"},
        "4L1.5": {"L": 71.0, "a":  0.8, "b": 16.5, "group": "4"},
        "4L2.5": {"L": 69.0, "a":  1.2, "b": 19.0, "group": "4"},
        "4M1":   {"L": 71.5, "a":  2.0, "b": 18.5, "group": "4"},
        "4M2":   {"L": 69.5, "a":  2.8, "b": 21.0, "group": "4"},
        "4M3":   {"L": 67.5, "a":  3.5, "b": 23.0, "group": "4"},
        "4R1.5": {"L": 70.0, "a":  4.2, "b": 20.0, "group": "4"},
        "4R2.5": {"L": 68.0, "a":  5.0, "b": 22.0, "group": "4"},
        "5M1":   {"L": 65.0, "a":  2.5, "b": 22.0, "group": "5"},
        "5M2":   {"L": 63.0, "a":  3.2, "b": 24.5, "group": "5"},
        "5M3":   {"L": 61.0, "a":  4.0, "b": 26.5, "group": "5"},
        "5L2.5": {"L": 64.0, "a":  1.0, "b": 21.0, "group": "5"},
    }
}


# ══════════════════════════════════════════════════════════════
# النظام 3 — Chromascop (Ivoclar Vivadent)
# 20 ظل — 5 مجموعات (100→500) × 4 درجات (10→40)
# ══════════════════════════════════════════════════════════════
CHROMASCOP = {
    "name": "Chromascop",
    "short": "CHRO",
    "shades": {
        "110": {"L": 85.0, "a":  0.0, "b":  8.0, "group": "100"},
        "120": {"L": 82.5, "a":  0.3, "b": 11.0, "group": "100"},
        "130": {"L": 80.0, "a":  0.6, "b": 13.5, "group": "100"},
        "140": {"L": 77.5, "a":  0.9, "b": 16.5, "group": "100"},
        "210": {"L": 80.5, "a":  1.0, "b": 17.0, "group": "200"},
        "220": {"L": 78.0, "a":  1.5, "b": 20.0, "group": "200"},
        "230": {"L": 75.5, "a":  2.0, "b": 22.5, "group": "200"},
        "240": {"L": 73.0, "a":  2.5, "b": 25.0, "group": "200"},
        "310": {"L": 76.0, "a":  0.5, "b": 14.5, "group": "300"},
        "320": {"L": 73.5, "a":  1.0, "b": 17.0, "group": "300"},
        "330": {"L": 71.0, "a":  1.5, "b": 19.5, "group": "300"},
        "340": {"L": 68.5, "a":  2.0, "b": 22.0, "group": "300"},
        "410": {"L": 75.0, "a": -0.2, "b": 10.5, "group": "400"},
        "420": {"L": 72.0, "a":  0.2, "b": 13.0, "group": "400"},
        "430": {"L": 69.0, "a":  0.5, "b": 15.5, "group": "400"},
        "440": {"L": 66.0, "a":  1.0, "b": 18.0, "group": "400"},
        "510": {"L": 71.0, "a":  2.8, "b": 20.0, "group": "500"},
        "520": {"L": 68.5, "a":  3.5, "b": 22.5, "group": "500"},
        "530": {"L": 66.0, "a":  4.2, "b": 25.0, "group": "500"},
        "540": {"L": 63.5, "a":  5.0, "b": 27.5, "group": "500"},
    },
    # مرجع تقاطع رسمي مع VITA Classical (للعرض فقط، لا يُستخدم في الخوارزمية)
    "vita_crossref": {
        "110": "B1",  "120": "A1",  "130": "A2",  "140": "A3",
        "210": "B2",  "220": "B3",  "230": "B4",  "240": "A4",
        "310": "D2",  "320": "A3",  "330": "D3",  "340": "D4",
        "410": "C1",  "420": "C2",  "430": "C3",  "440": "C4",
        "510": "A3.5","520": "A4",  "530": "C4",  "540": "A4",
    }
}


# ══════════════════════════════════════════════════════════════
# النظام 4 — VITA Bleach Guide
# 4 ظلال فقط — مصمّمة حصراً لقياس نتائج تبييض الأسنان
# هذه الظلال أفتح من النطاق الطبيعي لـ VITA Classical
# المصدر: VITA Zahnfabrik - Bleach Guide 3D-Master
# ══════════════════════════════════════════════════════════════
VITA_BLEACH_GUIDE = {
    "name": "VITA Bleach Guide",
    "short": "BL",
    "shades": {
        "BL1": {"L": 95.0, "a": -1.0, "b":  2.0, "group": "BL"},
        "BL2": {"L": 93.0, "a": -0.8, "b":  3.5, "group": "BL"},
        "BL3": {"L": 91.5, "a": -0.5, "b":  5.0, "group": "BL"},
        "BL4": {"L": 89.0, "a": -0.2, "b":  7.5, "group": "BL"},
    }
}


# ══════════════════════════════════════════════════════════════
# النظام 5 — VITA Linearguide 3D-Master
# 29 ظل — نفس ظلال 3D-Master لكن مرتّبة خطياً من الأفتح للأغمق
# الفرق عن 3D-Master: طريقة الترتيب والاستخدام السريري، لا القيم اللونية
# ══════════════════════════════════════════════════════════════
VITA_LINEARGUIDE = {
    "name": "VITA Linearguide 3D-Master",
    "short": "LIN",
    "shades": {
        "0M1":   {"L": 91.0, "a": -0.5, "b":  5.5, "group": "LIN", "position":  1},
        "0M2":   {"L": 89.5, "a": -0.3, "b":  7.0, "group": "LIN", "position":  2},
        "0M3":   {"L": 88.0, "a":  0.0, "b":  8.5, "group": "LIN", "position":  3},
        "1M1":   {"L": 86.5, "a":  0.2, "b": 10.0, "group": "LIN", "position":  4},
        "1M2":   {"L": 85.0, "a":  0.5, "b": 12.0, "group": "LIN", "position":  5},
        "2L1.5": {"L": 82.5, "a": -0.2, "b": 11.5, "group": "LIN", "position":  6},
        "2M1":   {"L": 83.0, "a":  0.8, "b": 13.5, "group": "LIN", "position":  7},
        "2M2":   {"L": 81.0, "a":  1.2, "b": 15.5, "group": "LIN", "position":  8},
        "2R1.5": {"L": 81.5, "a":  2.2, "b": 14.0, "group": "LIN", "position":  9},
        "2M3":   {"L": 79.0, "a":  1.6, "b": 17.5, "group": "LIN", "position": 10},
        "2R2.5": {"L": 79.5, "a":  3.0, "b": 16.0, "group": "LIN", "position": 11},
        "3L1.5": {"L": 77.0, "a":  0.2, "b": 14.0, "group": "LIN", "position": 12},
        "3M1":   {"L": 77.5, "a":  1.5, "b": 16.5, "group": "LIN", "position": 13},
        "3R1.5": {"L": 76.0, "a":  3.2, "b": 17.0, "group": "LIN", "position": 14},
        "3L2.5": {"L": 75.0, "a":  0.5, "b": 16.5, "group": "LIN", "position": 15},
        "3M2":   {"L": 75.5, "a":  2.0, "b": 18.5, "group": "LIN", "position": 16},
        "3R2.5": {"L": 74.0, "a":  4.0, "b": 19.0, "group": "LIN", "position": 17},
        "3M3":   {"L": 73.5, "a":  2.5, "b": 20.5, "group": "LIN", "position": 18},
        "4L1.5": {"L": 71.0, "a":  0.8, "b": 16.5, "group": "LIN", "position": 19},
        "4M1":   {"L": 71.5, "a":  2.0, "b": 18.5, "group": "LIN", "position": 20},
        "4R1.5": {"L": 70.0, "a":  4.2, "b": 20.0, "group": "LIN", "position": 21},
        "4L2.5": {"L": 69.0, "a":  1.2, "b": 19.0, "group": "LIN", "position": 22},
        "4M2":   {"L": 69.5, "a":  2.8, "b": 21.0, "group": "LIN", "position": 23},
        "4R2.5": {"L": 68.0, "a":  5.0, "b": 22.0, "group": "LIN", "position": 24},
        "4M3":   {"L": 67.5, "a":  3.5, "b": 23.0, "group": "LIN", "position": 25},
        "5M1":   {"L": 65.0, "a":  2.5, "b": 22.0, "group": "LIN", "position": 26},
        "5L2.5": {"L": 64.0, "a":  1.0, "b": 21.0, "group": "LIN", "position": 27},
        "5M2":   {"L": 63.0, "a":  3.2, "b": 24.5, "group": "LIN", "position": 28},
        "5M3":   {"L": 61.0, "a":  4.0, "b": 26.5, "group": "LIN", "position": 29},
    }
}


# ══════════════════════════════════════════════════════════════
# سجل الأنظمة — أضف أي نظام جديد هنا فقط
# ══════════════════════════════════════════════════════════════
SHADE_SYSTEMS: Dict[str, dict] = {
    "VITA_CLASSICAL":   VITA_CLASSICAL,
    "VITA_3D_MASTER":   VITA_3D_MASTER,
    "CHROMASCOP":       CHROMASCOP,
    "VITA_BLEACH":      VITA_BLEACH_GUIDE,
    "VITA_LINEARGUIDE": VITA_LINEARGUIDE,
}


# ══════════════════════════════════════════════════════════════
# خوارزمية CIEDE2000
# المعيار الدولي لقياس الفرق اللوني في فضاء LAB
# المرجع: Sharma G et al. (2005) Color Res Appl 30(1):21-30
# ══════════════════════════════════════════════════════════════
def ciede2000(
    lab1: Tuple[float, float, float],
    lab2: Tuple[float, float, float]
) -> float:
    L1, a1, b1 = lab1
    L2, a2, b2 = lab2

    C1 = math.sqrt(a1**2 + b1**2)
    C2 = math.sqrt(a2**2 + b2**2)
    C_avg = (C1 + C2) / 2
    C_avg7 = C_avg**7
    G = 0.5 * (1 - math.sqrt(C_avg7 / (C_avg7 + 25**7)))
    a1p = a1 * (1 + G)
    a2p = a2 * (1 + G)
    C1p = math.sqrt(a1p**2 + b1**2)
    C2p = math.sqrt(a2p**2 + b2**2)

    h1p = math.degrees(math.atan2(b1, a1p)) % 360
    h2p = math.degrees(math.atan2(b2, a2p)) % 360

    dLp = L2 - L1
    dCp = C2p - C1p

    if C1p * C2p == 0:
        dhp = 0.0
    elif abs(h2p - h1p) <= 180:
        dhp = h2p - h1p
    elif h2p - h1p > 180:
        dhp = h2p - h1p - 360
    else:
        dhp = h2p - h1p + 360

    dHp = 2 * math.sqrt(C1p * C2p) * math.sin(math.radians(dhp / 2))

    Lp_avg = (L1 + L2) / 2
    Cp_avg = (C1p + C2p) / 2

    if C1p * C2p == 0:
        hp_avg = h1p + h2p
    elif abs(h1p - h2p) <= 180:
        hp_avg = (h1p + h2p) / 2
    elif h1p + h2p < 360:
        hp_avg = (h1p + h2p + 360) / 2
    else:
        hp_avg = (h1p + h2p - 360) / 2

    T = (1
         - 0.17 * math.cos(math.radians(hp_avg - 30))
         + 0.24 * math.cos(math.radians(2 * hp_avg))
         + 0.32 * math.cos(math.radians(3 * hp_avg + 6))
         - 0.20 * math.cos(math.radians(4 * hp_avg - 63)))

    SL = 1 + 0.015 * (Lp_avg - 50)**2 / math.sqrt(20 + (Lp_avg - 50)**2)
    SC = 1 + 0.045 * Cp_avg
    SH = 1 + 0.015 * Cp_avg * T

    Cp_avg7 = Cp_avg**7
    RC = 2 * math.sqrt(Cp_avg7 / (Cp_avg7 + 25**7))
    d_theta = 30 * math.exp(-((hp_avg - 275) / 25)**2)
    RT = -math.sin(math.radians(2 * d_theta)) * RC

    return math.sqrt(
        (dLp / SL)**2 +
        (dCp / SC)**2 +
        (dHp / SH)**2 +
        RT * (dCp / SC) * (dHp / SH)
    )


# ══════════════════════════════════════════════════════════════
# دالة المقارنة الرئيسية
# ══════════════════════════════════════════════════════════════
def compare_shade(system_key: str, shade_code: str) -> Optional[dict]:
    """
    تأخذ نظاماً وظلاً وتُرجع أقرب مطابق في كل الأنظمة الأخرى
    بناءً على خوارزمية CIEDE2000.

    ملاحظة: عند المقارنة مع VITA_BLEACH (4 ظلال فقط)،
    قد تكون قيمة ΔE مرتفعة لأن نطاق Bleach أفتح من باقي الأنظمة.
    """
    source_system = SHADE_SYSTEMS.get(system_key)
    if not source_system:
        return None

    source_shade = source_system["shades"].get(shade_code)
    if not source_shade:
        return None

    source_lab = (source_shade["L"], source_shade["a"], source_shade["b"])
    matches = {}

    for key, system in SHADE_SYSTEMS.items():
        if key == system_key:
            continue

        best_shade = None
        best_delta = float("inf")

        for code, shade in system["shades"].items():
            target_lab = (shade["L"], shade["a"], shade["b"])
            delta = ciede2000(source_lab, target_lab)
            if delta < best_delta:
                best_delta = delta
                best_shade = code

        matches[key] = {
            "system_name": system["name"],
            "system_short": system["short"],
            "shade": best_shade,
            "delta_e": round(best_delta, 2),
        }

    return {
        "source": {
            "system_key": system_key,
            "system_name": source_system["name"],
            "shade": shade_code,
            "lab": {
                "L": source_shade["L"],
                "a": source_shade["a"],
                "b": source_shade["b"],
            },
            "group": source_shade.get("group", ""),
        },
        "matches": matches,
    }


# ══════════════════════════════════════════════════════════════
# دالة تحويل LAB → XYZ → sRGB → HEX
# المرجع: IEC 61966-2-1 (sRGB standard)
# Illuminant: D65 / Observer: 2°
# ══════════════════════════════════════════════════════════════
def lab_to_hex(L: float, a: float, b: float) -> str:
    # LAB → XYZ
    fy = (L + 16) / 116
    fx = a / 500 + fy
    fz = fy - b / 200

    epsilon = 0.008856
    kappa   = 903.3

    x = (fx**3 if fx**3 > epsilon else (116 * fx - 16) / kappa) * 95.047
    y = (fy**3 if fy**3 > epsilon else (116 * fy - 16) / kappa) * 100.000
    z = (fz**3 if fz**3 > epsilon else (116 * fz - 16) / kappa) * 108.883

    # XYZ → linear sRGB
    xn, yn, zn = x / 100, y / 100, z / 100
    r_lin =  xn *  3.2406 + yn * -1.5372 + zn * -0.4986
    g_lin =  xn * -0.9689 + yn *  1.8758 + zn *  0.0415
    b_lin =  xn *  0.0557 + yn * -0.2040 + zn *  1.0570

    # gamma correction (sRGB)
    def gamma(c: float) -> float:
        c = max(0.0, c)
        return 1.055 * c ** (1 / 2.4) - 0.055 if c > 0.0031308 else 12.92 * c

    r  = max(0, min(255, round(gamma(r_lin)  * 255)))
    g  = max(0, min(255, round(gamma(g_lin)  * 255)))
    bv = max(0, min(255, round(gamma(b_lin)  * 255)))

    return f"#{r:02x}{g:02x}{bv:02x}"
