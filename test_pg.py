# -*- coding: utf-8 -*-
"""Verifica que el DDL y las queries de app.py se traduzcan a Postgres."""
import os
import re
import sys

os.environ["DB_MODE"] = "postgres"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dbadapter  # noqa: E402

src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "app.py"),
           encoding="utf-8").read()

# 1) DDL de init_db
m = re.search(r'conn\.executescript\(\s*"""(.*?)"""', src, re.S)
ddl = m.group(1)
print("=== DDL traducido a Postgres ===")
for stmt in dbadapter._split(ddl):
    stmt = stmt.strip().rstrip(";")
    if not stmt:
        continue
    print(dbadapter._pg_translate(stmt))
    print()

# 2) queries con placeholders de la app
print("=== Queries de ejemplo ===")
queries = [
    "INSERT INTO usuarios (nombre, email, password, creado) VALUES (?,?,?,?)",
    "INSERT OR IGNORE INTO rutinas (usuario_id, semana, anio, fecha_generada, datos) VALUES (?,?,?,?,?)",
    "SELECT * FROM rutinas WHERE usuario_id=? AND semana=? AND anio=?",
    "UPDATE rutinas SET rpe=?, completado=?, comentarios=?, feedback_at=? WHERE usuario_id=? AND semana=? AND anio=?",
    "SELECT id, semana, anio FROM rutinas WHERE usuario_id=? AND rpe IS NULL AND NOT (semana=? AND anio=?) ORDER BY anio DESC, semana DESC LIMIT 1",
    "DELETE FROM rutinas WHERE usuario_id=? AND semana=? AND anio=?",
]
for q in queries:
    print(dbadapter._pg_translate(q))
    print()
print("OK: traduccion sin errores")
