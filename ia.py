# -*- coding: utf-8 -*-
"""
IA de ESPACIO BAMBU (Google Gemini).

Genera un consejo semanal personalizado para cada alumno a partir de su
ficha, su rutina de la semana y su historial de feedback.

Configuracion (variable de entorno):
    GEMINI_API_KEY   clave de Google AI Studio  (https://aistudio.google.com/apikey)
    GEMINI_MODEL     modelo a usar (por defecto: gemini-2.0-flash)

Si no hay clave, `consejo_semana()` devuelve un texto de respaldo generado
con las mismas reglas del motor: la app funciona igual, sin IA.

La llamada a la API tiene timeout y ante cualquier error devuelve el
texto de respaldo: la IA nunca rompe la app.
"""

import json
import os
import urllib.error
import urllib.request

API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.0-flash").strip() or "gemini-2.0-flash"
TIMEOUT = int(os.environ.get("GEMINI_TIMEOUT", "20"))

API_URL = ("https://generativelanguage.googleapis.com/v1beta/models/"
           "{model}:generateContent?key={key}")

OBJETIVO_ES = {
    "fuerza": "ganar fuerza",
    "hipertrofia": "ganar musculo",
    "grasa": "bajar de peso y grasa",
    "jiu_jitsu": "mejorar su rendimiento en jiu jitsu",
    "movilidad": "gananar movilidad y salud general",
}


def disponible():
    """True si hay una clave de Gemini configurada."""
    return bool(API_KEY)


def _resumen_ficha(ficha):
    partes = []
    if ficha.get("peso"):
        partes.append(f"pesa {ficha['peso']} kg")
    if ficha.get("edad"):
        partes.append(f"tiene {ficha['edad']} anios")
    objetivo = OBJETIVO_ES.get(ficha.get("objetivo"), "mejorar su condicion fisica")
    partes.append(f"su objetivo es {objetivo}")
    nivel = {"inicio": "principiante", "intermedio": "intermedio",
             "avanzado": "avanzado"}.get(ficha.get("nivel"), "intermedio")
    partes.append(f"nivel {nivel}")
    if ficha.get("dias"):
        partes.append(f"entrena {len(ficha['dias'])} dias por semana")
    if ficha.get("molestias"):
        partes.append("refiere molestias en: " + ", ".join(ficha["molestias"]))
    if ficha.get("comentario"):
        partes.append(f"comenta: '{ficha['comentario']}'")
    return "; ".join(partes) + "."


def _prompt(ficha, rutina, historial):
    dias = rutina.get("dias", [])
    lineas = []
    for d in dias:
        ejs = ", ".join(e["nombre"] for e in d.get("ejercicios", []))
        lineas.append(f"- {d.get('titulo')}: {ejs}")

    fb = ""
    if historial:
        ultimo = historial[0]
        if ultimo.get("rpe"):
            fb = (f" La semana {ultimo.get('semana')} anterior califico la rutina "
                  f"como {ultimo['rpe']}/10 de dificultad.")
            if ultimo.get("comentarios"):
                fb += f" Su comentario: '{ultimo['comentarios']}'."

    return (
        "Sos el entrenador personal de un alumno de un centro de educacion del "
        "movimiento llamado Espacio Bambu. Escribi UN consejo corto y amable "
        "(maximo 90 palabras, en espanol rioplatense, sin encabezados ni listas, "
        "dirigido al alumno como 'vos') que:\n"
        "1) lo felicite o lo motive segun su progreso,\n"
        "2) le explique QUE busca esta semana de su rutina ("
        + rutina.get("onda", "") + "),\n"
        "3) le recuerde UN cuidado practico segun sus molestias u objetivo.\n"
        "Nada de disclaimers legales, nada de saludar con 'hola'.\n\n"
        f"FICHA DEL ALUMNO: {_resumen_ficha(ficha)}{fb}\n\n"
        f"RUTINA DE ESTA SEMANA ({rutina.get('onda', '')}):\n"
        + "\n".join(lineas)
    )


