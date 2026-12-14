"""Imagens geradas por código para as fotos das ordens de vitrine.

Cada imagem desenha o tipo de aparelho sobre uma bancada (manta antiestática),
com o defeito da ordem: tela trincada, oxidação, poeira, conector queimado.
Não há foto de pessoa, nome nem etiqueta de cliente. Requer Pillow (só esta
ferramenta usa; o site não depende dele).
"""

from __future__ import annotations

import io
import math
import random

from PIL import Image, ImageDraw, ImageFilter

W, H = 1024, 768


def _bench(rng: random.Random) -> Image.Image:
    """Manta antiestática cinza-esverdeada com grade, luz de cima e granulado de foto."""
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    base = (rng.randint(46, 58), rng.randint(70, 82), rng.randint(70, 80))
    for y in range(H):
        k = 1.12 - 0.35 * (y / H)
        d.line([(0, y), (W, y)], fill=tuple(min(255, int(c * k)) for c in base))
    grid = tuple(max(0, c - 14) for c in base)
    for x in range(0, W, 64):
        d.line([(x, 0), (x, H)], fill=grid, width=1)
    for y in range(0, H, 64):
        d.line([(0, y), (W, y)], fill=grid, width=1)
    # Vinheta: cantos mais escuros, como numa foto de celular.
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).ellipse([-W * 0.25, -H * 0.3, W * 1.25, H * 1.3], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(120))
    img = Image.composite(img, Image.new("RGB", (W, H), (12, 16, 18)), mask)
    return img


def _grain(img: Image.Image, rng: random.Random) -> Image.Image:
    noise = Image.effect_noise((W, H), rng.randint(14, 22)).convert("RGB")
    return Image.blend(img, noise, 0.05)


def _shadow(img: Image.Image, box: tuple[int, int, int, int], radius: int = 30) -> None:
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    x0, y0, x1, y1 = box
    ImageDraw.Draw(layer).rounded_rectangle([x0 + 18, y0 + 24, x1 + 18, y1 + 24], radius, fill=(0, 0, 0, 150))
    img.paste(layer.filter(ImageFilter.GaussianBlur(22)), (0, 0), layer.filter(ImageFilter.GaussianBlur(22)))


def _screen(d: ImageDraw.ImageDraw, box, rng: random.Random, lit: bool = False) -> None:
    x0, y0, x1, y1 = box
    top = (24, 30, 40) if not lit else (40, 70, 120)
    for i, y in enumerate(range(y0, y1)):
        t = i / max(1, y1 - y0)
        c = tuple(int(a * (1 - t) + b * t) for a, b in zip(top, (6, 8, 12)))
        d.line([(x0, y), (x1, y)], fill=c)
    # Reflexo diagonal da luz da bancada.
    w = x1 - x0
    d.polygon([(x0 + w * 0.55, y0), (x0 + w * 0.75, y0), (x0 + w * 0.35, y1), (x0 + w * 0.15, y1)],
              fill=(255, 255, 255, 18) if False else (40, 46, 58))


