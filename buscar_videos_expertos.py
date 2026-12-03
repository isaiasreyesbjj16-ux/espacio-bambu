# -*- coding: utf-8 -*-
"""
Busca el tutorial de cada ejercicio en los canales de los referentes elegidos.

Uso:
    py buscar_videos_expertos.py              -> solo los que no tienen autor
    py buscar_videos_expertos.py --forzar     -> vuelve a buscar todos
    py buscar_videos_expertos.py sentadilla   -> solo los que coinciden

Los datos de los referentes estan en `expertos.json` y que experto corresponde
a cada ejercicio en `mapeo_ejercicios.json`. El resultado se guarda en
`videos.json` con: video, titulo, autor, autor_url y experto.

No usa API key: busca en la pagina publica de YouTube y valida el canal con
el endpoint oEmbed (asi evita atribuir un video al experto equivocado).
"""

import json
import os
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
from ejercicios import EJERCICIOS, RETIRADOS  # noqa: E402

VIDEOS_PATH = os.path.join(BASE, "videos.json")
EXPERTOS_PATH = os.path.join(BASE, "expertos.json")
MAPEO_PATH = os.path.join(BASE, "mapeo_ejercicios.json")
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")


def cargar(ruta, por_defecto):
    if os.path.exists(ruta):
        with open(ruta, encoding="utf-8") as f:
            return json.load(f)
    return por_defecto


def guardar(ruta, datos):
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)


def normalizar(s):
    s = unicodedata.normalize("NFKD", s or "")
    return "".join(c for c in s if not unicodedata.combining(c)).lower().strip()


def buscar_ids(consulta, tope=6):
    """Primeros videoIds de la busqueda publica de YouTube."""
    url = "https://www.youtube.com/results?" + urllib.parse.urlencode({
        "search_query": consulta,
        "sp": "EgIQAQ%3D%3D",  # filtro "video"
    })
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Accept-Language": "es-AR,es;q=0.9",
    })
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            html = resp.read().decode("utf-8", "ignore")
    except Exception:  # noqa: BLE001
        return []
    ids = []
    for m in re.finditer(r'"videoId":"([\w-]{11})"', html):
        vid = m.group(1)
        if vid not in ids:
            ids.append(vid)
        if len(ids) >= tope:
            break
    return ids


def datos_video(vid):
    """Devuelve (titulo, canal) desde oEmbed, sin descargar el video."""
    url = "https://www.youtube.com/oembed?" + urllib.parse.urlencode({
        "url": "https://www.youtube.com/watch?v=" + vid,
        "format": "json",
    })
    try:
        with urllib.request.urlopen(url, timeout=10) as resp:
            d = json.load(resp)
        return d.get("title"), d.get("author_name")
    except Exception:  # noqa: BLE001
        return None, None


def es_del_experto(canal, experto):
    n = normalizar(canal)
    return any(normalizar(alias) in n for alias in experto.get("canales", []))


