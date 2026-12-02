# -*- coding: utf-8 -*-
"""
ESPACIO BAMBU - Centro de Educacion del Movimiento
App de rutinas automaticas para alumnos.

Arranque:  py app.py   (o doble clic en iniciar.bat)
Puerto:    5001
"""

import os
import sys
import json
import secrets
import sqlite3
from datetime import date, datetime

from flask import (Flask, request, jsonify, session, redirect, url_for,
                   render_template, send_from_directory, g, abort)
from werkzeug.security import generate_password_hash, check_password_hash

BASE = os.path.dirname(os.path.abspath(__file__))
# dbadapter.py puede estar en esta carpeta (repo dedicado) o en la raiz
# del repo (junto a la app de IKIGAI).
for _p in (BASE, os.path.dirname(BASE)):
    if _p not in sys.path:
        sys.path.append(_p)

import dbadapter
from dbadapter import DB_MODE

import motor
import ia
from ejercicios import POR_ID, EQUIPAMIENTO, LESIONES, NIVELES, OBJETIVOS, DIAS_SEMANA

DB_PATH = os.path.join(BASE, "bambu.db")
VIDEOS_PATH = os.path.join(BASE, "videos.json")
SECRET_PATH = os.path.join(BASE, ".secret_key")


def _secret_key():
    """Clave fija en disco: las sesiones sobreviven reinicios y depuración."""
    if os.environ.get("SECRET_KEY"):
        return os.environ["SECRET_KEY"]
    if os.path.exists(SECRET_PATH):
        with open(SECRET_PATH, encoding="utf-8") as f:
            k = f.read().strip()
            if k:
                return k
    k = secrets.token_hex(32)
    with open(SECRET_PATH, "w", encoding="utf-8") as f:
        f.write(k)
    return k


app = Flask(__name__)
app.config["SECRET_KEY"] = _secret_key()


# ---------------------------------------------------------------------------
# Base de datos
# ---------------------------------------------------------------------------
def db():
    if "db" not in g:
        if DB_MODE == "sqlite":
            g.db = dbadapter.connect_sqlite(DB_PATH)
        else:
            # Render entrega postgres://... ; psycopg acepta postgresql://
            url = os.environ.get("DATABASE_URL", "")
            if url.startswith("postgres://"):
                os.environ["DATABASE_URL"] = "postgresql://" + url[10:]
            g.db = dbadapter.connect()   # postgres/mysql via DATABASE_URL
    return g.db


