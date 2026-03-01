# -*- coding: utf-8 -*-
"""
main.py — Dental Shade Comparison API  (Production-ready)
==========================================================
4 endpoints:
  GET  /health                     — فحص صحة الخادم (مطلوب للـ Docker / hosting)
  GET  /systems                    — قائمة الأنظمة الخمسة
  GET  /shades/{system}            — ظلال نظام معين مع اللون البصري
  POST /compare                    — مقارنة ظل (JSON body)
  GET  /compare/{system}/{shade}   — مقارنة ظل (URL مباشر)

تشغيل محلي:
  uvicorn main:app --reload --port 8000

تشغيل بالإنتاج:
  uvicorn main:app --host 0.0.0.0 --port 8000 --workers 2
"""

import logging
import os
import time
from collections import defaultdict
from typing import Optional

from fastapi import FastAPI, HTTPException, Request, Security
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.security.api_key import APIKeyHeader
from pydantic import BaseModel

from shade_data import SHADE_SYSTEMS, compare_shade, lab_to_hex

# ══════════════════════════════════════════════════════════════
# Logging — structured للإنتاج
# ══════════════════════════════════════════════════════════════
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S",
)
logger = logging.getLogger("smilepalette")


# ══════════════════════════════════════════════════════════════
# Config من environment variables
# ══════════════════════════════════════════════════════════════
def _parse_origins(raw: str) -> list[str]:
    """يحوّل السلسلة المفصولة بفواصل إلى قائمة نظيفة"""
    return [o.strip() for o in raw.split(",") if o.strip()]

ALLOWED_ORIGINS: list[str] = _parse_origins(
    os.getenv("ALLOWED_ORIGINS", "http://localhost:5500,http://127.0.0.1:5500")
)
RATE_LIMIT: int = int(os.getenv("RATE_LIMIT_PER_MINUTE", "60"))
API_KEY_VALUE: Optional[str] = os.getenv("API_KEY") or None   # None = تعطيل المصادقة


# ══════════════════════════════════════════════════════════════
# Rate Limiter بسيط في الذاكرة (في الإنتاج استخدم Redis)
# ══════════════════════════════════════════════════════════════
_rate_store: dict[str, list[float]] = defaultdict(list)

def _is_rate_limited(ip: str) -> bool:
    now = time.time()
    window = 60.0
    timestamps = _rate_store[ip]
    # احذف الطلبات القديمة خارج النافذة
    _rate_store[ip] = [t for t in timestamps if now - t < window]
    if len(_rate_store[ip]) >= RATE_LIMIT:
        return True
    _rate_store[ip].append(now)
    return False


# ══════════════════════════════════════════════════════════════
# API Key (اختياري)
# ══════════════════════════════════════════════════════════════
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

def verify_api_key(key: Optional[str] = Security(api_key_header)) -> None:
    if API_KEY_VALUE and key != API_KEY_VALUE:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")


# ══════════════════════════════════════════════════════════════
# FastAPI App
# ══════════════════════════════════════════════════════════════
app = FastAPI(
    title="Dental Shade Comparison API",
    description="مقارنة ظلال الأسنان بين 5 أنظمة تلوين عالمية",
    version="2.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)


# ── CORS ────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "X-API-Key"],
)


# ── Middleware: Rate Limiting + Logging ─────────────────────
@app.middleware("http")
async def rate_limit_and_log(request: Request, call_next):
    ip = request.client.host if request.client else "unknown"
    path = request.url.path

    # تجاهل /health من الـ rate limiting والـ logging
    if path == "/health":
        return await call_next(request)

    if _is_rate_limited(ip):
        logger.warning("Rate limit exceeded | ip=%s | path=%s", ip, path)
        return JSONResponse(
            status_code=429,
            content={"detail": "Too many requests. Please wait a moment."}
        )

    start = time.perf_counter()
    response = await call_next(request)
    duration_ms = (time.perf_counter() - start) * 1000

    logger.info(
        "method=%s | path=%s | status=%d | ip=%s | %.1fms",
        request.method, path, response.status_code, ip, duration_ms
    )
    return response


# ══════════════════════════════════════════════════════════════
# Endpoint 0 — Health Check
# ══════════════════════════════════════════════════════════════
@app.get("/health", tags=["System"])
def health_check():
    """
    فحص صحة الخادم — يُستخدم من Docker HEALTHCHECK ومنصات الاستضافة.
    يجب أن يعود دائماً بـ 200 إذا كان الخادم يعمل.
    """
    return {
        "status": "ok",
        "version": app.version,
        "systems_loaded": len(SHADE_SYSTEMS),
    }


