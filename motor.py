# -*- coding: utf-8 -*-
"""
Motor de rutinas de ESPACIO BAMBU.

Genera una rutina semanal automatica a partir de la ficha del alumno:
  - objetivo (fuerza, hipertrofia, grasa, jiu jitsu, movilidad)
  - dias disponibles por semana
  - equipamiento con el que entrena
  - nivel y peso (para estimar cargas)
  - molestias/lesiones (filtra ejercicios)
  - historial de rutinas (para no repetir y para progresar)

La "IA" de esta version es un motor deterministico con:
  1. seleccion de ejercicios por patron de movimiento (evita repetir la
     semana anterior, prioriza los que el alumno nunca hizo),
  2. onda de volumen/intensidad por microciclo de 4 semanas
     (carga -> volumen -> pico -> descarga),
  3. progresion de carga segun el peso del alumno y el feedback
     (RPE) de la semana anterior,
  4. reglas de seguridad (molestias, nivel, equipamiento).

Si mas adelante queres conectar una LLM real, la funcion
`generar_rutina()` es el unico punto de entrada: recibe la ficha y
devuelve la misma estructura de datos.
"""

import random
import unicodedata
from datetime import date, timedelta

from ejercicios import EJERCICIOS, POR_ID, RETIRADOS

# ---------------------------------------------------------------------------
# Distribuciones por patron de movimiento segun el tipo de dia
# ---------------------------------------------------------------------------
DIA_TIPOS = {
    "full": {
        "nombre": "Cuerpo completo",
        "patrones": ["empuje_h", "traccion_h", "sentadilla", "bisagra", "core"],
        "extra": ["movilidad"],
    },
    "upper": {
        "nombre": "Tren superior",
        "patrones": ["empuje_h", "traccion_v", "empuje_v", "traccion_h", "core"],
        "extra": ["movilidad", "brazos"],
    },
    "lower": {
        "nombre": "Tren inferior",
        "patrones": ["sentadilla", "bisagra", "isquios", "gemelos", "core"],
        "extra": ["movilidad"],
    },
    "push": {
        "nombre": "Empuje (push)",
        "patrones": ["empuje_h", "empuje_v", "traccion_h", "brazos"],
        "extra": ["core"],
    },
    "pull": {
        "nombre": "Tirón (pull)",
        "patrones": ["traccion_h", "traccion_v", "agarre"],
        "extra": ["movilidad"],
    },
    "legs": {
        "nombre": "Piernas",
        "patrones": ["sentadilla", "bisagra", "isquios", "gemelos"],
        "extra": ["core"],
    },
    "movilidad": {
        "nombre": "Movilidad y recuperacion",
        "patrones": ["movilidad", "cuello", "core"],
        "extra": ["agarre"],
    },
}

# split tipico segun cantidad de dias
SPLITS = {
    1: ["full"],
    2: ["full", "movilidad"],
    3: ["upper", "lower", "full"],
    4: ["push", "pull", "legs", "movilidad"],
    5: ["upper", "lower", "push", "pull", "movilidad"],
    6: ["push", "pull", "legs", "upper", "lower", "movilidad"],
    7: ["push", "pull", "legs", "upper", "lower", "movilidad", "full"],
}

# onda de microciclo: 4 semanas que se repite (segun semana ISO del calendario)
ONDA = {
    0: dict(label="Semana de carga",          series_delta=0, reps_delta=0,  descanso_pct=1.00),
    1: dict(label="Semana de volumen",        series_delta=1, reps_delta=2,  descanso_pct=0.90),
    2: dict(label="Semana de pico",           series_delta=1, reps_delta=0,  descanso_pct=1.10),
    3: dict(label="Semana de descarga",       series_delta=-1, reps_delta=-2, descanso_pct=0.85),
}

# esquema de trabajo por objetivo (series, repeticiones, descanso seg)
ESQUEMAS = {
    "fuerza":     dict(series=4, reps="4-6",  descanso=180, tecnica="3-1-1"),
    "hipertrofia": dict(series=3, reps="8-12", descanso=90,  tecnica="2-0-1"),
    "grasa":      dict(series=3, reps="12-15", descanso=60,  tecnica="2-0-1"),
    "jiu_jitsu":  dict(series=4, reps="6-8",  descanso=120, tecnica="2-1-1"),
    "movilidad":  dict(series=2, reps="8-10", descanso=45,  tecnica="lento"),
}