def palabras_para(e):
    """Palabras que DEBEN aparecer en el titulo para aceptar el video."""
    idd = e["id"]
    # Las reglas especificas van primero: asi "clavas_swings" no acepta un
    # video de "clavas_circulos" del mismo canal.
    reglas = [
        # --- kettlebell y mazas (primero, para no confundirlos con mancuernas/clavas) ---
        ("sentadilla_goblet_kettlebell", ["kettlebell", "goblet"]),
        ("peso_muerto_kettlebell", ["kettlebell deadlift", "kettlebell", "peso muerto con kettlebell"]),
        ("press_kettlebell", ["kettlebell press", "kettlebell", "press con kettlebell"]),
        ("caminata_farmer_kettlebell", ["kettlebell carry", "farmer carry", "kettlebell", "farmer"]),
        ("maza_360", ["mace 360", "360", "mace circle", "maza"]),
        ("maza_10_a_2", ["10 to 2", "10-2", "mace", "maza"]),
        ("maza_paseo", ["mace carry", "mace walk", "maza"]),
        # --- maquinas nuevas ---
        ("prensa_pies", ["leg press", "prensa de piernas", "prensa 90"]),
        ("prensa_unilateral", ["single leg press", "one leg press", "prensa unilateral"]),
        ("gemelos_prensa", ["calf press", "gemelos en prensa", "leg press calf"]),
        ("sissy_squat", ["sissy squat"]),
        ("curl_femoral", ["leg curl", "curl femoral", "hamstring curl"]),
        ("extension_cuadriceps", ["leg extension", "extension de cuadriceps", "cuadriceps"]),
        # --- equipamiento y variantes del reel (primero, son las mas precisas) ---
        ("peso_muerto_trap_bar", ["trap bar", "hex bar", "hexagonal"]),
        ("curl_banca_ez", ["ez bar", "ez curl", "curl bar", "barra ez"]),
        ("triceps_pushdown_polea", ["tricep pushdown", "pushdown", "extension de triceps en polea", "rope pushdown"]),
        ("curl_biceps_polea", ["cable curl", "curl de biceps en polea", "cable bicep curl"]),
        ("dominadas_asistidas_banda", ["assisted pull up", "band assisted", "dominadas asistidas", "resistance band pull"]),
        ("soga_batalla", ["battle rope", "rope wave", "soga"]),
        ("elevacion_piernas_espaldera", ["hanging leg raise", "elevacion de piernas", "espaldera"]),
        ("espaldera", ["espaldera", "wall bar", "ladder", "stair"]),
        ("bolsa_golpes", ["heavy bag", "bolsa de boxeo", "punching bag"]),
        ("gemelos_mancuernas", ["dumbbell calf", "gemelos con mancuerna"]),
        ("swing_mancuerna", ["dumbbell swing", "swing con mancuerna"]),
        ("clavas_circulos", ["club circle", "mace circle", "circulos con clavas", "360"]),
        ("clavas_swings", ["club swing", "mace swing", "swing cruzado", "clava"]),
        ("clavas_paseo", ["club walk", "mace walk", "paseo de clavas", "clubbells"]),
        ("balon_slam", ["med ball slam", "ball slam", "slam"]),
        ("balon_rotacion", ["med ball rotation", "ball rotation", "rotacion con balon", "rotational med ball"]),
        ("balon_lanzamiento", ["chest pass", "med ball throw", "lanzamiento de pecho"]),
        ("cajon_step_up", ["step up", "subida al cajon"]),
        ("cajon_bajada", ["eccentric", "bajada", "step down"]),
        ("salto_cajon", ["box jump", "salto al cajon"]),
        ("trx_remo", ["trx row", "suspended row", "remo en trx"]),
        ("trx_press", ["trx chest press", "suspended push", "press de pecho en trx"]),
        ("trx_sentadilla", ["trx squat", "suspended squat", "sentadilla asistida en trx"]),
        ("trx_plancha", ["trx plank", "plancha con trx", "suspended plank"]),
        # --- pecho y brazos ---
        ("press_mancuernas_banca", ["dumbbell bench", "press banca con mancuerna", "press de banca con mancuerna"]),
        ("press_inclinado_mancuernas", ["incline dumbbell", "inclinado con mancuerna"]),
        ("press_banca_inclinado_barra", ["incline bench", "incline barbell", "press inclinado con barra"]),
        ("press_declinado_mancuernas", ["decline dumbbell", "decline bench", "press declinado", "declinado con mancuerna"]),
        ("aperturas_mancuernas_banca", ["dumbbell fly", "aperturas con mancuernas"]),
        ("aperturas_polea", ["cable fly", "cable crossover", "cruce de poleas", "aperturas en polea", "aperturas en cables"]),
        ("cruce_poleas_bajo", ["low to high cable fly", "low cable crossover", "cruce de poleas bajo", "cable fly bajo"]),
        ("press_polea_alta", ["cable chest press", "cable press", "press de pecho en polea", "cables"]),
        ("fondos", ["dip", "fondo"]),
        ("laterales", ["lateral raise", "elevaciones laterales"]),
        ("press_militar", ["overhead press", "shoulder press", "press militar"]),
        ("face_pull", ["face pull", "remo a la cara"]),
        # --- espalda ---
        ("remo_mancuerna", ["dumbbell row", "one arm row", "single arm row", "remo con mancuerna"]),
        ("remo_barra", ["barbell row", "remo con barra"]),
        ("remo_polea_baja", ["seated cable row", "remo en polea baja", "low row", "cable row"]),
        ("remo_unilateral_polea", ["single arm cable row", "one arm cable row", "remo unilateral en polea", "unilateral cable row"]),
        ("remo_polea_alta_inclinado", ["lat pulldown", "pulldown", "jalon", "jalón", "remo alto"]),
        ("remo_explosivo", ["band row", "explosive row", "remo explosivo", "resistance band row"]),
        ("dominadas", ["pull up", "pull-up", "chin up", "dominada"]),
        ("pullover_polea", ["cable pullover", "lat pullover", "pullover en polea"]),
        ("jalon_agarre_cerrado", ["close grip lat pulldown", "supinated lat pulldown", "jalon agarre cerrado", "close grip pulldown"]),
        ("jalon", ["lat pulldown", "pulldown", "jalon", "jalón"]),
        # --- piernas y gluteos ---
        ("sentadilla_goblet", ["goblet"]),
        ("sentadilla_bulgara", ["bulgarian", "búlgara", "bulgara"]),
        ("sentadilla_isometrica_pared", ["wall sit", "isometric squat", "isometria", "isometría"]),
        ("sentadilla_barra", ["back squat", "barbell squat", "how to squat", "squat technique", "sentadilla con barra", "perfect squat"]),
        ("sentadilla_frontal_barra", ["front squat", "sentadilla frontal"]),
        ("estocada_barra", ["barbell lunge", "walking lunge", "estocada con barra", "lunge"]),
        ("peso_muerto_rumano", ["romanian deadlift", "rdl", "peso muerto rumano"]),
        ("peso_muerto_mancuernas", ["dumbbell deadlift", "peso muerto con mancuerna"]),
        ("peso_muerto", ["deadlift", "peso muerto"]),
        ("hip_thrust", ["hip thrust"]),
        ("puentes", ["glute bridge", "puente de gluteo"]),
        ("buenos_dias", ["good morning", "buenos dias"]),
        ("hiperextensiones", ["back extension", "hiperextension"]),
        ("gemelos_pie", ["calf raise", "gemelos de pie", "standing calf"]),
        # --- core, agarre, movilidad ---
        ("pallof", ["pallof"]),
        ("abdominales_rueda", ["ab wheel", "rueda abdominal", "rollout"]),
        ("crunch_polea_rodillas", ["cable crunch", "crunch en polea", "crunch de rodillas"]),
        ("plancha_lateral", ["side plank", "plancha lateral"]),
        ("plancha", ["plank", "plancha"]),
        ("elevacion_piernas", ["hanging leg raise", "elevacion de piernas", "leg raise"]),
        ("caminata_farmer", ["farmer walk", "farmer carry", "caminata del farmer", "farmer's walk"]),
        ("farmer_curl", ["farmer curl", "farmer hold", "farmer's walk"]),
        ("agarre_toalla_barra", ["towel", "toalla"]),
        ("rotacion_muneca_palo", ["wrist", "muneca", "muñeca"]),
        ("puente_cuello_supervisado", ["neck bridge", "puente de cuello", "neck exercise"]),
        ("movilidad_cuello_suave", ["neck mobility", "movilidad de cuello", "neck stretch"]),
        ("apertura_cadera_90_90", ["90/90", "hip opener", "apertura de cadera"]),
        ("gato_vaca", ["cat cow", "cat-cow", "gato vaca", "spinal mobility", "movilidad de columna"]),
        ("estiramiento_isquios_pared", ["hamstring stretch", "isquios", "hamstring pain"]),
        ("rotador_hombro_banda", ["rotator cuff", "rotador", "external rotation"]),
        ("muneca", ["wrist", "muneca"]),
        ("cuello", ["neck", "cuello"]),
        ("cadera", ["hip", "cadera"]),
        ("isquios", ["hamstring", "isquio"]),
        ("rotador", ["rotator", "rotador"]),
        # --- respaldo generico (ya no deberia alcanzar para ningun id activo) ---
        ("swing", ["swing", "kettlebell"]),
        ("clavas", ["club", "mace", "clava"]),
        ("trx", ["trx", "suspension", "suspended"]),
        ("balon", ["ball", "balon", "medicine"]),
        ("cajon", ["box", "cajon"]),
        ("farm", ["farmer", "carry", "grip"]),
        ("press", ["press"]),
    ]
    for clave, palabras in reglas:
        if clave in idd:
            return palabras
    return []


