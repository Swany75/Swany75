"""Pinta el estanque alrededor del koi: un bioma por temporada, con el agua limpia o sucia.

Lo usan el bot y el perfil (perfil/pintura.py es un enlace a este fichero), así que solo
depende de numpy y Pillow. Mismo koi, mismo mes y mismo estado = mismos bytes.
"""

import io
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date

import numpy as np
from PIL import Image, ImageDraw, ImageSequence

BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32
TAU = 2 * np.pi

VERDES = [(25, 60, 62), (38, 92, 66), (62, 137, 72), (99, 199, 77)]
FANGO = [(25, 60, 62), (52, 84, 52), (86, 112, 58), (124, 138, 66)]
PETALOS = [(181, 80, 136), (246, 117, 122), (255, 190, 200), (255, 255, 255)]
AMARILLO = (254, 231, 97)


def rgb(texto: str) -> list[tuple[int, ...]]:
    return [tuple(bytes.fromhex(x)) for x in texto.split()]


@dataclass(frozen=True)
class Bioma:
    nombre: str
    agua: list  # 4 tonos, del fondo a la orilla
    turbia: list  # 3 tonos, con el agua sucia
    tierra: list  # 4 tonos, de oscuro a claro
    piedra: list  # 4 tonos
    brillo: tuple
    piedras: int
    encima: Callable  # lo que crece en la orilla y tapa al koi
    vida: Callable  # lo que se mueve en el agua limpia


# --- Medidas