# ══════════════════════════════════════════════════════════════
# Endpoint 1 — قائمة الأنظمة
# ══════════════════════════════════════════════════════════════
@app.get("/systems", tags=["Shades"])
def get_systems(_: None = Security(verify_api_key)):
    """يُرجع أسماء ومعلومات الأنظمة الخمسة"""
    return {
        "systems": [
            {
                "key":          key,
                "name":         system["name"],
                "short":        system["short"],
                "total_shades": len(system["shades"]),
            }
            for key, system in SHADE_SYSTEMS.items()
        ]
    }


# ══════════════════════════════════════════════════════════════
# Endpoint 2 — ظلال نظام معين
# ══════════════════════════════════════════════════════════════
@app.get("/shades/{system_key}", tags=["Shades"])
def get_shades(system_key: str, _: None = Security(verify_api_key)):
    """يُرجع قائمة ظلال نظام معين مع قيم LAB واللون البصري HEX"""
    system = SHADE_SYSTEMS.get(system_key)
    if not system:
        raise HTTPException(
            status_code=404,
            detail=f"النظام '{system_key}' غير موجود. الأنظمة المتاحة: {list(SHADE_SYSTEMS.keys())}"
        )

    shades = [
        {
            "code":  code,
            "group": data.get("group", ""),
            "lab":   {"L": data["L"], "a": data["a"], "b": data["b"]},
            "hex":   lab_to_hex(data["L"], data["a"], data["b"]),
        }
        for code, data in system["shades"].items()
    ]

    return {
        "system_key":  system_key,
        "system_name": system["name"],
        "total":       len(shades),
        "shades":      shades,
    }


# ══════════════════════════════════════════════════════════════
# منطق المقارنة المشترك
# ══════════════════════════════════════════════════════════════
class CompareRequest(BaseModel):
    system: str
    shade:  str


def _build_compare_response(system: str, shade: str) -> dict:
    """
    منطق المقارنة المشترك — يُستدعى من POST و GET.

    - delta_e: فرق اللون بمعيار CIEDE2000
      < 1.5  → ممتاز (غير محسوس للعين)
      1.5–3  → جيد (مقبول سريرياً)
      3–6    → مقبول (فرق ملحوظ)
      > 6    → تقريبي
    """
    result = compare_shade(system, shade)

    if result is None:
        logger.warning("Shade not found | system=%s | shade=%s", system, shade)
        raise HTTPException(
            status_code=404,
            detail=f"الظل '{shade}' غير موجود في النظام '{system}'"
        )

    # أضف HEX للمصدر
    src = result["source"]
    src["hex"] = lab_to_hex(src["lab"]["L"], src["lab"]["a"], src["lab"]["b"])

    # أضف HEX و LAB لكل نتيجة
    for key, match in result["matches"].items():
        shade_data = SHADE_SYSTEMS[key]["shades"].get(match["shade"])
        if shade_data:
            match["hex"] = lab_to_hex(shade_data["L"], shade_data["a"], shade_data["b"])
            match["lab"] = {
                "L": shade_data["L"],
                "a": shade_data["a"],
                "b": shade_data["b"],
            }

    return result


# ══════════════════════════════════════════════════════════════
# Endpoint 3 — المقارنة عبر POST
# ══════════════════════════════════════════════════════════════
@app.post("/compare", tags=["Compare"])
def compare_post(req: CompareRequest, _: None = Security(verify_api_key)):
    """مقارنة ظل — يقبل JSON body: {system, shade}"""
    return _build_compare_response(req.system, req.shade)


# ══════════════════════════════════════════════════════════════
# Endpoint 4 — المقارنة عبر GET
# مثال: /compare/VITA_CLASSICAL/A2
# ══════════════════════════════════════════════════════════════
@app.get("/compare/{system_key}/{shade_code}", tags=["Compare"])
def compare_get(system_key: str, shade_code: str, _: None = Security(verify_api_key)):
    """مقارنة ظل — URL مباشر، مناسب للفرونت إند والمشاركة"""
    return _build_compare_response(system_key, shade_code)


# ══════════════════════════════════════════════════════════════
# تشغيل محلي
# ══════════════════════════════════════════════════════════════
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
