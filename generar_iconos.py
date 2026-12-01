# -*- coding: utf-8 -*-
"""
Genera los iconos PNG de la PWA a partir del diseño del favicon SVG.
Uso: py generar_iconos.py
Salida: static/icon-192.png, static/icon-512.png,
        static/icon-maskable-512.png, static/apple-touch-icon.png
"""
import os

from PIL import Image, ImageDraw

BASE = os.path.dirname(os.path.abspath(__file__))
STATIC = os.path.join(BASE, "static")

FONDO = (13, 21, 18)        # #0d1512
VERDE = (61, 220, 132)      # #3ddc84
VERDE_2 = (43, 191, 111)    # #2bbf6f
VERDE_3 = (87, 230, 155)    # #57e69b


def dibujar_logo(d, u, ox=0.0, oy=0.0, esc=1.0):
    """Dibuja el bambu en unidades de 40x40, escalado por u (px por unidad)."""
    def p(x, y):
        return ((ox + x * esc) * u, (oy + y * esc) * u)

    def rr(x0, y0, x1, y1, radio, color):
        d.rounded_rectangle([p(x0, y0), p(x1, y1)], radius=radio * u * esc,
                            fill=color)

    def tri(pts, color):
        d.polygon([p(*q) for q in pts], fill=color)

    rr(14, 6, 21, 34, 3, VERDE)
    rr(23, 12, 29, 34, 3, VERDE_2)
    tri([(14, 16), (4, 12), (12, 20)], VERDE)
    tri([(29, 24), (38, 20), (31, 28)], VERDE_2)
    tri([(14, 9), (7, 4), (13, 13)], VERDE_3)


def icono(tam, nombre, maskable=False):
    """Crea un icono cuadrado de 'tam' px."""
    # se dibuja en 4x y se reduce: borde suave (antialiasing)
    S = 4
    img = Image.new("RGB", (tam * S, tam * S), FONDO)
    d = ImageDraw.Draw(img)

    if maskable:
        # zona segura de Android: el logo ocupa el 60% central
        esc = 0.60
        ox = (40 - 40 * esc) / 2
        oy = ox
        dibujar_logo(d, tam * S / 40, ox=ox, oy=oy, esc=esc)
    else:
        # icono normal: logo casi a sangre, como el favicon
        margen = 3.0
        esc = (40 - margen * 2) / 40
        dibujar_logo(d, tam * S / 40, ox=margen, oy=margen, esc=esc)

    img = img.resize((tam, tam), Image.LANCZOS)
    ruta = os.path.join(STATIC, nombre)
    img.save(ruta, "PNG", optimize=True)
    print("ok", nombre, img.size)


def main():
    icono(192, "icon-192.png")
    icono(512, "icon-512.png")
    icono(512, "icon-maskable-512.png", maskable=True)
    icono(180, "apple-touch-icon.png")
    print("Listos en", STATIC)


if __name__ == "__main__":
    main()