# dias de entrenamiento sugeridos por objetivo si el alumno no elige
DIAS_SUGERIDOS = {
    "fuerza": 4, "hipertrofia": 4, "grasa": 5, "jiu_jitsu": 3, "movilidad": 3,
}

# en jiu jitsu conviene tocar agarre/cuello todas las semanas
PATRONES_ESENCIALES_JIU = ["agarre", "cuello"]

# ---------------------------------------------------------------------------
# Carga base por ejercicio como % del peso corporal (solo estimacion de
# arranque). Se ajusta por nivel, objetivo, semanas de entrenamiento y el
# RPE de la semana anterior.
#   valor = (porcentaje_del_peso, unidad)
#   unidad: "barra" | "mano" (por mano) | "total" (una pieza) | "stack" (maquina/polea)
# ---------------------------------------------------------------------------
CARGAS_BASE = {
    # --- barra (peso total en la barra) ---
    "press_banca_barra": (0.70, "barra"),
    "sentadilla_barra": (0.90, "barra"),
    "sentadilla_frontal_barra": (0.70, "barra"),
    "estocada_barra": (0.40, "barra"),
    "peso_muerto_barra": (1.10, "barra"),
    "press_militar_barra": (0.45, "barra"),
    "remo_barra": (0.60, "barra"),
    "peso_muerto_rumano": (0.80, "barra"),
    "hip_thrust": (0.90, "barra"),
    "buenos_dias_barra": (0.50, "barra"),
    # --- mancuernas / kettlebell (por mano) ---
    "press_mancuernas_banca": (0.25, "mano"),
    "press_inclinado_mancuernas": (0.20, "mano"),
    "laterales_mancuernas": (0.08, "mano"),
    "press_militar_mancuernas": (0.15, "mano"),
    "remo_mancuerna": (0.30, "mano"),
    "sentadilla_bulgara": (0.15, "mano"),
    "peso_muerto_mancuernas": (0.30, "mano"),
    "sentadilla_goblet": (0.25, "mano"),
    "farmer_curl_mancuernas": (0.20, "mano"),
    "caminata_farmer": (0.35, "mano"),
    "swing_kettlebell": (0.20, "total"),
    "swing_mancuerna": (0.20, "mano"),
    # --- kettlebell ---
    "sentadilla_goblet_kettlebell": (0.25, "total"),
    "peso_muerto_kettlebell": (0.30, "total"),
    "press_kettlebell": (0.15, "mano"),
    "caminata_farmer_kettlebell": (0.35, "mano"),
    # --- mazas / mace (una pieza) ---
    "maza_360": (0.10, "total"),
    "maza_10_a_2": (0.08, "total"),
    "maza_paseo": (0.12, "total"),
    # --- maquinas y poleas (stack / carga de la maquina) ---
    "pecho_maquina": (0.50, "stack"),
    "hombro_maquina": (0.40, "stack"),
    "remo_maquina": (0.60, "stack"),
    "remo_polea_baja": (0.60, "stack"),
    "jalon_polea_alta": (0.55, "stack"),
    "jalon_agarre_cerrado": (0.55, "stack"),
    "pullover_polea": (0.35, "stack"),
    "remo_polea_alta_inclinado": (0.50, "stack"),
    "remo_unilateral_polea": (0.30, "stack"),
    "remo_vertical_maquina": (0.55, "stack"),
    "aperturas_polea": (0.35, "stack"),
    "cruce_poleas_bajo": (0.25, "stack"),
    "triceps_pushdown_polea": (0.30, "stack"),
    "curl_biceps_polea": (0.25, "stack"),
    "sentadilla_maquina": (0.80, "stack"),
    "prensa_pies": (1.50, "stack"),
    "prensa_unilateral": (0.70, "stack"),
    "gemelos_prensa": (0.60, "stack"),
    "curl_femoral": (0.40, "stack"),
    "curl_femoral_pie": (0.30, "stack"),
    "extension_cuadriceps": (0.40, "stack"),
    "gemelos_pie": (0.50, "stack"),
    "gemelos_sentado": (0.60, "stack"),
    "crunch_maquina": (0.30, "stack"),
    "crunch_polea_rodillas": (0.30, "stack"),
    "face_pull": (0.30, "stack"),
    "pallof_press": (0.25, "stack"),
    "press_polea_alta": (0.45, "stack"),
    # sissy_squat: peso corporal en maquina (sin carga externa por defecto)
    # --- clavas con peso (por mano) ---
    "clavas_circulos": (0.10, "mano"),
    "clavas_swings": (0.12, "mano"),
    "clavas_paseo": (0.15, "mano"),
    # --- balon medicinal (peso del balon) ---
    "balon_slam": (0.12, "mano"),
    "balon_rotacion": (0.10, "mano"),
    "balon_lanzamiento_pecho": (0.12, "mano"),
    # --- variantes de press de pecho ---
    "press_banca_inclinado_barra": (0.60, "barra"),
    "press_declinado_mancuernas": (0.22, "mano"),
    "aperturas_mancuernas_banca": (0.15, "mano"),
    # equipamiento del reel
    "peso_muerto_trap_bar": (1.00, "barra"),
    "curl_banca_ez": (0.30, "barra"),
    "gemelos_mancuernas": (0.20, "mano"),
    # TRX y cajon: con el propio peso del cuerpo (sin carga externa)
}