class Medidas:
    """Un estanque de n x n: git-koi dibuja a 256, pero admite otros tamaños."""

    def __init__(self, n):
        self.n, self.c = n, n / 2 - 0.5
        self.extra = (n - 256) / 2  # lo que se aleja la orilla
        self.k = n / 256
        self.Y, self.X = np.mgrid[0:n, 0:n].astype(float)
        self.TRAMA = np.tile(BAYER, (n // 4, n // 4))
        dx, dy = self.X - self.c, self.Y - self.c
        self.D, self.ANG = np.hypot(dx, dy), np.arctan2(dy, dx)
        ondula = (
            1.8 * np.sin(5 * self.ANG + 1) + 1.3 * np.sin(9 * self.ANG + 2.2) + 0.7 * np.sin(17 * self.ANG)
        )
        self.ORILLA = 115 + self.extra + ondula
        self.DISCO, self.AGUA = self.D < 127 + self.extra, self.ORILLA > self.D

    def lienzo(self):
        return Image.new("RGBA", (self.n, self.n))

    def dentro(self, ang, r):
        """Un punto del agua, repartido por todo el estanque."""
        r = r * self.k
        return self.c + r * np.cos(ang), self.c + r * np.sin(ang)

    def orilla(self, ang, r):
        """Un punto pegado a la orilla."""
        r = r + self.extra
        return self.c + r * np.cos(ang), self.c + r * np.sin(ang)

    def vuelta(self, cosas):
        """Las cosas de la orilla, (ángulo, ...), repetidas a la misma distancia si es más larga."""
        largo = (127 + self.extra) / 127
        if largo == 1:
            return cosas
        sale = [((a + TAU * i) / largo, *resto) for i in range(int(largo) + 1) for a, *resto in cosas]
        return [x for x in sale if x[0] < TAU - 0.12]

    def lleva(self, puntos, ang, giro=0.0):
        """Puntos pensados para el estanque de 256, llevados a su sitio en la orilla de este."""
        x, y = self.extra * np.cos(ang), self.extra * np.sin(ang)
        c, s = np.cos(giro), np.sin(giro)
        lejos = [(u - 127.5 + x, v - 127.5 + y) for u, v in puntos]
        return [(self.c + u * c - v * s, self.c + u * s + v * c) for u, v in lejos]

    def cuantos(self, n):
        """Para que haya lo mismo por metro cuadrado."""
        return round(n * self.k**2)


# --- Trazos


def poner(img, mascara, color):
    img[mascara] = (*color, 255)


def tonos(m, img, donde, valor, ramp):
    """Reparte los tonos según valor, de 0 a 1, con trama en los bordes."""
    i = np.clip(np.floor(valor * len(ramp) + (m.TRAMA - 0.5) * 0.8), 0, len(ramp) - 1).astype(int)
    img[donde] = np.array([(*c, 255) for c in ramp], np.uint8)[i[donde]]


class Ruido:
    """Manchas suaves que vuelven al principio cuando fase da la vuelta."""

    def __init__(self, m, escala, semilla, ondas=9):
        g = np.random.RandomState(semilla)
        self.a, self.b = np.zeros((m.n, m.n)), np.zeros((m.n, m.n))
        for _ in range(ondas):
            a, k, p = g.uniform(0, TAU), g.uniform(0.6, 1.4) * TAU / escala, g.uniform(0, TAU)
            fijo = k * (m.X * np.cos(a) + m.Y * np.sin(a)) + p
            self.a += np.sin(fijo) / ondas
            self.b += np.cos(fijo) * g.choice([-1, 1]) / ondas

    def __call__(self, fase=0.0):
        return self.a * np.cos(TAU * fase) + self.b * np.sin(TAU * fase)


def piedra(m, img, x, y, r, ramp, g):
    dx, dy = m.X - x, m.Y - y
    ang = np.arctan2(dy, dx)
    d = np.hypot(dx, dy * 1.15) / (1 + 0.10 * np.sin(3 * ang + g.uniform(0, TAU)) + 0.06 * np.sin(5 * ang))
    roca = d < r
    tonos(m, img, roca, 0.62 - (dx + dy) / (r * 3.2), ramp[1:])
    poner(img, roca & (d > r - 1.2), ramp[0])


# --- Lo que crece en cada orilla


def placas_de_hielo(m, im, g):
    dib = ImageDraw.Draw(im)
    placas = [
        (0.5, 116, 24),
        (0.78, 122, 16),
        (2.35, 117, 26),
        (3.75, 116, 21),
        (4.05, 123, 17),
        (5.4, 118, 23),
    ]
    for a, r, t in m.vuelta(placas):
        x, y = m.orilla(a, r)
        n = 7
        rad = [t * g.uniform(0.72, 1.05) for _ in range(n)]
        p = [(x + q * np.cos(TAU * i / n), y + q * np.sin(TAU * i / n)) for i, q in enumerate(rad)]
        dib.polygon([(u + 1, v + 3) for u, v in p], fill=(95, 180, 216))
        dib.polygon(p, fill=(212, 245, 255), outline=(255, 255, 255))
        dib.polygon([(x + (u - x) * 0.6 - 2, y + (v - y) * 0.6 - 2) for u, v in p], fill=(236, 250, 255))
        dib.line([p[0], (x + 2, y - 1), p[3]], fill=(154, 220, 240))
        dib.line([(x + 2, y - 1), p[5]], fill=(154, 220, 240))


def cerezo(m, im, g):
    dib = ImageDraw.Draw(im)
    arriba = [[(222, 40), (208, 34), (194, 26), (178, 21), (164, 19)], [(214, 37), (222, 52), (226, 66)]]
    abajo = [[(26, 206), (40, 208), (54, 219), (66, 220)], [(40, 208), (46, 197), (44, 187)]]
    ramas = [m.lleva(r, -0.93) for r in arriba] + [m.lleva(r, 2.4) for r in abajo]
    if m.extra:
        ramas += [m.lleva(r, 2.4, 1.6) for r in abajo] + [m.lleva(r, -0.93, 1.7) for r in arriba]
    for r in ramas:
        dib.line(r, fill=(62, 39, 49), width=5, joint="curve")
        dib.line([(x, y - 1) for x, y in r], fill=(115, 62, 57), width=2, joint="curve")
    a = np.array(im)
    for r in ramas:
        for x, y in r[1:]:
            for _ in range(5):
                florecilla(m, a, x + g.randint(-7, 8), y + g.randint(-6, 7), g.randint(2))
    im.paste(Image.fromarray(a))


def florecilla(m, a, x, y, tono):
    for i in range(5):
        px, py = x + 2.6 * np.cos(TAU * i / 5 - 1.57), y + 2.6 * np.sin(TAU * i / 5 - 1.57)
        poner(a, np.hypot(m.X - px, m.Y - py) < 1.9, PETALOS[1 + tono] if i % 2 else PETALOS[2])
    poner(a, np.hypot(m.X - x, m.Y - y) < 1.2, PETALOS[0])


def selva(m, im, g):
    dib = ImageDraw.Draw(im)
    matas = [(0.35, 40, 0.5), (0.6, 34, -0.4), (2.2, 42, 0.5), (2.5, 34, -0.5), (3.95, 42, 0.45)]
    for a, largo, curva in m.vuelta([*matas, (4.25, 32, -0.5), (5.3, 36, 0.5)]):
        helecho(dib, *m.orilla(a, 126), a + np.pi, largo, curva)
    for (a,) in m.vuelta([(1.1,), (3.2,), (4.9,)]):  # hojas grandes
        x, y = m.orilla(a, 119)
        for giro in (-0.6, 0.0, 0.6):
            h = a + np.pi + giro
            ux, uy = np.cos(h), np.sin(h)
            forma = [(0, 0), (6, 5), (14, 5), (22, 0), (14, -5), (6, -5)]
            p = [(x + u * ux - v * uy, y + u * uy + v * ux) for u, v in forma]
            dib.polygon(p, fill=VERDES[2], outline=VERDES[0])
            dib.line([p[0], p[3]], fill=VERDES[3])


def helecho(dib, x, y, rumbo, largo, curva):
    pasos = 13
    for i in range(pasos):
        t = i / pasos
        h = rumbo + curva * t * 1.6
        x2, y2 = x + largo / pasos * np.cos(h), y + largo / pasos * np.sin(h)
        hoja = (1 - t) * 11 + 2
        for s in (1, -1):
            fin = (x + hoja * np.cos(h + s * 1.05), y + hoja * np.sin(h + s * 1.05))
            dib.line([(x + 1, y + 1), (fin[0] + 1, fin[1] + 1)], fill=VERDES[0], width=2)
            dib.line([(x, y), fin], fill=VERDES[3] if s * curva > 0 else VERDES[2], width=2)
        dib.line([(x, y), (x2, y2)], fill=VERDES[1], width=2)
        x, y = x2, y2


def rocas_de_volcan(m, im, g):
    a = np.array(im)
    grandes = [(0.25, 121, 13), (1.9, 121, 14), (3.5, 121, 12), (4.6, 120, 14)]
    chicas = [(0.52, 124, 10), (2.2, 125, 9), (4.9, 124, 10), (5.8, 123, 11)]
    for ang, r, t in m.vuelta(grandes + chicas):
        x, y = m.orilla(ang, r)
        piedra(m, a, x, y, t, rgb("181425 2e2632 463a46 6b5a62"), g)
        grieta = np.abs(np.sin((m.X - x) * 0.33 + 2.2 * np.sin((m.Y - y) * 0.28 + ang))) < 0.13
        dentro = np.hypot(m.X - x, (m.Y - y) * 1.15) < t - 2.5
        poner(a, dentro & grieta, (247, 118, 34))
    im.paste(Image.fromarray(a))


def corales(m, im, g):
    dib = ImageDraw.Draw(im)

    def rama(x, y, h, largo, grosor, color, claro):
        x2, y2 = x + largo * np.cos(h), y + largo * np.sin(h)
        dib.line([(x + 1, y + 2), (x2 + 1, y2 + 2)], fill=(20, 92, 110), width=grosor + 1)
        dib.line([(x, y), (x2, y2)], fill=color, width=grosor)
        if grosor > 2:
            for giro in (-0.55, 0.1, 0.6):
                rama(x2, y2, h + giro, largo * 0.72, grosor - 1, color, claro)
        else:
            dib.ellipse((x2 - 1.5, y2 - 1.5, x2 + 1.5, y2 + 1.5), fill=claro)

    rosa, naranja, lila = rgb("e0527a ffb0c0"), rgb("f77622 fee761"), rgb("8a4fa3 e0a8f0")
    ramas = [(0.55, rosa), (1.75, naranja), (2.6, lila), (3.9, rosa), (4.7, naranja), (5.75, lila)]
    for a, c in m.vuelta(ramas):
        rama(*m.orilla(a, 124), a + np.pi, 12, 4, *c)
    for (a,) in m.vuelta([(1.15,), (3.2,), (5.25,)]):  # estrellas
        x, y = m.orilla(a, 118)
        p = [
            (x + q * np.cos(TAU * i / 10 + a), y + q * np.sin(TAU * i / 10 + a))
            for i, q in enumerate([8, 3.4] * 5)
        ]
        dib.polygon(p, fill=(254, 174, 52), outline=(190, 74, 47))


def juncos(m, im, g):
    dib = ImageDraw.Draw(im)
    for (a,) in m.vuelta([(0.45,), (1.3,), (2.45,), (3.6,), (5.55,)]):
        for i in range(7):
            b = a + (i - 3) * 0.045
            x, y = m.orilla(b, 127)
            h, largo = a + np.pi + (i - 3) * 0.16, g.randint(18, 34)
            medio = (x + largo * 0.5 * np.cos(h), y + largo * 0.5 * np.sin(h))
            f = (medio[0] + largo * 0.5 * np.cos(h + 0.35), medio[1] + largo * 0.5 * np.sin(h + 0.35))
            dib.line(
                [(x, y), medio, f], fill=(28, 66, 74) if i % 2 else (46, 104, 98), width=2, joint="curve"
            )
            if i % 3 == 1:
                dib.line([medio, f], fill=(134, 86, 84), width=4)


# --- Lo que se mueve en el agua limpia


def trozo(m, img, x, y, r=9):
    """La ventana de img alrededor de un punto, y las distancias a él. Mucho más rápido que todo el dibujo."""
    f, c = max(0, int(y) - r), max(0, int(x) - r)
    w = np.s_[f : int(y) + r + 1, c : int(x) + r + 1]
    return img[w], m.X[w] - x, m.Y[w] - y


def girar(dx, dy, g):
    return dx * np.cos(g) + dy * np.sin(g), -dx * np.sin(g) + dy * np.cos(g)


def escarcha(m, img, fase):
    for i in range(m.cuantos(14)):
        t = (fase * 2 + i * 0.37) % 1
        if t < 0.3:
            v, dx, dy = trozo(m, img, *m.dentro(i * 2.4, 24 + (i * 37) % 86))
            r = 3 if 0.1 < t < 0.2 else 1.5
            dx, dy = np.abs(dx), np.abs(dy)
            poner(v, ((dx < 0.6) & (dy < r)) | ((dy < 0.6) & (dx < r)), (255, 255, 255))


def petalos(m, img, fase):
    for i in range(m.cuantos(15)):
        f = TAU * (fase + i * 0.17)
        a = i * 2.4 + 0.3
        w, dx, dy = trozo(m, img, *m.dentro(a + 0.10 * np.sin(f), 20 + (i * 41) % 84 + 4 * np.cos(f)))
        u, v = girar(dx, dy, a + 0.8 * np.sin(f))
        poner(w, (u / 3.6) ** 2 + (v / 2) ** 2 < 1, PETALOS[1 + i % 2])
        poner(w, (np.abs(v) < 0.6) & (np.abs(u) < 2), PETALOS[2 + i % 2])


def hojas(m, img, fase):
    for i in range(m.cuantos(7)):
        f = TAU * (fase + i * 0.29)
        w, dx, dy = trozo(
            m, img, *m.dentro(i * 2.4 + 1 + 0.08 * np.sin(f), 34 + (i * 47) % 68 + 3 * np.cos(f))
        )
        u, v = girar(dx, dy, i + 0.5 * np.sin(f))
        limbo = np.abs(v) < 2.8 * (1 - (u / 6) ** 2)
        poner(w, limbo, (143, 122, 36) if i % 2 else VERDES[3])
        poner(w, limbo & (np.abs(v) < 0.6), VERDES[1])


def burbujas(m, img, fase):
    for i in range(m.cuantos(12)):
        x, y = m.dentro(i * 2.4 + 0.7, 30 + (i * 43) % 74)
        t = (fase * 2 + i * 0.31) % 1
        w, dx, dy = trozo(m, img, x, y - 5 * t)
        d = np.hypot(dx, dy)
        poner(w, np.abs(d - 1 - 4.5 * t) < 0.75, (254, 174, 52) if t < 0.6 else (190, 74, 47))
        if t < 0.35:
            poner(w, d < 1.2, AMARILLO)


def bancos(m, img, fase):
    """Pececillos que dan vueltas pequeñas."""
    grupos = 5 if m.extra else 3
    for i in range(3 * grupos):
        grupo, k = divmod(i, 3)
        f = TAU * (fase + grupo * 0.33) + k * 0.42
        cx, cy = m.dentro(grupo * TAU / grupos + 0.4, 62)
        w, dx, dy = trozo(m, img, cx + (20 + 4 * k) * np.cos(f), cy + (14 + 3 * k) * np.sin(f))
        u, v = girar(dx, dy, np.arctan2(14 * np.cos(f), -20 * np.sin(f)))
        color = (AMARILLO, (255, 176, 192), (255, 255, 255))[grupo % 3]
        poner(w, (u / 3.4) ** 2 + (v / 1.5) ** 2 < 1, color)
        poner(w, (u < -2.4) & (u > -5.2) & (np.abs(v) < (-u - 2) * 0.7), color)


def luna_y_luciernagas(m, img, fase):
    w, x, fila = trozo(m, img, round(m.c - 35.5 * m.k), round(m.c - 49.5 * m.k), 24)
    x = x - np.round(1.8 * np.sin(fila * 0.62 + TAU * 2 * fase) * np.clip((fila + 22) / 30, 0, 1))
    entera = ~((fila > 5) & (fila % 5 == 3))
    poner(w, (np.hypot(x, fila) < 19) & entera, (192, 203, 220))
    poner(w, (np.hypot(x + 2, fila + 2) < 15) & entera, (234, 240, 214))
    poner(w, (np.hypot(x - 5, fila + 4) < 3.5) | (np.hypot(x + 6, fila - 3) < 2.5), (192, 203, 220))
    for i in range(m.cuantos(13)):
        f = TAU * (fase + i * 0.23)
        luz = np.sin(f * 2 + i)
        if luz > -0.3:
            w, dx, dy = trozo(
                m, img, *m.dentro(i * 2.4 + 0.06 * np.sin(f), 40 + (i * 29) % 68 + 4 * np.cos(2 * f))
            )
            r = np.hypot(dx, dy)
            if luz > 0.5:
                poner(w, (r < 3.2) & (r > 2), (143, 122, 36))
            poner(w, r < 1.3, AMARILLO)


BIOMAS = (
    Bioma("hielo", rgb("123a66 17508a 2070a8 4c9fc8"), rgb("2c4a52 3d5f5c 55776a"),
          rgb("7f9fc0 b8cfe4 e2eef8 ffffff"), rgb("4a5678 7484a4 a9b8d0 dfe8f4"), (212, 245, 255), 9,
          placas_de_hielo, escarcha),
    Bioma("cerezos", rgb("17505e 1f6b74 2f8a88 5cb39e"), rgb("34503a 4a6444 667c50"),
          rgb("265c42 3e8948 63a848 9acb62"), rgb("3a4466 5a6988 8b9bb4 c0cbdc"), (196, 240, 224), 16,
          cerezo, petalos),
    Bioma("selva", rgb("0f3f42 14564f 1f7060 3f9470"), rgb("2f4426 44592c 626f38"),
          rgb("1c3524 2f5a30 4a7c38 78a048"), rgb("2e3a3a 4a5a50 6e8068 98a884"), (150, 224, 170), 14,
          selva, hojas),
    Bioma("volcán", rgb("1c2740 26365a 2f4a72 6b4a5a"), rgb("33302a 4a4430 665a38"),
          rgb("181425 2c2430 453842 66545a"), rgb("181425 332a36 50424c 7a6668"), (247, 150, 70), 10,
          rocas_de_volcan, burbujas),
    Bioma("arrecife", rgb("1a7f9c 25a0b0 4cc4c4 9ae4d0"), rgb("3f6a58 577f5e 789468"),
          rgb("b8875a dcb07a f0d09a fff0c8"), rgb("7a5a5a a88078 d0aa98 f0d8c4"), (240, 255, 248), 8,
          corales, bancos),
    Bioma("noche", rgb("1b2a55 23386c 2d4a82 4666a0"), rgb("2a3a3c 3a4c42 50604a"),
          rgb("142a30 1f4040 2e5a50 447868"), rgb("262b44 3a4466 5a6988 8b9bb4"), (139, 170, 214), 13,
          juncos, luna_y_luciernagas),
)  # fmt: skip


def bioma(d: date) -> Bioma:
    return BIOMAS[(d.month - 1) // 2]


# --- El estanque


def destellos(m, img, fase, color):
    for i in range(m.cuantos(16)):
        t = (fase * 2 + i * 0.41) % 1
        if t < 0.4:
            w, dx, dy = trozo(m, img, *m.dentro(i * 2.4 + 0.9, 18 + (i * 31) % 86))
            poner(w, (np.abs(dx) < 7 * np.sin(np.pi * t / 0.4)) & (np.abs(dy - 0.03 * dx**2) < 0.6), color)


def suelo(m: Medidas, b: Bioma, sucia: bool):
    """La orilla y el fondo, que no se mueven. Devuelve lo de debajo del koi y lo de encima."""
    g = np.random.RandomState(7)
    img = np.zeros((m.n, m.n, 4), np.uint8)
    grano = Ruido(m, 26, 5)()
    tonos(m, img, m.DISCO, 0.5 + grano * 0.9 + (m.ORILLA + 6 - m.D) / 60, b.tierra)
    if not sucia:
        tonos(
            m,
            img,
            m.AGUA,
            np.clip((m.D / (116 + m.extra)) ** 2.4 * 0.95 + Ruido(m, 60, 9)() * 0.35, 0, 1),
            b.agua,
        )
    poner(img, (m.ORILLA - m.D < 1.6) & (m.ORILLA - m.D > -1.2), b.tierra[0])
    piedras = round(b.piedras * (127 + m.extra) / 127)
    for i in range(piedras):
        piedra(
            m,
            img,
            *m.orilla(TAU * (i + g.uniform(-0.3, 0.3)) / piedras, g.uniform(116, 122)),
            g.uniform(4, 8),
            b.piedra,
            g,
        )
    im = m.lienzo()
    b.encima(m, im, g)
    encima = np.array(im)
    for capa in (img, encima):
        capa[~m.DISCO] = 0
        capa[(m.D > 125.6 + m.extra) & (capa[..., 3] > 0)] = (*b.tierra[0], 255)
    return img, encima


def algas(m, fase, manchas: Ruido):
    capa = np.zeros((m.n, m.n, 4), np.uint8)
    alga = manchas(fase) - np.clip((m.D - 100 - m.extra) / 14, 0, 1) * 0.3
    poner(capa, alga > 0.38, FANGO[1])
    poner(capa, alga > 0.43, FANGO[2])
    poner(capa, alga + (m.TRAMA - 0.5) * 0.10 > 0.54, FANGO[3])
    capa[~m.AGUA] = 0
    return capa


def mezcla(img, color, cuanto):
    v = img[..., 3] > 0
    img[v, :3] = np.round(img[v, :3] * (1 - cuanto) + np.array(color) * cuanto).astype(np.uint8)


def apagar(img):
    v = img[..., 3] > 0
    c = img[v, :3].astype(float)
    gris = c @ [0.3, 0.59, 0.11]
    img[v, :3] = np.round((c * 0.28 + gris[:, None] * 0.72) * 0.82 + np.array([8, 14, 18])).astype(np.uint8)


# x, y, radio, giro de la muesca, flor
NENUFARES = [
    (112, 118, 23, 0.6, True),
    (148, 134, 17, 2.7, False),
    (120, 153, 12, 4.6, False),
    (197, 60, 15, 2.2, False),
    (180, 46, 10, 0.4, False),
    (58, 196, 17, 5.3, True),
    (81, 209, 11, 3.6, False),
]


def hoja(m, img, cx, cy, r, giro):
    dx, dy = m.X - cx, m.Y - cy
    d, ang = np.hypot(dx, dy), np.arctan2(dy, dx)
    corte = np.abs((ang - giro + np.pi) % TAU - np.pi)
    dentro = (d <= r) & ~((corte < 0.30) & (d > 2))
    luz = -(dx + dy) / (r * 1.6)  # viene de arriba a la izquierda
    poner(img, dentro, VERDES[2])
    poner(img, dentro & (luz + m.TRAMA - 0.5 > 0.45), VERDES[3])
    poner(img, dentro & (luz + m.TRAMA - 0.5 < -0.45), VERDES[1])
    nervio = np.abs((ang - giro) % (TAU / 7) - TAU / 14) * d < 0.6
    poner(img, dentro & nervio & (d > 3) & (d < r - 2), VERDES[1])
    lados = np.zeros_like(dentro)
    for eje in (0, 1):
        for s in (-1, 1):
            lados |= ~np.roll(dentro, s, eje)
    poner(img, dentro & lados, VERDES[0])


def flor(m, img, cx, cy, r, giro):
    dx, dy = m.X - cx, m.Y - cy
    for capa, (largo, n, color) in enumerate(
        [(r, 8, 0), (r * 0.86, 8, 1), (r * 0.62, 6, 2), (r * 0.42, 6, 3)]
    ):
        for i in range(n):
            a = giro + TAU * (i + (0.5 if capa >= 2 else 0)) / n
            u, v = dx * np.cos(a) + dy * np.sin(a), -dx * np.sin(a) + dy * np.cos(a)
            petalo = ((u - largo / 2) / (largo / 2)) ** 2 + (v / (largo * 0.2 + 0.4)) ** 2 <= 1
            poner(img, petalo, PETALOS[color])
    poner(img, np.hypot(dx, dy) <= r * 0.2, AMARILLO)


def dibujar_nenufares(m):
    """Cada uno por separado: al moverse solo cambian de sitio."""
    centro, arriba, abajo = NENUFARES[:3], NENUFARES[3:5], NENUFARES[5:]
    grupos = [(centro, None, 0), (arriba, -0.8, 0), (abajo, 2.3, 0)]
    if m.extra:
        grupos += [(abajo, 2.3, 1.5), (arriba, -0.8, 1.6)]
    sale = []
    for plantas, hacia, vuelta in grupos:
        for cx, cy, r, giro, con_flor in plantas:
            x, y = (cx + m.extra, cy + m.extra) if hacia is None else m.lleva([(cx, cy)], hacia, vuelta)[0]
            capa = np.zeros((m.n, m.n, 4), np.uint8)
            hoja(m, capa, x, y, r, giro)
            if con_flor:
                flor(m, capa, x - 2, y - 2, r * 0.62, 0.2)
            sale.append(capa)
    return sale


def encimar(img, capa):
    v = capa[..., 3] > 0
    img[v] = capa[v]


NOCHE = (14, 18, 48)
TINTA = (24, 20, 37)
# Lo que echa de menos, en pixel art: cada letra es un color
COLORES = {"o": TINTA, "n": (247, 118, 34), "c": (254, 174, 52), "r": (228, 59, 68), "v": (199, 226, 70)}
COLORES |= {"V": (143, 178, 40), "b": (255, 255, 255)}
ANTOJOS = {
    "hungry": """
...ooooo..o
..occccno.o
.occnnnnnor
ocnnoooonro
ocno...oor.
ocnoo...o..
.ocnno.....
..onnroo...
...ooorro..
.....oooo..""",
    "bored": """
...ooooo...
..obvvvbo..
.obvvvvvbo.
obvvvvvvvbo
obvvvvvvvbo
ovbvvvvvbVo
ovbvvvvvbVo
.ovbvvvbVo.
..oVbbbVo..
...ooooo...""",
}


def sello(img, dibujo: str, x, y, color=None, doble=1):
    filas = ["".join(c * doble for c in f) for f in dibujo.strip("\n").split("\n") for _ in range(doble)]
    alto, ancho = len(filas), max(map(len, filas))
    for j, fila in enumerate(filas):
        for i, letra in enumerate(fila):
            f, c = round(y) - alto // 2 + j, round(x) - ancho // 2 + i
            if letra != "." and 0 <= f < len(img) and 0 <= c < len(img) and img[f, c, 3]:
                img[f, c] = (*(color or COLORES[letra]), 255)


def centro(m, koi):
    """El centro del pez, y hacia dónde está el del estanque, que es donde hay sitio."""
    dentro = koi[..., 3] > 0
    if not dentro.any():
        return m.c, m.c, 0.0, 0.0, 0.0
    x, y = m.X[dentro].mean(), m.Y[dentro].mean()
    lejos = np.hypot(m.c - x, m.c - y)
    return x, y, (m.c - x) / max(lejos, 1), (m.c - y) / max(lejos, 1), lejos


def pensamiento(m, img, koi, fase, antojo):
    x, y, ux, uy, lejos = centro(m, koi)
    lejos = min(lejos, 60)
    flota = 1.5 * np.sin(TAU * 2 * fase)
    if lejos > 40:
        for r, a in ((2.2, 20), (3.4, 29)):
            d = np.hypot(m.X - x - a * ux, m.Y - y - a * uy - flota)
            poner(img, d < r + 1, TINTA)
            poner(img, d < r, (255, 255, 255))
    x, y = x + lejos * ux, y + lejos * uy + flota
    for crece, color in ((1.2, TINTA), (0, (255, 255, 255))):
        nube = np.zeros((m.n, m.n), bool)
        for dx, dy, r in ((-11, 1, 11), (11, 1, 11), (-4, -6, 13), (6, -6, 11), (0, 7, 11)):
            nube |= np.hypot(m.X - x - dx, m.Y - y - dy) < r + crece
        poner(img, nube & m.DISCO, color)
    sello(img, ANTOJOS[antojo], x, y, doble=2)


def zetas(m, img, koi, fase):
    x, y, ux, uy, _ = centro(m, koi)
    for i, lado in enumerate((5, 7, 9)):
        t = (fase * 2 + i / 3) % 1
        if t < 0.85:
            z = "\n".join(
                "".join("o" if f in (0, lado - 1) or c == lado - 1 - f else "." for c in range(lado))
                for f in range(lado)
            )
            px, py = x + 14 * ux + 8 + 10 * t + 3 * np.sin(TAU * t), y + 14 * uy - 8 - 34 * t
            sello(img, z, px + 1, py + 1, TINTA)
            sello(img, z, px, py, (234, 240, 255))


def aspecto(estado: dict | None) -> dict:
    """Qué hay que pintar según lo que publica el bot. Sin estado, el estanque limpio."""
    e = estado or {}
    sucia, enfermo = e.get("water") == "dirty", e.get("health") == "sick"
    cuidado = e.get("care") == "great" and not (sucia or enfermo)
    antojo = e["mood"] if e.get("mood") in ANTOJOS and not enfermo else None
    return {"sucia": sucia, "enfermo": enfermo, "cuidado": cuidado, "antojo": antojo}


def pintar(
    gif: bytes, hoy: date, sucia=False, enfermo=False, cuidado=False, antojo=None, dormido=False
) -> bytes:
    """El koi de `gif`, sobre fondo transparente y ampliado al doble, en el estanque de esa fecha."""
    b = bioma(hoy)
    origen = Image.open(io.BytesIO(gif))
    total, m = origen.n_frames, Medidas(origen.size[0] // 2)
    fondo, orilla = suelo(m, b, sucia)
    turbio, manchas = Ruido(m, 95, 3), Ruido(m, 30, 11)
    if sucia:
        mezcla(orilla, FANGO[1], 0.25)
    flores = dibujar_nenufares(m) if cuidado else []
    ritmo = (1.7 if enfermo else 1) * (1.6 if dormido else 1.25 if antojo == "bored" else 1)
    peli = Pelicula()
    for i, f in enumerate(ImageSequence.Iterator(origen)):
        fase = i / total
        lento = fase if not m.extra else i // 10 * 10 / total  # por encima de 256, el agua pesaría demasiado
        koi = np.array(f.convert("RGBA"))[::2, ::2].copy()
        koi[~m.DISCO] = 0
        if enfermo:
            apagar(koi)
        img = fondo.copy()
        if sucia:
            mezcla(koi, FANGO[2], 0.30)
            tonos(m, img, m.AGUA & (m.ORILLA - m.D >= 1.6), 0.4 + turbio(lento) * 0.9, b.turbia)
        else:
            b.vida(m, img, fase)
            destellos(m, img, fase, b.brillo)
        sombra = np.roll(koi[..., 3] > 0, (6, 4), (0, 1)) & m.DISCO
        img[sombra, :3] = (img[sombra, :3] * 0.66).astype(np.uint8)
        encimar(img, koi)
        if sucia:
            encimar(img, algas(m, fase if not m.extra else i // 3 * 3 / total, manchas))
        for j, capa in enumerate(flores):
            mueve = round(1.4 * np.cos(TAU * (fase + j * 0.43))), round(1.4 * np.sin(TAU * (fase + j * 0.29)))
            encimar(img, np.roll(capa, mueve, (0, 1)))
        encimar(img, orilla)
        if dormido:
            mezcla(img, NOCHE, 0.5)
            zetas(m, img, koi, fase)
        elif antojo:
            pensamiento(m, img, koi, fase, antojo)
        peli.foto(img, round(f.info["duration"] * ritmo / 10) * 10)
    return peli.gif()


class Pelicula:
    """Junta las fotos ya con sus números de color: en RGBA no cabrían en la memoria del bot."""

    def __init__(self):
        self.numero = np.zeros(1 << 24, np.uint8)
        self.paleta = [0, 0, 0]
        self.fotos, self.tiempos = [], []

    def foto(self, img, tiempo):
        visto = img[..., 3] > 0
        clave = img[..., 0].astype(np.int32) << 16 | img[..., 1].astype(np.int32) << 8 | img[..., 2]
        nuevos = np.unique(clave[visto & (self.numero[clave] == 0)])
        desde = len(self.paleta) // 3
        if desde + len(nuevos) > 256:
            raise ValueError("Demasiados colores para un GIF")
        self.numero[nuevos] = np.arange(desde, desde + len(nuevos))
        self.paleta += [int(c) >> s & 255 for c in nuevos for s in (16, 8, 0)]
        self.fotos.append(self.numero[clave] * visto)
        self.tiempos.append(tiempo)

    def _ampliadas(self):
        for a in self.fotos:
            im = Image.fromarray(a.repeat(2, 0).repeat(2, 1))
            im.putpalette(self.paleta)
            yield im

    def gif(self) -> bytes:
        s, ims = io.BytesIO(), self._ampliadas()
        # disposal=1: cada foto solo guarda lo que cambia. Vale porque el disco nunca se destapa.
        next(ims).save(s, "GIF", save_all=True, append_images=ims, duration=self.tiempos, loop=0,
                       transparency=0, background=0, disposal=1, optimize=False)  # fmt: skip
        return s.getvalue()
