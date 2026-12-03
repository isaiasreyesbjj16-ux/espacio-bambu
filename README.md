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
- 🏋️ **81 ejercicios activos** con el equipamiento disponible en el gym:
  racks de sentadillas/barra, barra EZ, trap bar, mancuernas, kettlebells,
  mazas, clavas, poleas (dorsalera/cruzada), prensa 90° (pronto 45°),
  camilla de isquiotibiales, sillón de cuádriceps, sissy squat, TRX, espaldera,
  balón medicinal, cajón pliométrico, soga, bolsa de boxeo, bandas, bancos y
  peso corporal.
- 🚫 **Sin máquinas no disponibles**: las que no están en el gimnasio se
  mantienen retiradas (las fichas viejas se limpian solas).
- 🎥 Cada tutorial dice **quién lo explica**, con link al canal del referente
  (Jeff Nippard, Layne Norton, Joshua Settlage, Phil Daru, Bill Campbell, etc.).
  Si el experto no tiene video del ejercicio, se conserva el tutorial genérico
  sin atribuirlo falsamente.

## Correr en tu PC

Doble clic en **`iniciar.bat`** → se abre `http://localhost:5001`

O a mano:

```bash
pip install -r requirements.txt
python app.py
```

Entrá con el botón **"Ver una demo"** del inicio (crea un alumno de prueba de
jiu jitsu con rodilla molesta) o creá tu cuenta.

## 📲 Instalar la app en el celular (PWA)

La app es una **PWA**: se instala desde el navegador, andá en **Android e iPhone**
y no hace falta publicarla en ninguna tienda ni pagar nada.

- **Android / Chrome:** entrá a la URL, esperá un segundo y tocá **"Instalar app"**
  (botón verde abajo a la derecha). Si no aparece, menú de Chrome → *Instalar app*.
- **iPhone / Safari:** entrá a la URL, tocá **Compartir** (el cuadradito con la
  flecha) → **Agregar a pantalla de inicio** → *Agregar*.

Se abre a pantalla completa con el ícono del bambú, sin barras del navegador.
Los cambios que subas al servidor llegan solos a la app instalada.

Los archivos de la PWA son:

| Archivo | Qué hace |
|---|---|
| `static/manifest.json` | Nombre, colores, íconos y acceso directo ("Mi rutina") |
| `static/sw.js` | Service worker en `/sw.js`: guarda lo estático y sirve el inicio sin internet |
| `static/icon-*.png`, `static/apple-touch-icon.png` | Íconos del bambú |
| `generar_iconos.py` | Vuelve a generar los íconos (necesita `Pillow`) |

> Los datos del alumno (`/api/`) **nunca se guardan en caché**: siempre se leen
> del servidor. Si no hay internet se muestra el inicio guardado.

## Actualizar los videos de YouTube

```bash
python buscar_videos.py                     # videos genéricos, los que faltan
python buscar_videos_expertos.py            # tutoriales de los 10 referentes
python buscar_videos_expertos.py --forzar   # vuelve a buscar todos
python buscar_videos_expertos.py --no-compartir  # solo el referente asignado
```

`expertos.json` tiene los 10 canales y `mapeo_ejercicios.json` dice qué
referente explica cada ejercicio. El buscador valida que el título coincida con
el ejercicio y que un mismo video no se reparta entre dos ejercicios. Guarda
todo en `videos.json`. Si no hay video compatible, mantiene el anterior como
respaldo (sin autor); si no hay ninguno, la app muestra un link de búsqueda.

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

`motor.py` (el "cómo") + `ejercicios.py` (biblioteca con 77 ejercicios activos):

1. Filtra por equipamiento disponible, nivel y molestias marcadas.
2. Arma los días según los elegidos (full/upper/lower/push/pull…).
3. Rota ejercicios: prioriza los que nunca hizo y evita repetir los de la
   semana anterior.
4. Aplica la onda del microciclo (series/descanso) según las semanas realmente entrenadas.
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
| `ejercicios.py` | Biblioteca de ejercicios y equipamiento real |
| `ia.py` | Integración con Gemini (con respaldo) |
| `buscar_videos.py` | Busca tutoriales genéricos en YouTube |
| `buscar_videos_expertos.py` | Busca tutoriales en los canales de los referentes |
| `expertos.json` | Los 10 referentes y sus canales |
| `mapeo_ejercicios.json` | Qué referente explica cada ejercicio |
| `videos.json` | Videos y autores por ejercicio |
| `wsgi.py` | Entrada para gunicorn (Render) |
| `dbadapter.py` | SQLite local / Postgres en la nube |