def _cracks(d: ImageDraw.ImageDraw, box, rng: random.Random) -> None:
    x0, y0, x1, y1 = box
    cx = rng.randint(x0 + (x1 - x0) // 4, x1 - (x1 - x0) // 4)
    cy = rng.randint(y0 + (y1 - y0) // 5, y0 + (y1 - y0) // 2)
    for _ in range(rng.randint(9, 14)):
        ang = rng.uniform(0, 2 * math.pi)
        x, y = cx, cy
        for _ in range(rng.randint(4, 8)):
            ang += rng.uniform(-0.5, 0.5)
            step = rng.randint(20, 60)
            nx = min(max(x + math.cos(ang) * step, x0), x1)
            ny = min(max(y + math.sin(ang) * step, y0), y1)
            d.line([(x, y), (nx, ny)], fill=(205, 215, 225), width=rng.choice((1, 2)))
            x, y = nx, ny
    for r in (10, 22, 36):
        d.ellipse([cx - r, cy - r * 0.8, cx + r, cy + r * 0.8], outline=(190, 200, 210), width=1)


def _phone(img, rng, *, tablet: bool, defect: str, color=None) -> None:
    d = ImageDraw.Draw(img)
    if tablet:
        box = (262, 110, 762, 690)
    else:
        box = (382, 90, 642, 690)
    _shadow(img, box, 40)
    body = color or rng.choice([(38, 40, 46), (190, 192, 198), (52, 64, 92), (150, 120, 96)])
    d.rounded_rectangle(box, 40 if not tablet else 34, fill=body)
    d.rounded_rectangle(box, 40 if not tablet else 34, outline=tuple(min(255, c + 40) for c in body), width=3)
    inner = (box[0] + 14, box[1] + 16, box[2] - 14, box[3] - 16)
    _screen(d, inner, rng)
    if not tablet:
        d.rounded_rectangle([(box[0] + box[2]) // 2 - 36, inner[1] + 10, (box[0] + box[2]) // 2 + 36, inner[1] + 30],
                            10, fill=(4, 4, 6))
    if defect == "tela":
        _cracks(d, inner, rng)
    elif defect == "conector":
        cx = (box[0] + box[2]) // 2
        d.rounded_rectangle([cx - 26, box[3] - 10, cx + 26, box[3] + 4], 6, fill=(20, 20, 20))
        for i in range(6):
            d.ellipse([cx - 40 + i * 14, box[3] - 4, cx - 30 + i * 14, box[3] + 8], fill=(70, 120, 60))
    elif defect == "bateria":
        d.polygon([(box[0] + 60, box[1] + 260), (box[2] - 50, box[1] + 230), (box[2] - 40, box[1] + 300),
                   (box[0] + 50, box[1] + 330)], outline=(90, 90, 96), width=2)


def _notebook(img, rng, defect: str) -> None:
    d = ImageDraw.Draw(img)
    lid = (232, 90, 792, 450)
    base = [(172, 470), (852, 470), (912, 650), (112, 650)]
    _shadow(img, (150, 100, 880, 640), 24)
    color = rng.choice([(54, 56, 62), (168, 170, 176), (30, 34, 44)])
    d.rounded_rectangle(lid, 18, fill=color)
    screen = (lid[0] + 20, lid[1] + 20, lid[2] - 20, lid[3] - 24)
    _screen(d, screen, rng, lit=defect == "imagem")
    if defect == "imagem":
        for x in range(screen[0], screen[2], 9):
            if rng.random() < 0.35:
                d.line([(x, screen[1]), (x, screen[3])], fill=rng.choice([(200, 40, 140), (40, 200, 90), (230, 230, 240)]))
    if defect == "tela":
        _cracks(d, screen, rng)
    d.polygon(base, fill=tuple(min(255, c + 12) for c in color))
    d.line([(172, 470), (852, 470)], fill=(20, 20, 24), width=6)
    for row in range(5):
        y = 488 + row * 26
        inset = 30 + row * 10
        for k in range(14):
            x = 190 + inset + k * ((640 - 2 * inset + 40) / 14)
            d.rounded_rectangle([x, y, x + 34, y + 18], 4, fill=(22, 24, 28))
    d.rounded_rectangle([430, 612, 594, 642], 6, outline=(28, 30, 34), width=2)
    if defect == "teclado":
        for _ in range(5):
            x, y = rng.randint(300, 720), rng.randint(492, 600)
            d.ellipse([x, y, x + 46, y + 24], fill=(120, 96, 52))


def _desktop(img, rng, defect: str) -> None:
    d = ImageDraw.Draw(img)
    box = (330, 120, 640, 680)
    _shadow(img, box, 14)
    color = rng.choice([(30, 32, 38), (200, 202, 206)])
    d.rounded_rectangle(box, 14, fill=color)
    # Painel lateral aberto: placa-mãe à mostra.
    side = (box[0] + 24, box[1] + 30, box[2] - 24, box[3] - 30)
    d.rectangle(side, fill=(20, 60, 40))
    d.rectangle([side[0] + 30, side[1] + 40, side[0] + 130, side[1] + 140], fill=(150, 152, 158))  # cooler
    for r in range(8, 46, 6):
        d.ellipse([side[0] + 80 - r, side[1] + 90 - r, side[0] + 80 + r, side[1] + 90 + r], outline=(60, 60, 64))
    for i in range(4):
        d.rectangle([side[0] + 160 + i * 18, side[1] + 30, side[0] + 170 + i * 18, side[1] + 170], fill=(30, 30, 34))
    d.rectangle([side[0] + 20, side[1] + 300, side[2] - 20, side[1] + 330], fill=(40, 40, 46))  # placa de vídeo
    d.rectangle([side[0] + 20, side[3] - 110, side[2] - 20, side[3] - 20], fill=(46, 46, 52))  # fonte
    if defect == "poeira":
        for _ in range(260):
            x, y = rng.randint(side[0], side[2]), rng.randint(side[1], side[3])
            d.ellipse([x, y, x + rng.randint(3, 9), y + rng.randint(2, 6)], fill=(150, 140, 120))
    if defect == "fonte":
        d.ellipse([side[0] + 60, side[3] - 96, side[0] + 130, side[3] - 40], fill=(26, 18, 12))
        d.ellipse([side[0] + 76, side[3] - 84, side[0] + 114, side[3] - 52], fill=(70, 40, 20))


def _console(img, rng, defect: str) -> None:
    d = ImageDraw.Draw(img)
    body = (212, 200, 812, 470)
    _shadow(img, body, 40)
    color = rng.choice([(236, 238, 242), (28, 30, 34)])
    d.rounded_rectangle(body, 40, fill=color)
    accent = (20, 22, 26) if color[0] > 128 else (70, 72, 80)
    d.rounded_rectangle([body[0] + 40, body[1] + 110, body[2] - 40, body[1] + 140], 10, fill=accent)
    d.ellipse([body[2] - 110, body[1] + 40, body[2] - 80, body[1] + 70], fill=(60, 120, 230))
    # Controle.
    pad = [(330, 540), (450, 520), (574, 520), (694, 540), (720, 640), (640, 660), (600, 610), (424, 610),
           (384, 660), (304, 640)]
    _shadow(img, (300, 520, 724, 660), 40)
    d.polygon(pad, fill=color)
    d.ellipse([440, 560, 480, 600], fill=accent)
    d.ellipse([544, 560, 584, 600], fill=accent)
    if defect == "aquecimento":
        for _ in range(140):
            x, y = rng.randint(body[0] + 60, body[2] - 60), rng.randint(body[1] + 150, body[3] - 20)
            d.ellipse([x, y, x + 6, y + 4], fill=(140, 130, 110))
    if defect == "hdmi":
        x = (body[0] + body[2]) // 2
        d.rectangle([x - 34, body[3] - 22, x + 34, body[3] - 4], fill=(10, 10, 10))
        d.line([(x - 30, body[3] - 14), (x + 28, body[3] - 10)], fill=(200, 170, 60), width=3)


def _board(img, rng, defect: str) -> None:
    """Close na placa: o que o técnico encontrou (foto interna)."""
    d = ImageDraw.Draw(img)
    box = (130, 110, 894, 660)
    _shadow(img, box, 10)
    d.rounded_rectangle(box, 10, fill=(18, 92, 52))
    for _ in range(90):
        x0, y0 = rng.randint(box[0] + 8, box[2] - 8), rng.randint(box[1] + 8, box[3] - 8)
        if rng.random() < 0.5:
            x1 = min(max(x0 + rng.randint(-160, 160), box[0] + 8), box[2] - 8)
            d.line([(x0, y0), (x1, y0)], fill=(200, 170, 80), width=2)
        else:
            y1 = min(max(y0 + rng.randint(-120, 120), box[1] + 8), box[3] - 8)
            d.line([(x0, y0), (x0, y1)], fill=(200, 170, 80), width=2)
    d.rectangle([420, 300, 600, 470], fill=(24, 24, 28))  # processador
    for i in range(12):
        d.line([(420 + i * 15, 296), (420 + i * 15, 300)], fill=(190, 190, 196), width=3)
    for _ in range(14):
        x, y = rng.randint(170, 840), rng.randint(140, 620)
        d.rectangle([x, y, x + rng.randint(20, 60), y + rng.randint(14, 30)], fill=(30, 30, 34))
    for _ in range(18):
        x, y = rng.randint(170, 860), rng.randint(140, 630)
        d.ellipse([x, y, x + 22, y + 22], fill=(60, 60, 140))
    if defect in ("agua", "conector", "bateria", "tela", "imagem"):
        for _ in range(rng.randint(3, 6)):
            x, y = rng.randint(200, 800), rng.randint(160, 600)
            r = rng.randint(14, 40)
            d.ellipse([x - r, y - r, x + r, y + r], fill=(110, 150, 70))
            d.ellipse([x - r // 2, y - r // 2, x + r // 2, y + r // 2], fill=(170, 190, 110))
    else:
        x, y = rng.randint(250, 750), rng.randint(200, 560)
        d.ellipse([x - 40, y - 30, x + 40, y + 30], fill=(30, 20, 14))
        d.ellipse([x - 18, y - 12, x + 18, y + 12], fill=(80, 50, 24))


def _to_jpeg(img: Image.Image) -> bytes:
    out = io.BytesIO()
    img.save(out, "JPEG", quality=86)
    return out.getvalue()


def defect_for(kind: str, problem: str) -> str:
    """Escolhe o defeito a partir do tipo do aparelho e do problema relatado.

    Quando o problema não aponta um defeito visível, devolve ``geral``: o aparelho
    aparece inteiro e os textos não afirmam um defeito que o cliente não relatou.
    """
    p = problem.lower()
    if any(w in p for w in ("água", "agua", "molh", "líquido", "liquido")):
        return "agua"
    if "sem imagem" in p:
        return "geral"
    if any(w in p for w in ("imagem", "pisca", "listr")):
        return "imagem" if kind == "Notebook" else "tela"
    if any(w in p for w in ("tela", "display", "trinc", "quebr")):
        return "tela"
    if any(w in p for w in ("carreg", "conector", "usb")):
        return "conector"
    if "bateria" in p:
        return "bateria"
    if "teclado" in p:
        return "teclado"
    if "hdmi" in p:
        return "hdmi"
    if any(w in p for w in ("esquent", "aquec", "barulho", "desliga", "lento", "reinici", "travando")):
        return "aquecimento" if kind == "Console" else "poeira"
    if any(w in p for w in ("não liga", "nao liga", "fonte")) and kind == "Computador":
        return "fonte"
    return "geral"


def entry_photo(kind: str, problem: str, seed: int) -> bytes:
    """Foto de entrada: o aparelho como chegou, com o defeito visível."""
    rng = random.Random(seed)
    img = _bench(rng)
    defect = defect_for(kind, problem)
    if kind in ("Celular", "Tablet"):
        _phone(img, rng, tablet=kind == "Tablet", defect=defect)
    elif kind == "Notebook":
        _notebook(img, rng, defect)
    elif kind == "Console":
        _console(img, rng, defect)
    else:
        _desktop(img, rng, defect)
    return _to_jpeg(_grain(img.filter(ImageFilter.GaussianBlur(0.6)), rng))


def diagnosis_photo(kind: str, problem: str, seed: int) -> bytes:
    """Foto interna do diagnóstico: a placa com o ponto do defeito."""
    rng = random.Random(seed * 7 + 3)
    img = _bench(rng)
    _board(img, rng, defect_for(kind, problem))
    return _to_jpeg(_grain(img.filter(ImageFilter.GaussianBlur(0.6)), rng))