# ajuste de la carga segun nivel y objetivo
FACTOR_NIVEL = {"inicio": 0.70, "intermedio": 1.00, "avanzado": 1.15}
FACTOR_OBJETIVO = {"fuerza": 1.05, "hipertrofia": 1.00, "jiu_jitsu": 0.95,
                   "grasa": 0.85, "movilidad": 0.70}

# progresion semanal estimada (kg) segun nivel y objetivo
PROGRESION_MES = {
    ("inicio", "fuerza"): 5.0, ("intermedio", "fuerza"): 2.5, ("avanzado", "fuerza"): 1.5,
    ("inicio", "hipertrofia"): 2.5, ("intermedio", "hipertrofia"): 1.5, ("avanzado", "hipertrofia"): 0.75,
    ("inicio", "jiu_jitsu"): 2.5, ("intermedio", "jiu_jitsu"): 1.5, ("avanzado", "jiu_jitsu"): 1.0,
    ("inicio", "grasa"): 1.0, ("intermedio", "grasa"): 0.75, ("avanzado", "grasa"): 0.5,
}


def semana_iso(d=None):
    d = d or date.today()
    iso = d.isocalendar()
    return iso[1], iso[0], (d - timedelta(days=d.weekday()))  # numero semana, anio, lunes


def elegir_dias(ficha):
    """Devuelve la lista de dias elegidos por el alumno (o la sugerida)."""
    elegidos = [d for d in ficha.get("dias", []) if d]
    if not elegidos:
        n = DIAS_SUGERIDOS.get(ficha.get("objetivo", "hipertrofia"), 3)
        sugeridos = ["lun", "mie", "vie", "sab", "mar", "jue", "dom"]
        elegidos = sugeridos[:n]
    return elegidos


def _pool(equipo, nivel, lesionadas, objetivo):
    """Ejercicios disponibles para este alumno."""
    pool = []
    for e in EJERCICIOS:
        if e["id"] in RETIRADOS:
            continue
        if set(e["evita"]) & set(lesionadas):
            continue
        eq = set(e["equipo"])
        if not (eq & set(equipo)):
            continue
        if e["nivel"] == "avanzado" and nivel == "inicio":
            continue
        if e["nivel"] == "avanzado" and "espalda" in lesionadas and e["id"] == "peso_muerto_barra":
            continue
        pool.append(e)
    # en movilidad pura siempre queda algo aunque el equipo sea minimo
    if not pool:
        pool = [e for e in EJERCICIOS
                if e["id"] not in RETIRADOS and e["nivel"] == "inicio" and not e["evita"]]
    return pool


def _elegir(pool, patron, usados, rng, historial_ids, priorizar_nuevos=True):
    candidatos = [e for e in pool if e["patron"] == patron]
    if not candidatos:
        # fallback: cualquier ejercicio del pool
        candidatos = list(pool)
    if not candidatos:
        return None
    # prioriza los que nunca hizo; despues los que no uso en la ultima semana
    nuevos = [e for e in candidatos if e["id"] not in historial_ids]
    frescos = [e for e in candidatos if e["id"] not in usados]
    base = frescos or candidatos
    if priorizar_nuevos and nuevos:
        base = [e for e in nuevos if e in base] or base
    return rng.choice(base)


def _microciclo(semana_nro):
    return ONDA[(semana_nro - 1) % 4]


