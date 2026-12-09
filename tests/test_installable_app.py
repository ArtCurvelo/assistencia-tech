"""App instalável: manifesto, ícones e service worker (mudança add-installable-app)."""

import json
import struct
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"


def _png_size(path: Path) -> tuple[int, int]:
    data = path.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    return struct.unpack(">II", data[16:24])


def test_manifest_points_to_real_icons_and_routes():
    manifest = json.loads((ASSETS / "manifest.webmanifest").read_text(encoding="utf-8"))
    assert manifest["display"] == "standalone" and manifest["start_url"].startswith("/")
    assert {i["purpose"] for i in manifest["icons"]} == {"any", "maskable"}
    for icon in manifest["icons"]:
        width, height = _png_size(ASSETS / icon["src"].lstrip("/"))
        assert f"{width}x{height}" == icon["sizes"]
    assert {s["url"] for s in manifest["shortcuts"]} == {"/minha-conta", "/admin", "/"}
    assert _png_size(ASSETS / "icons" / "apple-touch-icon.png") == (180, 180)


def test_service_worker_caches_only_public_static_files():
    sw = (ASSETS / "sw.js").read_text(encoding="utf-8")
    start = sw.index("const STATIC = [")
    static = sw[start: sw.index("];", start)]
    for path in json.loads("[" + static.split("[", 1)[1].replace("\n", " ") + "]"):
        assert (ASSETS / path.lstrip("/")).exists(), path
    # Nada de dados: sem /api, sem /_event, sem cache de navegação.
    assert "/api" not in sw and "_event" not in sw
    assert 'request.method !== "GET"' in sw and "offline.html" in sw


def test_head_declares_manifest_and_service_worker():
    from assistencia_tech.assistencia_tech import app

    head = " ".join(str(c) for c in app.head_components)
    assert "/manifest.webmanifest" in head and "/pwa.js" in head and "apple-touch-icon" in head