def consultas(e, experto):
    base = e.get("q") or e["nombre"]
    nombre = e["nombre"]
    clave = experto.get("busqueda", experto["nombre"])
    out = [
        f"{base} {clave}",
        f"{nombre} tecnica {clave}",
    ]
    if experto.get("busqueda_en"):
        out.append(f"{experto['busqueda_en']} {clave}")
    palabras = palabras_para(e)
    if palabras:
        out.append(f"{palabras[0]} {clave}")
    return out


def buscar_para(e, experto, usados=None, rapido=False):
    """Busca un video del experto cuyo titulo coincida con el ejercicio.

    `usados` contiene los videoIds ya asignados a otros ejercicios: un mismo
    video nunca se reparte entre dos ejercicios distintos.
    """
    usados = usados if usados is not None else set()
    palabras = [normalizar(p) for p in palabras_para(e)]
    vistos = set()
    consultas_usar = consultas(e, experto)
    if rapido:
        consultas_usar = consultas_usar[:1]
    for consulta in consultas_usar:
        for vid in buscar_ids(consulta, tope=2 if rapido else 6):
            if vid in vistos or vid in usados:
                continue
            vistos.add(vid)
            titulo, canal = datos_video(vid)
            if not canal or not es_del_experto(canal, experto):
                continue
            titulo_n = normalizar(titulo)
            if len(titulo_n) < 8:
                continue  # titulo vacio o inutil para verificar
            if palabras and not any(p in titulo_n for p in palabras):
                continue  # video del canal correcto, pero de otro ejercicio
            usados.add(vid)
            return {
                    "video": vid,
                    "titulo": titulo,
                    "autor": experto["nombre"],
                    "autor_url": experto["url"],
                    "experto": experto.get("area", ""),
                    "canal_youtube": canal,
                }
        time.sleep(0.4)
    return None