def _carga_sugerida(ej, ficha, semana_nro, rpe_previa, semanas_entrenadas=0):
    """
    Estima el peso con el que trabaja el alumno.

    semanas_entrenadas: cuantas rutinas anteriores tiene (progreso real,
    no la numero de semana del calendario).

    Devuelve (peso_kg, unidad) o (None, None) si el ejercicio es de
    cuerpo libre / movilidad (no aplica carga externa).
    """
    entrada = CARGAS_BASE.get(ej["id"])
    if not entrada:
        return None, None
    pct, unidad = entrada
    peso = float(ficha.get("peso") or 0)
    if peso <= 0:
        return None, None

    nivel = ficha.get("nivel", "inicio")
    objetivo = ficha.get("objetivo", "hipertrofia")
    carga = peso * pct
    carga *= FACTOR_NIVEL.get(nivel, 1.0)
    carga *= FACTOR_OBJETIVO.get(objetivo, 1.0)

    # progresion acumulada segun las semanas que entreno de verdad
    # (tope de 16 semanas: despues se estabiliza y manda el feedback)
    progresion = PROGRESION_MES.get((nivel, objetivo), 1.5)
    semanas = min(max(0, semanas_entrenadas), 16)
    carga += progresion * semanas * 0.5

    # feedback: si estuvo muy facil (RPE bajo) sube; si estuvo durisimo, no
    if rpe_previa is not None and rpe_previa <= 3:
        carga += progresion
    elif rpe_previa is not None and rpe_previa >= 9:
        carga -= progresion

    # redondeo segun el tipo de carga
    if unidad == "barra":
        carga = round(carga / 2.5) * 2.5      # discos chicos: 2.5 kg
    elif unidad == "mano":
        carga = round(carga / 1.0) * 1.0      # mancuernas: 1 kg
    elif unidad == "total":
        carga = round(carga / 1.0) * 1.0      # kettlebell / maza: 1 kg
    else:
        carga = round(carga / 5.0) * 5.0      # stack de maquina: 5 kg
    return max(0.0, carga), unidad


def texto_carga(peso_kg, unidad):
    """Como se muestra el peso sugerido al alumno."""
    if peso_kg is None:
        return None
    if peso_kg <= 0:
        return None
    # format: sin decimales si es entero
    kg = int(peso_kg) if float(peso_kg).is_integer() else peso_kg
    if unidad == "barra":
        return f"{kg} kg en la barra"
    if unidad == "mano":
        return f"{kg} kg por mano"
    if unidad == "total":
        return f"{kg} kg en total"
    return f"{kg} kg de stack"


# ---------------------------------------------------------------------------
# Molestias escritas libre por el alumno: se traducen a las mismas categorias
# que usan los filtros (rodilla, hombro, espalda, cuello, muneca, tobillo).
# ---------------------------------------------------------------------------
CATEGORIAS_POR_TEXTO = {
    "rodilla": ["rodilla", "rodillas", "rotula", "rotulas", "menisco",
                "meniscos", "ligamento cruzado", "pcr"],
    "hombro": ["hombro", "hombros", "manguito", "supraespinoso",
               "subacromial", "bursitis", "escapula", "omoplato"],
    "espalda": ["espalda", "lumbar", "columna", "hernia", "disco",
                "ciatica", "ciatico", "sacrolumbar"],
    "cuello": ["cuello", "cervical", "nuca", "torticolis"],
    "muneca": ["muneca", "munecas", "carpiano", "mano", "manos"],
    "tobillo": ["tobillo", "tobillos", "aquiles"],
}


def _sin_tilde(s):
    """Minusculas sin acentos, para que 'muñeca' y 'muneca' matcheen igual."""
    s = unicodedata.normalize("NFD", str(s).lower())
    return "".join(ch for ch in s if unicodedata.category(ch) != "Mn")


def categorias_desde_texto(texto):
    """Devuelve las categorias de molestias que menciona el texto libre."""
    if not texto:
        return []
    t = _sin_tilde(texto)
    return [cat for cat, palabras in CATEGORIAS_POR_TEXTO.items()
            if any(p in t for p in palabras)]


