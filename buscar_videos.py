# -*- coding: utf-8 -*-
"""
Busca en YouTube el mejor tutorial (en espanol) de cada ejercicio de la
biblioteca y guarda los IDs en videos.json.

Uso:
    py buscar_videos.py              -> busca todos los que faltan
    py buscar_videos.py --forzar     -> vuelve a buscar todos
    py buscar_videos.py sentadilla   -> solo los que coinciden con "sentadilla"

No necesita API key: usa la pagina publica de resultados de YouTube.
Si YouTube bloquea la busqueda, el script lo avisa y la app igual funciona
mostrando un link de busqueda como respaldo.
"""

import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
from ejercicios import EJERCICIOS  # noqa: E402

VIDEOS_PATH = os.path.join(BASE, "videos.json")
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")


def cargar():
    if os.path.exists(VIDEOS_PATH):
        with open(VIDEOS_PATH, encoding="utf-8") as f:
            return json.load(f)
    return {}


def guardar(data):
    with open(VIDEOS_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def buscar_video(consulta):
    """Devuelve (video_id, titulo) del primer resultado, o (None, None)."""
    q = urllib.parse.quote_plus(consulta)
    url = f"https://www.youtube.com/results?search_query={q}&sp=EgIQAQ%3D%3D"  # sp: solo videos cortos/comunes
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Accept-Language": "es-AR,es;q=0.9",
    })
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            html = resp.read().decode("utf-8", "ignore")
    except Exception as e:  # noqa: BLE001
        return None, None, str(e)

    # primer videoId del resultado
    m = re.search(r'"videoId":"([\w-]{11})"', html)
    if not m:
        return None, None, "sin resultados"
    vid = m.group(1)
    # intenta recuperar el titulo
    t = re.search(r'"videoId":"' + re.escape(vid) +
                  r'".{0,4000}?"title":\{"runs":\[\{"text":"([^"]+)"', html)
    titulo = t.group(1) if t else consulta
    return vid, titulo, None


def main():
    filtro = None
    forzar = "--forzar" in sys.argv
    for a in sys.argv[1:]:
        if not a.startswith("--"):
            filtro = a

    datos = cargar()
    pendientes = []
    for e in EJERCICIOS:
        if filtro and filtro.lower() not in e["nombre"].lower() and filtro.lower() not in e["id"]:
            continue
        if not forzar and e["id"] in datos:
            continue
        pendientes.append(e)

    if not pendientes:
        print("Nada para buscar. videos.json ya esta completo.")
        return

    print(f"Buscando {len(pendientes)} videos de YouTube...\n")
    ok = fallos = 0
    for i, e in enumerate(pendientes, 1):
        vid, titulo, err = buscar_video(e["q"])
        if vid:
            datos[e["id"]] = dict(video=vid, titulo=titulo)
            ok += 1
            print(f"  [{i}/{len(pendientes)}] OK   {e['nombre']} -> {vid}")
        else:
            fallos += 1
            print(f"  [{i}/{len(pendientes)}] --   {e['nombre']} ({err})")
        guardar(datos)
        time.sleep(1.2)  # somos respetuosos con YouTube

    print(f"\nListo: {ok} encontrados, {fallos} sin video (quedan con link de busqueda).")
    print(f"Guardado en {VIDEOS_PATH}")


if __name__ == "__main__":
    main()
