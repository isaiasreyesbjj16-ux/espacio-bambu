# 🎋 Espacio Bambú

**Centro de Educación del Movimiento** — App de rutinas automáticas para los alumnos.

El alumno se registra, carga su ficha (peso, objetivo, días, equipamiento y
molestias) y la app le arma **una rutina nueva cada semana, sola**, con:

- ⚖️ **Peso sugerido** en cada ejercicio (según su peso, nivel y progreso)
- ▶️ **Video tutorial de YouTube** incrustado en cada ejercicio
- 📈 **Progresión automática**: onda de 4 semanas (carga → volumen → pico → descarga)
- 🧠 **Consejo semanal del entrenador IA** (Google Gemini, con respaldo sin IA)
- 💬 **Chat de preguntas** al entrenador IA
- 🩹 **Filtro de molestias**: chips + **campo de texto libre** ("me duele la
  rodilla al bajar escaleras") que la app traduce a las categorías que filtran
- 🥋 **Objetivo jiu jitsu**: prioriza agarre, cadera y cuello
- 🏋️ **74 ejercicios** con 11 tipos de equipamiento: barra, mancuernas,
  kettlebells, **clavas con peso**, máquinas, poleas, **TRX**,
  **balón medicinal**, **cajón plyométrico**, bandas y peso corporal
- 📦 **Press de pecho**: 10 variantes (banca barra/mancuernas, inclinado,
  declinado, aperturas, máquina, polea, TRX, fondos…)

## Correr en tu PC

Doble clic en **`iniciar.bat`** → se abre `http://localhost:5001`

O a mano:

```bash
pip install -r requirements.txt
python app.py
```

Entrá con el botón **"Ver una demo"** del inicio (crea un alumno de prueba de
jiu jitsu con rodilla molesta) o creá tu cuenta.

## Actualizar los videos de YouTube

```bash
python buscar_videos.py            # busca los que faltan
python buscar_videos.py --forzar   # vuelve a buscar todos
```

Guarda los IDs en `videos.json`. Si un ejercicio queda sin video, la app muestra
un link de búsqueda como respaldo.

## Publicar en Render (la nube)

1. Subí este carpeta a tu repo de GitHub (`espacio-bambu`).
2. En [render.com](https://render.com): **New → Blueprint** y elegí ese repo.
   Render lee el `render.yaml` y crea el servicio + la base de datos.
3. En **Environment** del servicio, pegá tu clave de Gemini:
   `GEMINI_API_KEY` (la sacás gratis en https://aistudio.google.com/apikey).
4. Listo: Render te da una URL pública tipo `https://espacio-bambu.onrender.com`.

> Sin la clave de Gemini la app funciona igual: el consejo y el chat usan un
> texto de respaldo generado por las reglas del motor.

## IA (Gemini)

| Variable de entorno | Qué hace | Default |
|---|---|---|
| `GEMINI_API_KEY` | Clave de Google AI Studio. Sin ella, modo respaldo (también se puede leer de `.gemini_key`) | — |
| `GEMINI_MODEL` | Modelo a usar. Si no se define, la app prueba una cadena de modelos que responden (3.8-flash → flash-latest → 3.5-flash → flash-lite) | cadena automática |
| `GEMINI_TIMEOUT` | Segundos de espera de la API | `25` |

La IA **nunca rompe la app**: si falla o tarda, se usa el texto de respaldo.

Localmente también podés crear un archivo `.gemini_key` con la clave adentro
(este archivo está en `.gitignore` y no se sube).

## Cómo decide los ejercicios y pesos

`motor.py` (el "cómo") + `ejercicios.py` (la biblioteca de 58 ejercicios):

1. Filtra por equipamiento disponible, nivel y molestias marcadas.
2. Arma los días según los elegidos (full/upper/lower/push/pull…).
3. Rota ejercicios: prioriza los que nunca hizo y evita repetir los de la
   semana anterior.
4. Aplica la onda del microciclo (series/descanso) según la semana ISO.
5. Calcula el **peso sugerido**: % del peso corporal por ejercicio × factor de
   nivel × factor de objetivo + progresión (tope 16 semanas) ± ajuste por el RPE
   de la semana anterior. Redondea a 2,5 kg (barra), 1 kg (mancuerna) o 5 kg
   (stack).

> ⚠️ Las rutinas son orientativas y no reemplazan la evaluación de un
> profesional. La app lo dice en cada pantalla.

## Archivos

| Archivo | Qué hace |
|---|---|
| `app.py` | Servidor Flask + API |
| `motor.py` | Generador de rutinas y cargas |
| `ejercicios.py` | Biblioteca de ejercicios |
| `ia.py` | Integración con Gemini (con respaldo) |
| `buscar_videos.py` | Busca tutoriales en YouTube |
| `videos.json` | Videos encontrados por ejercicio |
| `wsgi.py` | Entrada para gunicorn (Render) |
| `dbadapter.py` | SQLite local / Postgres en la nube |