def generar_rutina(ficha, historial=None, fecha=None):
    """
    Genera la rutina de la semana para el alumno.

    ficha:     dict con peso, objetivo, dias, equipo, nivel, molestias...
    historial: lista de dicts {'semana': int, 'rpe': int|None, 'ejercicios': [...]}
               de las semanas anteriores (la mas reciente primero).
    fecha:     date (por defecto hoy)

    Devuelve: dict con semana, tipo_onda, dias: [ {...} ]
    """
    fecha = fecha or date.today()
    semana_nro, anio, lunes = semana_iso(fecha)
    rng = random.Random(f"{ficha.get('id', 0)}-{anio}-{semana_nro}")

    historial = historial or []
    ultima = historial[0] if historial else {}
    rpe_previa = ultima.get("rpe")
    usados_ultima = set(ultima.get("ejercicios", []))
    # todo lo que ya hizo, para saber que es "nuevo"
    historial_ids = set()
    for h in historial:
        historial_ids.update(h.get("ejercicios", []))

    dias_elegidos = elegir_dias(ficha)
    split = SPLITS.get(len(dias_elegidos), SPLITS[3])
    onda = _microciclo(semana_nro)
    esq = ESQUEMAS.get(ficha.get("objetivo", "hipertrofia"), ESQUEMAS["hipertrofia"])
    # cuantas rutinas anteriores tiene = semanas que entreno de verdad
    semanas_entrenadas = len(historial)

    lesionadas = ficha.get("molestias", []) or []
    # "ninguna" no es lesion
    lesionadas = [m for m in lesionadas if m and m != "ninguna"]
    # lo que escribio libre el alumno se suma a las categorias que filtran
    for cat in categorias_desde_texto(ficha.get("molestias_texto", "")):
        if cat not in lesionadas:
            lesionadas.append(cat)
    equipo = ficha.get("equipo") or ["peso_corporal"]
    nivel = ficha.get("nivel", "inicio")
    objetivo = ficha.get("objetivo", "hipertrofia")

    pool = _pool(equipo, nivel, lesionadas, objetivo)

    # reglas especiales por objetivo
    if objetivo == "movilidad":
        split = ["movilidad"] * len(dias_elegidos) if len(dias_elegidos) <= 3 else split
    if objetivo == "grasa" and len(dias_elegidos) >= 4:
        # mas dias, mas sesiones cortas: agrega circuito el ultimo dia
        pass

    dias_salida = []
    usados_semana = set()

    for i, (dia_codigo, tipo) in enumerate(zip(dias_elegidos, split * 3)):
        tipo_dia = DIA_TIPOS[tipo]
        rng_dia = random.Random(f"{rng.random()}-{dia_codigo}-{tipo}")
        ejercicios = []

        # 1) calentamiento / movilidad siempre primero
        mov = _elegir(pool, "movilidad", usados_semana, rng_dia, historial_ids)
        if mov:
            ejercicios.append(_armar_ejercicio(
                mov, ficha, esq, onda, semana_nro, rpe_previa, esquema_fijo=True,
                semanas_entrenadas=semanas_entrenadas))

        # 2) patrones principales del dia
        for patron in tipo_dia["patrones"]:
            ej = _elegir(pool, patron, usados_semana, rng_dia, historial_ids)
            if not ej:
                continue
            if ej["id"] in usados_semana:
                # ya lo uso hoy: intenta otro del mismo patron
                otros = [e for e in pool if e["patron"] == patron and e["id"] not in usados_semana]
                if otros:
                    ej = rng_dia.choice(otros)
            ejercicios.append(_armar_ejercicio(
                ej, ficha, esq, onda, semana_nro, rpe_previa,
                semanas_entrenadas=semanas_entrenadas))
            usados_semana.add(ej["id"])

        # 3) extras del dia (agarre / cuello / movilidad)
        for patron in tipo_dia.get("extra", []):
            ej = _elegir(pool, patron, usados_semana, rng_dia, historial_ids)
            if ej and ej["id"] not in usados_semana:
                ejercicios.append(_armar_ejercicio(
                    ej, ficha, esq, onda, semana_nro, rpe_previa,
                    esquema_fijo=(patron in ("movilidad", "cuello")),
                    semanas_entrenadas=semanas_entrenadas))
                usados_semana.add(ej["id"])

        # 4) jiu jitsu: agarre + cuello al menos una vez por semana
        if objetivo == "jiu_jitsu" and i == len(dias_elegidos) - 1:
            for patron in PATRONES_ESENCIALES_JIU:
                if any(x["patron"] == patron for x in ejercicios):
                    continue
                ej = _elegir(pool, patron, usados_semana, rng_dia, historial_ids)
                if ej:
                    ejercicios.append(_armar_ejercicio(
                        ej, ficha, esq, onda, semana_nro, rpe_previa, esquema_fijo=True,
                        semanas_entrenadas=semanas_entrenadas))
                    usados_semana.add(ej["id"])

        dias_salida.append(dict(
            dia=dia_codigo,
            tipo=tipo,
            titulo=tipo_dia["nombre"],
            ejercicios=ejercicios,
            nota=_nota_dia(tipo, objetivo, lesionadas, onda),
        ))

    return dict(
        semana=semana_nro,
        anio=anio,
        lunes=lunes.isoformat(),
        fecha_generada=fecha.isoformat(),
        onda=onda["label"],
        onda_key=(semana_nro - 1) % 4,
        objetivo=objetivo,
        dias=dias_salida,
        advertencia=_advertencia(objetivo, lesionadas,
                                 ficha.get("molestias_texto", "")),
    )