def main():
    filtro = None
    forzar = "--forzar" in sys.argv
    compartir = "--no-compartir" not in sys.argv
    for a in sys.argv[1:]:
        if not a.startswith("--"):
            filtro = a

    expertos = {x["id"]: x for x in cargar(EXPERTOS_PATH, [])}
    mapeo = cargar(MAPEO_PATH, {})
    videos = cargar(VIDEOS_PATH, {})

    if not expertos:
        print("Falta expertos.json")
        return
    if not mapeo:
        print("Falta mapeo_ejercicios.json")
        return

    pendientes = []
    for e in EJERCICIOS:
        if e["id"] in RETIRADOS:
            continue
        if filtro and filtro.lower() not in e["nombre"].lower() \
                and filtro.lower() not in e["id"]:
            continue
        id_exp = mapeo.get(e["id"])
        if not id_exp or id_exp not in expertos:
            continue
        actual = videos.get(e["id"])
        if not forzar and isinstance(actual, dict) and actual.get("autor"):
            continue
        pendientes.append((e, expertos[id_exp]))

    # Los videos actuales (genéricos o de corridas anteriores) se respetan como
    # fallback y se excluyen para no repetirlos en otro ejercicio.
    usados = set()
    for e in EJERCICIOS:
        actual = videos.get(e["id"])
        if isinstance(actual, dict) and actual.get("video"):
            usados.add(actual["video"])
    for e, _ in pendientes:
        actual = videos.get(e["id"])
        if isinstance(actual, dict) and actual.get("video"):
            usados.discard(actual["video"])  # puede volver a ganar el suyo

    print(f"Buscando {len(pendientes)} videos de referentes...\n")
    ok = fallos = 0
    for i, (e, exp) in enumerate(pendientes, 1):
        encontrado = buscar_para(e, exp, usados)
        autor_exp = exp
        if not encontrado and compartir:
            # Si el referente asignado no tiene tutorial compatible, se busca
            # en los otros 9 canales curados. Siempre con la misma validacion:
            # nunca se atribuye un video a quien no lo explica.
            for otro in expertos.values():
                if otro["id"] == exp["id"]:
                    continue
                encontrado = buscar_para(e, otro, usados, rapido=True)
                if encontrado:
                    autor_exp = otro
                    break
        if encontrado:
            videos[e["id"]] = encontrado
            ok += 1
            print(f"  [{i}/{len(pendientes)}] OK   {e['nombre']} -> "
                  f"{autor_exp['nombre']} ({encontrado['video']})")
        else:
            fallos += 1
            print(f"  [{i}/{len(pendientes)}] --   {e['nombre']} "
                  f"({exp['nombre']}): sin video compatible")
        guardar(VIDEOS_PATH, videos)
        time.sleep(0.3)

    print(f"\nListo: {ok} con referente, {fallos} sin video compatible.")
    print(f"Guardado en {VIDEOS_PATH}")


if __name__ == "__main__":
    main()