@app.teardown_appcontext
def cerrar_db(exc):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def init_db():
    """Crea las tablas si no existen. Funciona dentro y fuera de contexto."""
    if DB_MODE == "sqlite":
        conn = dbadapter.connect_sqlite(DB_PATH)
    else:
        url = os.environ.get("DATABASE_URL", "")
        if url.startswith("postgres://"):
            os.environ["DATABASE_URL"] = "postgresql://" + url[10:]
        conn = dbadapter.connect()
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            rol TEXT NOT NULL DEFAULT 'alumno',
            creado TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS horarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            dia TEXT NOT NULL,
            hora TEXT NOT NULL,
            cupo INTEGER,
            activo INTEGER NOT NULL DEFAULT 1,
            creado TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS inscripciones_horario (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario_id INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
            horario_id INTEGER NOT NULL REFERENCES horarios(id) ON DELETE CASCADE,
            creado TEXT NOT NULL,
            UNIQUE(usuario_id, horario_id)
        );

        CREATE TABLE IF NOT EXISTS asistencias (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario_id INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
            horario_id INTEGER NOT NULL REFERENCES horarios(id) ON DELETE CASCADE,
            fecha TEXT NOT NULL,
            presente INTEGER NOT NULL DEFAULT 1,
            nota TEXT,
            registrado_por INTEGER,
            creado TEXT NOT NULL,
            UNIQUE(usuario_id, horario_id, fecha)
        );

        CREATE TABLE IF NOT EXISTS fichas (
            usuario_id INTEGER PRIMARY KEY REFERENCES usuarios(id) ON DELETE CASCADE,
            peso REAL,
            edad INTEGER,
            altura INTEGER,
            objetivo TEXT,
            nivel TEXT,
            dias TEXT,
            equipo TEXT,
            molestias TEXT,
            molestias_texto TEXT,
            comentario TEXT,
            actualizado TEXT
        );

        CREATE TABLE IF NOT EXISTS rutinas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario_id INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
            semana INTEGER NOT NULL,
            anio INTEGER NOT NULL,
            fecha_generada TEXT NOT NULL,
            datos TEXT NOT NULL,
            rpe INTEGER,
            completado INTEGER,
            comentarios TEXT,
            feedback_at TEXT,
            UNIQUE(usuario_id, semana, anio)
        );
        """
    )
    # migracion: bancos viejos no tienen la columna de molestias escritas
    # (se comprueba antes para no abortar la transaccion en Postgres)
    if DB_MODE == "sqlite":
        cols = [r["name"] for r in conn.execute("PRAGMA table_info(fichas)").fetchall()]
        falta = "molestias_texto" not in cols
    else:
        fila = conn.execute(
            "SELECT count(*) AS n FROM information_schema.columns "
            "WHERE table_name='fichas' AND column_name='molestias_texto'"
        ).fetchone()
        falta = int(fila["n"] if isinstance(fila, dict) else fila[0]) == 0
    if falta:
        conn.execute("ALTER TABLE fichas ADD COLUMN molestias_texto TEXT")
    # migracion: columna rol en usuarios
    if DB_MODE == "sqlite":
        cols = [r["name"] for r in conn.execute("PRAGMA table_info(usuarios)").fetchall()]
        falta_rol = "rol" not in cols
    else:
        fila = conn.execute(
            "SELECT count(*) AS n FROM information_schema.columns "
            "WHERE table_name='usuarios' AND column_name='rol'"
        ).fetchone()
        falta_rol = int(fila["n"] if isinstance(fila, dict) else fila[0]) == 0
    if falta_rol:
        conn.execute("ALTER TABLE usuarios ADD COLUMN rol TEXT NOT NULL DEFAULT 'alumno'")
    conn.commit()

    # Cuenta administradora y horarios iniciales (idempotentes)
    _sembrar_admin_y_horarios(conn)
    conn.commit()


def _sembrar_admin_y_horarios(conn):
    """Crea la cuenta admin y algunos horarios de ejemplo (idempotente)."""
    admin_email = os.environ.get("ADMIN_EMAIL", "admin@espaciobambu.local").strip().lower()
    admin_pass = os.environ.get("ADMIN_PASSWORD", "bambuadmin")
    admin_nombre = os.environ.get("ADMIN_NOMBRE", "Administrador")
    row = conn.execute("SELECT id FROM usuarios WHERE email=?", (admin_email,)).fetchone()
    if row is None:
        conn.execute(
            "INSERT INTO usuarios (nombre, email, password, rol, creado) VALUES (?,?,?,?,?)",
            (admin_nombre, admin_email, generate_password_hash(admin_pass), "admin",
             datetime.now().isoformat()),
        )
    else:
        conn.execute("UPDATE usuarios SET rol='admin' WHERE email=?", (admin_email,))
    # horarios iniciales: slots cada hora de 6 a 23, sin nombre, para todos los dias.
    # Solo se siembra si no hay inscripciones (para no borrar anotaciones existentes).
    insc = conn.execute("SELECT count(*) AS n FROM inscripciones_horario").fetchone()
    insc = int(insc["n"] if isinstance(insc, dict) else insc[0])
    n = conn.execute("SELECT count(*) AS n FROM horarios").fetchone()
    n = int(n["n"] if isinstance(n, dict) else n[0])
    if insc == 0:
        # resetea los horarios precargados (sin anotaciones) al nuevo esquema
        conn.execute("DELETE FROM horarios")
        dias = ["lun", "mar", "mie", "jue", "vie", "sab", "dom"]
        for dia in dias:
            for h in range(6, 24):
                conn.execute(
                    "INSERT INTO horarios (nombre, dia, hora, cupo, activo, creado) VALUES (?,?,?,?,?,?)",
                    ("", dia, "{:02d}:00".format(h), None, 1, datetime.now().isoformat()),
                )


def cargar_videos():
    if os.path.exists(VIDEOS_PATH):
        with open(VIDEOS_PATH, encoding="utf-8") as f:
            return json.load(f)
    return {}


def usuario_logueado():
    uid = session.get("uid")
    if not uid:
        return None
    return db().execute("SELECT * FROM usuarios WHERE id=?", (uid,)).fetchone()


def requerir_login():
    u = usuario_logueado()
    if not u:
        abort(401)
    return u


def es_admin(u):
    if not u:
        return False
    try:
        return (u["rol"] if "rol" in u.keys() else None) == "admin"
    except Exception:
        return False


def requerir_admin():
    u = requerir_login()
    if not es_admin(u):
        abort(403)
    return u


app.jinja_env.globals.update(es_admin=es_admin, usuario_logueado=usuario_logueado)


def leer_ficha(uid):
    row = db().execute("SELECT * FROM fichas WHERE usuario_id=?", (uid,)).fetchone()
    if not row:
        return None
    f = dict(row)
    for k in ("dias", "equipo", "molestias"):
        f[k] = json.loads(f[k] or "[]")
    # Fichas guardadas antes del relevamiento del gimnasio pueden pedir
    # maquinas guiadas que no estan: se descartan para que el motor nunca
    # ofrezca ejercicios que no se pueden hacer ahi.
    permitidos = {x[0] for x in EQUIPAMIENTO}
    f["equipo"] = [x for x in f["equipo"] if x in permitidos]
    if not f["equipo"]:
        f["equipo"] = ["peso_corporal"]
    f["molestias_texto"] = f.get("molestias_texto") or ""
    return f


def ficha_completa(f):
    return bool(f and f.get("peso") and f.get("objetivo") and f.get("dias") and f.get("equipo"))


# ---------------------------------------------------------------------------
# Paginas
# ---------------------------------------------------------------------------
@app.route("/manifest.json")
def manifiesto():
    """Manifest en la raiz (lo esperan Chrome, Safari y PWABuilder)."""
    return send_from_directory(
        os.path.join(BASE, "static"), "manifest.json",
        mimetype="application/json"
    )


@app.route("/sw.js")
def service_worker():
    """El service worker va en la raiz para poder controlar todo el sitio."""
    resp = send_from_directory(
        os.path.join(BASE, "static"), "sw.js",
        mimetype="application/javascript"
    )
    resp.headers["Cache-Control"] = "no-cache, max-age=0"
    return resp


@app.route("/")
def index():
    u = usuario_logueado()
    if u:
        return redirect(url_for("panel"))
    return render_template("index.html")


@app.route("/registro")
def pagina_registro():
    if usuario_logueado():
        return redirect(url_for("panel"))
    return render_template("registro.html")


@app.route("/tutorial")
def pagina_tutorial_archivo():
    return send_from_directory(BASE, "TUTORIAL.html")


@app.route("/ficha")
def pagina_ficha():
    u = requerir_login()
    f = leer_ficha(u["id"])
    return render_template("ficha.html", ficha=f, equipo=EQUIPAMIENTO,
                           lesiones=LESIONES)


@app.route("/panel")
def panel():
    u = requerir_login()
    f = leer_ficha(u["id"])
    if not ficha_completa(f):
        return redirect(url_for("pagina_ficha"))
    return render_template("panel.html", usuario=u, ficha=f)


@app.route("/rutina/<int:rid>")
def pagina_rutina(rid):
    u = requerir_login()
    row = db().execute("SELECT * FROM rutinas WHERE id=? AND usuario_id=?",
                       (rid, u["id"])).fetchone()
    if not row:
        abort(404)
    r = dict(row)
    r["datos"] = json.loads(r["datos"])
    _adjuntar_videos(r)
    return render_template("rutina.html", rutina=r, usuario=u)


@app.route("/historial")
def pagina_historial():
    u = requerir_login()
    filas = db().execute(
        "SELECT id, semana, anio, fecha_generada, rpe, completado FROM rutinas "
        "WHERE usuario_id=? ORDER BY anio DESC, semana DESC", (u["id"],)).fetchall()
    return render_template("historial.html", rutinas=[dict(x) for x in filas])


@app.route("/expertos")
def pagina_expertos():
    u = usuario_logueado()
    try:
        with open(os.path.join(BASE, "expertos.json"), encoding="utf-8") as f:
            expertos = json.load(f)
    except Exception:
        expertos = []
    # agrupar por area
    grupos = {}
    for e in expertos:
        grupos.setdefault(e.get("area", "Otros"), []).append(e)
    return render_template("expertos.html", grupos=grupos, usuario=u)


@app.route("/horarios")
def pagina_horarios():
    u = requerir_login()
    filas = db().execute(
        "SELECT h.*, (SELECT count(*) FROM inscripciones_horario i "
        "WHERE i.horario_id=h.id) AS inscriptos "
        "FROM horarios h WHERE h.activo=1 ORDER BY h.dia, h.hora"
    ).fetchall()
    insc = db().execute(
        "SELECT horario_id FROM inscripciones_horario WHERE usuario_id=?", (u["id"],)
    ).fetchall()
    mis = {r["horario_id"] for r in insc}
    # agrupar por dia
    dias_orden = ["lun", "mar", "mie", "jue", "vie", "sab", "dom"]
    nombres = {"lun":"Lunes","mar":"Martes","mie":"Miércoles","jue":"Jueves",
               "vie":"Viernes","sab":"Sábado","dom":"Domingo"}
    grupos = []
    for d in dias_orden:
        hs = [dict(x) for x in filas if x["dia"] == d]
        if hs:
            grupos.append((d, nombres[d], hs))
    return render_template("horarios.html", grupos=grupos, mis=mis, usuario=u)


@app.route("/admin")
def pagina_admin():
    u = requerir_admin()
    usuarios = db().execute(
        "SELECT u.id, u.nombre, u.email, u.rol, u.creado, "
        "f.peso, f.objetivo, f.nivel, f.actualizado, "
        "(SELECT rpe FROM rutinas WHERE usuario_id=u.id ORDER BY anio DESC, semana DESC LIMIT 1) AS ultimo_rpe, "
        "(SELECT count(*) FROM asistencias a WHERE a.usuario_id=u.id AND a.presente=1) AS asistencias "
        "FROM usuarios u LEFT JOIN fichas f ON f.usuario_id=u.id "
        "ORDER BY u.id"
    ).fetchall()
    horarios = db().execute(
        "SELECT h.*, (SELECT count(*) FROM inscripciones_horario i WHERE i.horario_id=h.id) AS inscriptos "
        "FROM horarios h ORDER BY CASE h.dia WHEN 'lun' THEN 1 WHEN 'mar' THEN 2 WHEN 'mie' THEN 3 "
        "WHEN 'jue' THEN 4 WHEN 'vie' THEN 5 WHEN 'sab' THEN 6 ELSE 7 END, h.hora"
    ).fetchall()
    # asistencia de hoy por horario
    hoy = datetime.now().date().isoformat()
    asist_hoy = db().execute(
        "SELECT horario_id, count(*) AS n FROM asistencias "
        "WHERE fecha=? AND presente=1 GROUP BY horario_id", (hoy,)
    ).fetchall()
    mapa_hoy = {r["horario_id"]: r["n"] for r in asist_hoy}
    return render_template("admin.html", usuario=u, usuarios=[dict(x) for x in usuarios],
                          horarios=[dict(x) for x in horarios], mapa_hoy=mapa_hoy, hoy=hoy)


@app.route("/admin/usuario/<int:uid>")
def pagina_admin_usuario(uid):
    u = requerir_admin()
    alum = db().execute("SELECT * FROM usuarios WHERE id=?", (uid,)).fetchone()
    if not alum:
        abort(404)
    ficha = leer_ficha(uid)
    rutinas = db().execute(
        "SELECT id, semana, anio, fecha_generada, rpe, completado, comentarios FROM rutinas "
        "WHERE usuario_id=? ORDER BY anio DESC, semana DESC", (uid,)).fetchall()
    insc = db().execute(
        "SELECT h.* FROM horarios h JOIN inscripciones_horario i ON i.horario_id=h.id "
        "WHERE i.usuario_id=?", (uid,)).fetchall()
    asist = db().execute(
        "SELECT a.*, h.nombre, h.dia, h.hora FROM asistencias a "
        "JOIN horarios h ON h.id=a.horario_id WHERE a.usuario_id=? "
        "ORDER BY a.fecha DESC", (uid,)).fetchall()
    return render_template("admin_usuario.html", usuario=u, alum=dict(alum), ficha=ficha,
                          rutinas=[dict(x) for x in rutinas],
                          inscripciones=[dict(x) for x in insc],
                          asistencias=[dict(x) for x in asist],
                          hoy=datetime.now().date().isoformat())


# ---------------------------------------------------------------------------
# API: sesion
# ---------------------------------------------------------------------------
@app.route("/api/registro", methods=["POST"])
def api_registro():
    d = request.get_json(force=True)
    nombre = (d.get("nombre") or "").strip()
    email = (d.get("email") or "").strip().lower()
    password = d.get("password") or ""
    if not nombre or not email or len(password) < 6:
        return jsonify(error="Completa nombre, email y contraseña (minimo 6 caracteres)."), 400
    conn = db()
    try:
        cur = conn.execute(
            "INSERT INTO usuarios (nombre, email, password, creado) VALUES (?,?,?,?)",
            (nombre, email, generate_password_hash(password), datetime.now().isoformat()))
        conn.commit()
    except (sqlite3.IntegrityError, dbadapter.IntegrityError):
        return jsonify(error="Ese email ya esta registrado."), 400
    session["uid"] = cur.lastrowid
    return jsonify(ok=True)


@app.route("/api/login", methods=["POST"])
def api_login():
    d = request.get_json(force=True)
    email = (d.get("email") or "").strip().lower()
    password = d.get("password") or ""
    row = db().execute("SELECT * FROM usuarios WHERE email=?", (email,)).fetchone()
    if not row or not check_password_hash(row["password"], password):
        return jsonify(error="Email o contraseña incorrectos."), 400
    session["uid"] = row["id"]
    return jsonify(ok=True)


@app.route("/api/logout", methods=["POST"])
def api_logout():
    session.clear()
    return jsonify(ok=True)


@app.route("/api/me")
def api_me():
    u = usuario_logueado()
    if not u:
        return jsonify(usuario=None)
    f = leer_ficha(u["id"])
    return jsonify(usuario=dict(u), ficha=f)


# ---------------------------------------------------------------------------
# API: ficha del alumno
# ---------------------------------------------------------------------------
@app.route("/api/ficha", methods=["POST"])
def api_ficha():
    u = requerir_login()
    d = request.get_json(force=True)

    try:
        peso = float(d.get("peso") or 0)
    except (TypeError, ValueError):
        peso = 0
    if peso <= 0 or peso > 400:
        return jsonify(error="Ingresa un peso valido en kg (ej: 78)."), 400

    objetivo = d.get("objetivo")
    if objetivo not in [o[0] for o in OBJETIVOS]:
        return jsonify(error="Elegi un objetivo."), 400
    nivel = d.get("nivel")
    if nivel not in NIVELES:
        nivel = "inicio"

    dias = [x for x in (d.get("dias") or []) if x in [dd[0] for dd in DIAS_SEMANA]]
    if not dias:
        return jsonify(error="Elegi al menos un dia para entrenar."), 400

    equipo = [x for x in (d.get("equipo") or []) if x in [e[0] for e in EQUIPAMIENTO]]
    if not equipo:
        equipo = ["peso_corporal"]

    molestias = [x for x in (d.get("molestias") or []) if x in [m[0] for m in LESIONES] or x == "ninguna"]
    if "ninguna" in molestias:
        molestias = []
    # molestias escritas libre (el alumno describe el dolor con sus palabras)
    molestias_texto = (d.get("molestias_texto") or "").strip()[:500]

    comentario = (d.get("comentario") or "").strip()[:500]
    edad = int(d["edad"]) if str(d.get("edad") or "").strip().isdigit() else None
    altura = int(d["altura"]) if str(d.get("altura") or "").strip().isdigit() else None

    conn = db()
    conn.execute(
        """INSERT INTO fichas (usuario_id, peso, edad, altura, objetivo, nivel,
                               dias, equipo, molestias, molestias_texto,
                               comentario, actualizado)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
           ON CONFLICT(usuario_id) DO UPDATE SET
             peso=excluded.peso, edad=excluded.edad, altura=excluded.altura,
             objetivo=excluded.objetivo, nivel=excluded.nivel, dias=excluded.dias,
             equipo=excluded.equipo, molestias=excluded.molestias,
             molestias_texto=excluded.molestias_texto,
             comentario=excluded.comentario, actualizado=excluded.actualizado""",
        (u["id"], peso, edad, altura, objetivo, nivel,
         json.dumps(dias), json.dumps(equipo), json.dumps(molestias),
         molestias_texto, comentario, datetime.now().isoformat()))
    conn.commit()
    return jsonify(ok=True)


# ---------------------------------------------------------------------------
# API: horarios y asistencias
# ---------------------------------------------------------------------------
@app.route("/api/horarios", methods=["POST"])
def api_crear_horario():
    u = requerir_admin()
    d = request.get_json(force=True)
    nombre = (d.get("nombre") or "").strip()
    dia = (d.get("dia") or "").strip().lower()
    hora = (d.get("hora") or "").strip()
    cupo = d.get("cupo")
    if dia not in ("lun","mar","mie","jue","vie","sab","dom") or not hora:
        return jsonify(error="Datos invalidos."), 400
    try:
        cupo = int(cupo) if cupo not in (None, "") else None
    except (TypeError, ValueError):
        cupo = None
    conn = db()
    conn.execute(
        "INSERT INTO horarios (nombre, dia, hora, cupo, activo, creado) VALUES (?,?,?,?,?,?)",
        (nombre, dia, hora, cupo, 1, datetime.now().isoformat()))
    conn.commit()
    return jsonify(ok=True)


@app.route("/api/horarios/<int:hid>", methods=["DELETE"])
def api_borrar_horario(hid):
    u = requerir_admin()
    db().execute("UPDATE horarios SET activo=0 WHERE id=?", (hid,))
    db().commit()
    return jsonify(ok=True)


@app.route("/api/horarios/<int:hid>/inscribir", methods=["POST"])
def api_inscribir(hid):
    u = requerir_login()
    conn = db()
    h = conn.execute("SELECT id FROM horarios WHERE id=? AND activo=1", (hid,)).fetchone()
    if not h:
        return jsonify(error="Horario no disponible."), 404
    try:
        conn.execute(
            "INSERT INTO inscripciones_horario (usuario_id, horario_id, creado) VALUES (?,?,?)",
            (u["id"], hid, datetime.now().isoformat()))
        conn.commit()
    except IntegrityError:
        pass
    return jsonify(ok=True)


@app.route("/api/horarios/<int:hid>/inscribir", methods=["DELETE"])
def api_desinscribir(hid):
    u = requerir_login()
    db().execute("DELETE FROM inscripciones_horario WHERE usuario_id=? AND horario_id=?",
                 (u["id"], hid))
    db().commit()
    return jsonify(ok=True)


@app.route("/api/asistencias", methods=["POST"])
def api_asistencias():
    u = requerir_admin()
    d = request.get_json(force=True)
    fecha = (d.get("fecha") or "").strip() or datetime.now().date().isoformat()
    items = d.get("items") or []
    conn = db()
    for it in items:
        uid = int(it.get("usuario_id"))
        hid = int(it.get("horario_id"))
        presente = 1 if it.get("presente") else 0
        nota = (it.get("nota") or "").strip()[:200]
        try:
            conn.execute(
                "INSERT INTO asistencias (usuario_id, horario_id, fecha, presente, nota, "
                "registrado_por, creado) VALUES (?,?,?,?,?,?,?) "
                "ON CONFLICT(usuario_id, horario_id, fecha) DO UPDATE SET "
                "presente=excluded.presente, nota=excluded.nota, "
                "registrado_por=excluded.registrado_por",
                (uid, hid, fecha, presente, nota, u["id"], datetime.now().isoformat()))
        except IntegrityError:
            conn.execute(
                "UPDATE asistencias SET presente=?, nota=?, registrado_por=? "
                "WHERE usuario_id=? AND horario_id=? AND fecha=?",
                (presente, nota, u["id"], uid, hid, fecha))
    conn.commit()
    return jsonify(ok=True)


# ---------------------------------------------------------------------------
# API: rutinas
# ---------------------------------------------------------------------------
def _historial(uid, limite=8):
    filas = db().execute(
        "SELECT semana, anio, rpe, datos FROM rutinas WHERE usuario_id=? "
        "ORDER BY anio DESC, semana DESC LIMIT ?", (uid, limite)).fetchall()
    out = []
    for row in filas:
        datos = json.loads(row["datos"])
        ejercicios = [e["id"] for d in datos["dias"] for e in d["ejercicios"]]
        out.append(dict(semana=row["semana"], rpe=row["rpe"], ejercicios=ejercicios))
    return out


def _asegurar_rutina_semana(u, f):
    """
    Devuelve la rutina de la semana en curso.
    Si no existe (cambio la semana o es la primera vez), la genera y la guarda.
    """
    conn = db()
    semana, anio, lunes = motor.semana_iso()
    row = conn.execute(
        "SELECT * FROM rutinas WHERE usuario_id=? AND semana=? AND anio=?",
        (u["id"], semana, anio)).fetchone()
    if row:
        r = dict(row)
        r["datos"] = json.loads(r["datos"])
        return r, False

    datos = motor.generar_rutina(
        dict(f, id=u["id"]), historial=_historial(u["id"]),
        fecha=date.today())
    # consejo semanal de la IA (o texto de respaldo si no hay clave)
    historial_fb = _historial(u["id"], limite=3)
    consejo, es_ia = ia.consejo_semana(f, datos, historial_fb)
    datos["consejo"] = consejo
    datos["consejo_ia"] = es_ia
    cur = conn.execute(
        """INSERT OR IGNORE INTO rutinas (usuario_id, semana, anio, fecha_generada, datos)
           VALUES (?,?,?,?,?)""",
        (u["id"], semana, anio, datetime.now().isoformat(), json.dumps(datos, ensure_ascii=False)))
    conn.commit()
    row = conn.execute(
        "SELECT * FROM rutinas WHERE usuario_id=? AND semana=? AND anio=?",
        (u["id"], semana, anio)).fetchone()
    r = dict(row)
    r["datos"] = json.loads(r["datos"])
    return r, cur.rowcount > 0


def _adjuntar_videos(r):
    """Completa cada ejercicio con su videoId de YouTube (videos.json)."""
    videos = cargar_videos()
    for dia in r["datos"]["dias"]:
        for e in dia["ejercicios"]:
            entrada = videos.get(e["id"])
            # videos.json guarda {"video", "titulo", "autor", "autor_url", "experto"}
            e["video"] = entrada.get("video") if isinstance(entrada, dict) else entrada
            if isinstance(entrada, dict):
                e["video_titulo"] = entrada.get("titulo")
                e["video_autor"] = entrada.get("autor")
                e["video_autor_url"] = entrada.get("autor_url")
                e["video_experto"] = entrada.get("experto")


def _feedback_pendiente(uid):
    """
    Devuelve la ultima rutina SIN feedback que no es la de esta semana
    (es decir: la semana anterior que el alumno nunca califico).
    """
    semana, anio, _ = motor.semana_iso()
    row = db().execute(
        """SELECT id, semana, anio FROM rutinas
           WHERE usuario_id=? AND rpe IS NULL
             AND NOT (semana=? AND anio=?)
           ORDER BY anio DESC, semana DESC LIMIT 1""",
        (uid, semana, anio)).fetchone()
    return dict(row) if row else None


@app.route("/api/rutina/actual")
def api_rutina_actual():
    u = requerir_login()
    f = leer_ficha(u["id"])
    if not ficha_completa(f):
        return jsonify(error="ficha_incompleta"), 400
    r, nueva = _asegurar_rutina_semana(u, f)
    _adjuntar_videos(r)
    pendiente = _feedback_pendiente(u["id"])
    return jsonify(rutina=r, nueva=nueva, pendiente=pendiente,
                   videos_encontrados=len(cargar_videos()))


@app.route("/api/rutina/<int:rid>")
def api_rutina(rid):
    u = requerir_login()
    row = db().execute("SELECT * FROM rutinas WHERE id=? AND usuario_id=?",
                       (rid, u["id"])).fetchone()
    if not row:
        abort(404)
    r = dict(row)
    r["datos"] = json.loads(r["datos"])
    _adjuntar_videos(r)
    return jsonify(rutina=r)


@app.route("/api/rutina/feedback", methods=["POST"])
def api_feedback():
    u = requerir_login()
    d = request.get_json(force=True)
    rpe = d.get("rpe")
    completado = d.get("completado")
    comentarios = (d.get("comentarios") or "").strip()[:500]
    try:
        rpe = int(rpe) if rpe is not None else None
        completado = int(completado)
    except (TypeError, ValueError):
        return jsonify(error="Datos de feedback invalidos."), 400
    if rpe is not None and not (1 <= rpe <= 10):
        return jsonify(error="El RPE va de 1 a 10."), 400
    if not (0 <= completado <= 100):
        return jsonify(error="El porcentaje va de 0 a 100."), 400

    conn = db()
    pendiente = _feedback_pendiente(u["id"])
    if pendiente:
        # el feedback pertenece a la rutina anterior pendiente
        destino = (pendiente["semana"], pendiente["anio"])
    else:
        destino = motor.semana_iso()[:2]
    conn.execute(
        """UPDATE rutinas SET rpe=?, completado=?, comentarios=?, feedback_at=?
           WHERE usuario_id=? AND semana=? AND anio=?""",
        (rpe, completado, comentarios, datetime.now().isoformat(),
         u["id"], destino[0], destino[1]))
    conn.commit()
    return jsonify(ok=True, semana_feedback=destino[0])


@app.route("/api/ia/consulta", methods=["POST"])
def api_ia_consulta():
    """Pregunta libre del alumno a la IA sobre su entrenamiento."""
    u = requerir_login()
    f = leer_ficha(u["id"])
    if not ficha_completa(f):
        return jsonify(error="ficha_incompleta"), 400
    d = request.get_json(force=True)
    pregunta = (d.get("pregunta") or "").strip()[:300]
    if len(pregunta) < 3:
        return jsonify(error="Escribí una pregunta."), 400
    r, _ = _asegurar_rutina_semana(u, f)
    respuesta, es_ia = ia.consulta(pregunta, f, r["datos"])
    return jsonify(respuesta=respuesta, es_ia=es_ia, ia_activa=ia.disponible())


@app.route("/api/rutina/regenerar", methods=["POST"])
def api_regenerar():
    """Fuerza una rutina nueva (para probar el cambio semanal)."""
    u = requerir_login()
    f = leer_ficha(u["id"])
    if not ficha_completa(f):
        return jsonify(error="ficha_incompleta"), 400
    conn = db()
    semana, anio, _ = motor.semana_iso()
    conn.execute("DELETE FROM rutinas WHERE usuario_id=? AND semana=? AND anio=?",
                 (u["id"], semana, anio))
    conn.commit()
    r, _ = _asegurar_rutina_semana(u, f)
    _adjuntar_videos(r)
    return jsonify(rutina=r)


# ---------------------------------------------------------------------------
# Modo demo: genera un alumno de prueba con la ficha de jiu jitsu
# ---------------------------------------------------------------------------
@app.route("/api/demo", methods=["POST"])
def api_demo():
    email = "demo@bambu.test"
    conn = db()
    row = conn.execute("SELECT * FROM usuarios WHERE email=?", (email,)).fetchone()
    if not row:
        cur = conn.execute(
            "INSERT INTO usuarios (nombre, email, password, creado) VALUES (?,?,?,?)",
            ("Alumno Demo", email, generate_password_hash("demo123"),
             datetime.now().isoformat()))
        uid = cur.lastrowid
        conn.execute(
            """INSERT INTO fichas (usuario_id, peso, edad, altura, objetivo, nivel,
                                   dias, equipo, molestias, comentario, actualizado)
               VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
            (uid, 78, 30, 175, "jiu_jitsu", "intermedio",
             json.dumps(["lun", "mie", "vie"]),
             json.dumps(["barra", "mancuernas", "polea", "kettlebell", "maza",
                         "clavas", "trx", "peso_corporal"]),
             json.dumps(["rodilla"]),
             "Acompañar el jiu jitsu: mas agarre, cadera fuerte y resistencia para el rolling.",
             datetime.now().isoformat()))
        conn.commit()
    else:
        uid = row["id"]
    session["uid"] = uid
    return jsonify(ok=True)


# ---------------------------------------------------------------------------
if __name__ == "__main__":
    init_db()
    print("=" * 56)
    print("  ESPACIO BAMBU - Centro de Educacion del Movimiento")
    print("  http://localhost:5001")
    print("=" * 56)
    app.run(host="0.0.0.0", port=5001, debug=True)