def _respaldo(ficha, rutina):
    """Texto de respaldo cuando no hay IA o falla la llamada."""
    onda = rutina.get("onda", "Carga").lower()
    dias = len(rutina.get("dias", []))
    objetivo = OBJETIVO_ES.get(ficha.get("objetivo"), "tu condicion fisica")

    base = {
        "semana de carga": "Esta semana arrancamos con trabajo de carga: buena técnica y pesos controlados.",
        "semana de volumen": "Subimos el volumen esta semana: más series para preparar el terreno.",
        "semana de pico": "Semana de pico: la más exigente del ciclo. Ajustá descansos y técnica.",
        "semana de descarga": "Semana de descarga: bajamos volumen para que el cuerpo se recupere y mejore.",
    }.get(onda, f"Semana de {objetivo} con {dias} entrenos.")

    extra = ""
    if ficha.get("molestias"):
        extra += (" Acordate: con tus molestias en " +
                  ", ".join(ficha["molestias"]) +
                  ", si el dolor aumenta, pará y consultá.")
    if ficha.get("objetivo") == "jiu_jitsu":
        extra += (" Y no olvides: el agarre y la cadera son la base para el rolling.")

    return base + extra


def consejo_semana(ficha, rutina, historial=None):
    """
    Devuelve el consejo semanal para el alumno.
    Usa Gemini si hay clave; si no (o si falla), devuelve el respaldo.
    """
    respaldo = _respaldo(ficha, rutina)
    if not disponible():
        return respaldo, False

    prompt = _prompt(ficha, rutina, historial or [])
    body = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.8,
            "maxOutputTokens": 300,
        },
    }).encode("utf-8")

    req = urllib.request.Request(
        API_URL.format(model=MODEL, key=API_KEY),
        data=body,
        method="POST",
        headers={"Content-Type": "application/json"})

    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        texto = (data.get("candidates", [{}])[0]
                    .get("content", {}).get("parts", [{}])[0]
                    .get("text", "")).strip()
        if not texto:
            return respaldo, False
        # limpieza basica
        texto = texto.replace("**", "").replace("__", "")
        return texto, True
    except (urllib.error.URLError, urllib.error.HTTPError,
            TimeoutError, ValueError, KeyError, IndexError):
        return respaldo, False


def consulta(pregunta, ficha, rutina):
    """
    Responde una pregunta libre del alumno sobre su entrenamiento.
    Devuelve (respuesta, es_ia). Sin clave, sugiere hablar con el entrenador.
    """
    if not disponible():
        return ("No tengo la IA conectada en este momento. Guardá tu pregunta "
                "y consultala con el entrenador en Espacio Bambú.", False)

    prompt = (
        "Sos el entrenador de un alumno de Espacio Bambú (centro de educación "
        "del movimiento). Respondé en espanol rioplatense, con 'vos', en menos "
        "de 120 palabras, sin listas ni encabezados. Solo respondes dudas de "
        "entrenamiento (ejercios, cargas, técnica, descanso, lesiones leves). "
        "Si la pregunta es medica, de dolor o lesion, recomenda consultar a un "
        "profesional de salud y no des diagnosticos.\n\n"
        f"ALUMNO: {_resumen_ficha(ficha)}\n"
        f"RUTINA ACTUAL: {rutina.get('onda', '')} con "
        f"{len(rutina.get('dias', []))} entrenos.\n\n"
        f"PREGUNTA: {pregunta}"
    )
    body = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.6, "maxOutputTokens": 400},
    }).encode("utf-8")

    req = urllib.request.Request(
        API_URL.format(model=MODEL, key=API_KEY),
        data=body, method="POST",
        headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        texto = (data.get("candidates", [{}])[0]
                    .get("content", {}).get("parts", [{}])[0]
                    .get("text", "")).strip()
        if not texto:
            return ("No pude generar una respuesta. Probá de nuevo en un momento.",
                    False)
        return texto.replace("**", ""), True
    except (urllib.error.URLError, urllib.error.HTTPError,
            TimeoutError, ValueError, KeyError, IndexError):
        return ("No pude responder ahora (problema con la IA). "
                "Probá de nuevo en unos minutos.", False)
