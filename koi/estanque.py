"""El koi del perfil según cómo lo cuidan en Discord. Lo ejecuta .github/workflows/koi.yml.

  estanque.py cuerpo                           el cuerpo de git-koi que toca este mes
  estanque.py votos <snapshot.json>            suma EXTRA a los lenguajes
  estanque.py pintar <base.gif> <estado> <dir> koi-base.gif, koi.gif y status.svg

El estado viene de un repositorio aparte y solo se aceptan los valores de ESTADO. Si falta,
es viejo o no se entiende, sale el koi normal. Mismo koi y mismo estado = mismos bytes.
"""

import io
import json
import sys
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
from PIL import Image, ImageSequence

CUERPOS = ("platinum", "white", "asagi", "gold", "tea", "black")  # de dos en dos meses, desde enero
EXTRA = {"JavaScript": 1}  # trabajo que no está en un repositorio público: Hero Motorclub
ESTADO = {
    "version": (1,),
    "health": ("ok", "sick"),
    "water": ("clean", "dirty"),
    "mood": ("happy", "calm", "hungry", "bored"),
    "care": ("normal", "great"),
}
CADUCA = 2  # días

# Endesga 32, la paleta del koi
VERDES = [(25, 60, 62), (38, 92, 66), (62, 137, 72), (99, 199, 77)]
FANGO = [(25, 60, 62), (52, 84, 52), (86, 112, 58), (124, 138, 66)]
AGUA = [(44, 78, 62), (53, 90, 62), (64, 102, 62)]
PETALOS = [(181, 80, 136), (246, 117, 122), (255, 190, 200), (255, 255, 255)]
AMARILLO = (254, 231, 97)
TINTA = (24, 20, 37)
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32
N = 256  # el koi está dibujado a 256 y ampliado al doble
Y, X = np.mgrid[0:N, 0:N].astype(float)
TRAMA = np.tile(BAYER, (N // 4, N // 4))
TAU = 2 * np.pi

# x, y, radio, giro de la muesca, flor
NENUFARES = [
    (112, 118, 23, 0.6, True),
    (148, 134, 17, 2.7, False),
    (120, 153, 12, 4.6, False),
    (222, 34, 17, 2.2, False),
    (200, 20, 10, 0.4, False),
    (30, 222, 19, 5.3, True),
    (55, 238, 11, 3.6, False),
]


def poner(img, mascara, color):
    img[mascara] = (*color, 255)


def hoja(img, cx, cy, r, giro):
    dx, dy = X - cx, Y - cy
    d, ang = np.hypot(dx, dy), np.arctan2(dy, dx)
    corte = np.abs((ang - giro + np.pi) % TAU - np.pi)
    dentro = (d <= r) & ~((corte < 0.30) & (d > 2))
    luz = -(dx + dy) / (r * 1.6)  # viene de arriba a la izquierda
    poner(img, dentro, VERDES[2])
    poner(img, dentro & (luz + TRAMA - 0.5 > 0.45), VERDES[3])
    poner(img, dentro & (luz + TRAMA - 0.5 < -0.45), VERDES[1])
    nervio = np.abs((ang - giro) % (TAU / 7) - TAU / 14) * d < 0.6
    poner(img, dentro & nervio & (d > 3) & (d < r - 2), VERDES[1])
    lados = np.zeros_like(dentro)
    for eje in (0, 1):
        for s in (-1, 1):
            lados |= ~np.roll(dentro, s, eje)
    poner(img, dentro & lados, VERDES[0])


def flor(img, cx, cy, r, giro):
    dx, dy = X - cx, Y - cy
    for capa, (largo, n, color) in enumerate(
        [(r, 8, 0), (r * 0.86, 8, 1), (r * 0.62, 6, 2), (r * 0.42, 6, 3)]
    ):
        for i in range(n):
            a = giro + TAU * (i + (0.5 if capa >= 2 else 0)) / n
            u, v = dx * np.cos(a) + dy * np.sin(a), -dx * np.sin(a) + dy * np.cos(a)
            petalo = ((u - largo / 2) / (largo / 2)) ** 2 + (v / (largo * 0.2 + 0.4)) ** 2 <= 1
            poner(img, petalo, PETALOS[color])
    poner(img, np.hypot(dx, dy) <= r * 0.2, AMARILLO)


def nenufares(img, fase):
    for i, (cx, cy, r, giro, con_flor) in enumerate(NENUFARES):
        x = cx + round(1.4 * np.sin(TAU * (fase + i * 0.29)))
        y = cy + round(1.4 * np.cos(TAU * (fase + i * 0.43)))
        hoja(img, x, y, r, giro)
        if con_flor:
            flor(img, x - 2, y - 2, r * 0.62, 0.2)


def ruido(fase, escala, semilla):
    """Manchas suaves que vuelven al principio cuando fase da la vuelta."""
    g = np.random.RandomState(semilla)
    s = np.zeros((N, N))
    for _ in range(9):
        a, k, p = g.uniform(0, TAU), g.uniform(0.6, 1.4) * TAU / escala, g.uniform(0, TAU)
        s += np.sin(k * (X * np.cos(a) + Y * np.sin(a)) + p + TAU * fase * g.choice([-1, 1]))
    return s / 9


def agua_sucia(fase):
    """Lo de debajo del koi (agua turbia) y lo de encima (algas)."""
    debajo, encima = np.zeros((N, N, 4), np.uint8), np.zeros((N, N, 4), np.uint8)
    dx, dy = X - 127.5, Y - 127.5
    d, ang = np.hypot(dx, dy), np.arctan2(dy, dx)
    orilla = 121 + 2.2 * np.sin(5 * ang + TAU * fase) + 1.6 * np.sin(8 * ang - TAU * fase + 1)
    turbio = ruido(fase, 95, 3) + (TRAMA - 0.5) * 0.10
    poner(debajo, d < orilla, FANGO[0])
    dentro = d < orilla - 2
    poner(debajo, dentro, AGUA[0])
    poner(debajo, dentro & (turbio > 0.02), AGUA[1])
    poner(debajo, dentro & (turbio > 0.24), AGUA[2])
    alga = ruido(fase, 30, 11) - np.clip((d - 98) / 14, 0, 1) * 0.6
    poner(encima, alga > 0.40, FANGO[1])
    poner(encima, alga > 0.45, FANGO[2])
    poner(encima, alga + (TRAMA - 0.5) * 0.10 > 0.56, FANGO[3])
    return debajo, encima


def mezcla(img, color, cuanto):
    v = img[..., 3] > 0
    img[v, :3] = np.round(img[v, :3] * (1 - cuanto) + np.array(color) * cuanto).astype(np.uint8)


def apagar(img):
    v = img[..., 3] > 0
    c = img[v, :3].astype(float)
    gris = c @ [0.3, 0.59, 0.11]
    img[v, :3] = np.round((c * 0.28 + gris[:, None] * 0.72) * 0.82 + np.array([8, 14, 18])).astype(np.uint8)


def pintar(gif: bytes, sucia=False, enfermo=False, cuidado=False) -> bytes:
    if not (sucia or enfermo or cuidado):
        return gif
    origen = Image.open(io.BytesIO(gif))
    total = origen.n_frames
    fotos, tiempos = [], []
    for i, f in enumerate(ImageSequence.Iterator(origen)):
        tiempos.append(round(f.info["duration"] * (1.7 if enfermo else 1) / 10) * 10)
        koi = np.array(f.convert("RGBA"))[::2, ::2].copy()
        if enfermo:
            apagar(koi)
        if sucia:
            mezcla(koi, FANGO[2], 0.30)
            lienzo, encima = agua_sucia(i / total)
        else:
            lienzo, encima = np.zeros_like(koi), np.zeros_like(koi)
            if cuidado and not enfermo:
                nenufares(encima, i / total)
        for capa in (koi, encima):
            v = capa[..., 3] > 0
            lienzo[v] = capa[v]
        fotos.append(lienzo)
    return guardar(np.stack(fotos), tiempos)


def guardar(fotos, tiempos) -> bytes:
    visto = fotos[..., 3] > 0
    clave = fotos[..., 0].astype(np.int32) << 16 | fotos[..., 1].astype(np.int32) << 8 | fotos[..., 2]
    colores, indice = np.unique(clave[visto], return_inverse=True)
    assert len(colores) < 256, len(colores)
    idx = np.zeros(clave.shape, np.uint8)
    idx[visto] = indice + 1
    paleta = [0, 0, 0] + [int(c) >> s & 255 for c in colores for s in (16, 8, 0)]
    ims = []
    for a in idx:
        im = Image.fromarray(a.repeat(2, 0).repeat(2, 1))
        im.putpalette(paleta)
        ims.append(im)
    b = io.BytesIO()
    ims[0].save(
        b,
        "GIF",
        save_all=True,
        append_images=ims[1:],
        duration=tiempos,
        loop=0,
        transparency=0,
        background=0,
        disposal=2,
        optimize=False,
    )
    return b.getvalue()


def leer_estado(texto: str, hoy: date) -> dict | None:
    try:
        e = json.loads(texto)
        dias = (hoy - date.fromisoformat(e["day"])).days
        bien = all(e[c] in valores for c, valores in ESTADO.items())
    except (ValueError, TypeError, KeyError):
        return None
    return e if bien and -1 <= dias <= CADUCA else None


def letrero(e: dict | None) -> str:
    texto = "just swimming"
    if e:
        texto = f"mood: {e['mood']} · water: {e['water']}" + (" · sick" if e["health"] == "sick" else "")
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="420" height="24" role="img">'
        f"<title>{texto}</title>"
        '<text x="210" y="16" text-anchor="middle" fill="#8b949e" font-size="13" '
        f'font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace">{texto}</text></svg>\n'
    )


def votos(snapshot: dict) -> dict:
    colores = snapshot["language_colors"] or {}
    usados = {r["repository_id"] for r in snapshot["repositories"]}
    libres = (i for i in range(1, 1000) if i not in usados)
    for lenguaje, cuantos in EXTRA.items():
        if lenguaje in colores:  # sin su color, git-koi no sabría pintarlo
            for _ in range(cuantos):
                repo = {"repository_id": next(libres), "visibility": "public", "is_fork": False}
                snapshot["repositories"].append(repo | {"primary_language": lenguaje})
    return snapshot


def main(orden: str, *a: str) -> None:
    hoy = datetime.now(ZoneInfo("Europe/Madrid")).date()
    if orden == "cuerpo":
        print(CUERPOS[(hoy.month - 1) // 2])
    elif orden == "votos":
        f = Path(a[0])
        f.write_text(json.dumps(votos(json.loads(f.read_text()))))
    elif orden == "pintar":
        base, estado, salida = Path(a[0]).read_bytes(), Path(a[1]), Path(a[2])
        e = leer_estado(estado.read_text(errors="replace") if estado.exists() else "", hoy)
        gif = base
        if e:
            sucia, enfermo = e["water"] == "dirty", e["health"] == "sick"
            gif = pintar(base, sucia, enfermo, e["care"] == "great" and not (sucia or enfermo))
        (salida / "koi-base.gif").write_bytes(base)
        (salida / "koi.gif").write_bytes(gif)
        (salida / "status.svg").write_text(letrero(e))
        print("Estado:", e or "no hay; koi normal")


if __name__ == "__main__":
    main(*sys.argv[1:])
