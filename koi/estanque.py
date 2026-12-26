"""El koi del perfil según cómo lo cuidan en Discord. Lo ejecuta .github/workflows/koi.yml.

  estanque.py cuerpo                           el cuerpo de git-koi que toca este mes
  estanque.py votos <snapshot.json>            suma EXTRA a los lenguajes
  estanque.py pintar <base.gif> <estado> <dir> koi-base.gif, koi.gif y status.svg

El estado viene de un repositorio aparte y solo se aceptan los valores de ESTADO. Si falta,
es viejo o no se entiende, sale el estanque limpio. Mismo koi y mismo estado = mismos bytes.
El dibujo está en pintura.py, que va siempre a su lado.
"""

import io
import json
import sys
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pintura
from PIL import Image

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


def base_propia(*rutas: Path) -> bytes | None:
    """Un dibujo base que sustituye al de git-koi, si lo hay y tiene su misma forma."""
    for ruta in rutas:
        try:
            gif = ruta.read_bytes()
            im = Image.open(io.BytesIO(gif), formats=["GIF"])
            if (
                im.size[0] == im.size[1]
                and im.size[0] in range(512, 801, 8)
                and im.n_frames <= 200
                and len(gif) < 5_000_000
            ):
                return gif
        except (OSError, ValueError, SyntaxError, Image.DecompressionBombError):
            pass
    return None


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
        # La copia de la última vez, por si hoy no se ha podido leer el otro repositorio
        if propia := base_propia(estado.parent / "base.gif", salida / "base.gif"):
            base = propia
            (salida / "base.gif").write_bytes(propia)
        e = leer_estado(estado.read_text(errors="replace") if estado.exists() else "", hoy)
        gif = pintura.pintar(base, hoy, **pintura.aspecto(e))
        (salida / "koi-base.gif").write_bytes(base)
        (salida / "koi.gif").write_bytes(gif)
        (salida / "status.svg").write_text(letrero(e))
        print("Estado:", e or "no hay; estanque limpio")


if __name__ == "__main__":
    main(*sys.argv[1:])