def _armar_ejercicio(ej, ficha, esq, onda, semana_nro, rpe_previa,
                     esquema_fijo=False, semanas_entrenadas=0):
    if esquema_fijo:
        series, reps = 2, "10"
        descanso = 45
        tecnica = "lento"
    else:
        series = max(2, esq["series"] + onda["series_delta"])
        reps = esq["reps"]
        # ajusta reps dentro del rango segun onda
        try:
            lo, hi = [int(x) for x in reps.split("-")]
            hi = max(lo, hi + onda["reps_delta"])
            lo = max(1, lo + (onda["reps_delta"] // 2))
            reps = f"{lo}-{hi}"
        except ValueError:
            pass
        descanso = int(esq["descanso"] * onda["descanso_pct"])
        tecnica = esq["tecnica"]

    carga, unidad = _carga_sugerida(ej, ficha, semana_nro, rpe_previa,
                                    semanas_entrenadas=semanas_entrenadas)

    item = dict(
        id=ej["id"],
        nombre=ej["nombre"],
        patron=ej["patron"],
        musculo=ej["musculo"],
        series=series,
        reps=reps,
        descanso=descanso,
        tecnica=tecnica,
        carga=carga,                       # kg sugeridos (None si no aplica)
        carga_texto=texto_carga(carga, unidad),  # "70 kg en la barra" / "20 kg por mano"
        video=ej.get("video"),             # se completa en la capa de datos
        nivel=ej["nivel"],
    )
    return item


def _nota_dia(tipo, objetivo, lesionadas, onda):
    notas = {
        "full": "Trabajo equilibrado. Mantené la técnica antes de subir peso.",
        "upper": "Espalda y pecho en equilibrio: no descuides el tirón.",
        "lower": "Piernas completas. Calienta bien rodillas y caderas antes de empezar.",
        "push": "Empuje de tren superior. Escápulas activas en todos los movimientos.",
        "pull": "Día de tirón: pensá en llevar los codos hacia atrás, no hacia arriba.",
        "legs": "Piernas. La primera serie siempre es de aproximación.",
        "movilidad": "Sesión suave de recuperación. Buscá movilidad, no dolor.",
    }
    base = notas.get(tipo, "")
    if onda["series_delta"] < 0:
        base += " Semana de descarga: mejor técnica y menos volumen."
    if "rodilla" in lesionadas:
        base += " (Molestia en rodilla: evitá dolor, ajustá rango de movimiento.)"
    if "hombro" in lesionadas:
        base += " (Molestia en hombro: no pases el dolor.)"
    if "espalda" in lesionadas:
        base += " (Molestia en espalda: mantene el core firme.)"
    if "muneca" in lesionadas:
        base += " (Molestia en muñeca: cuidá el agarre y las posiciones de apoyo.)"
    if "tobillo" in lesionadas:
        base += " (Molestia en tobillo: evitá saltos y rangos que te duelan.)"
    if objetivo == "jiu_jitsu":
        base += " Entrenás gi/no-gi: priorizá agarre y cadera estable."
    return base


def _advertencia(objetivo, lesionadas, texto_libre=""):
    avisos = ["Esta rutina es una guía orientativa. No reemplaza la evaluación de un profesional."]
    if lesionadas:
        aviso = "Tenés molestias marcadas (" + ", ".join(lesionadas) + ")"
        if texto_libre:
            aviso += ' — "' + texto_libre.strip()[:120] + '"'
        avisos.append(aviso +
                      ". Si el dolor persiste, consulta con un profesional de salud antes de entrenar.")
    if objetivo == "jiu_jitsu":
        avisos.append("Si tenés clase de jiu jitsu el mismo día, hacé la fuerza después del rolling o en día aparte.")
    return avisos
