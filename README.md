# ðŸŽ‹ Espacio BambÃº

**Centro de EducaciÃ³n del Movimiento** â€” App de rutinas automÃ¡ticas para los alumnos.

El alumno se registra, carga su ficha (peso, objetivo, dÃ­as, equipamiento y
molestias) y la app le arma **una rutina nueva cada semana, sola**, con:

- âš–ï¸ **Peso sugerido** en cada ejercicio (segÃºn su peso, nivel y progreso)
- â–¶ï¸ **Video tutorial de YouTube** incrustado en cada ejercicio
- ðŸ“ˆ **ProgresiÃ³n automÃ¡tica**: onda de 4 semanas (carga â†’ volumen â†’ pico â†’ descarga)
- ðŸ§  **Consejo semanal del entrenador IA** (Google Gemini, con respaldo sin IA)
- ðŸ’¬ **Chat de preguntas** al entrenador IA
- ðŸ©¹ **Filtro de molestias**: chips + **campo de texto libre** ("me duele la
  rodilla al bajar escaleras") que la app traduce a las categorÃ­as que filtran
- ðŸ¥‹ **Objetivo jiu jitsu**: prioriza agarre, cadera y cuello
- ðŸ‹ï¸ **91 ejercicios activos** con el equipamiento disponible en el gym:
  racks de sentadillas/barra, barra EZ, trap bar, mancuernas, kettlebells,
  mazas, clavas, poleas (dorsalera/cruzada), prensa 90Â° (pronto 45Â°),
  camilla de isquiotibiales, sillÃ³n de cuÃ¡driceps, sissy squat, TRX, espaldera,
  balÃ³n medicinal, cajÃ³n pliomÃ©trico, soga, bolsa de boxeo, bandas, bancos y
  peso corporal.
- ðŸš« **Sin mÃ¡quinas no disponibles**: las que no estÃ¡n en el gimnasio se
  mantienen retiradas (las fichas viejas se limpian solas).
- ðŸŽ¥ Cada tutorial dice **quiÃ©n lo explica**, con link al canal del referente
  (Jeff Nippard, Layne Norton, Joshua Settlage, Phil Daru, Bill Campbell, etc.).
  Si el experto no tiene video del ejercicio, se conserva el tutorial genÃ©rico
  sin atribuirlo falsamente.

## Correr en tu PC

Doble clic en **`iniciar.bat`** â†’ se abre `http://localhost:5001`

O a mano:

```bash
pip install -r requirements.txt
python app.py
```

EntrÃ¡ con el botÃ³n **"Ver una demo"** del inicio (crea un alumno de prueba de
jiu jitsu con rodilla molesta) o creÃ¡ tu cuenta.

## ðŸ“² Instalar la app en el celular (PWA)

La app es una **PWA**: se instala desde el navegador, andÃ¡ en **Android e iPhone**
y no hace falta publicarla en ninguna tienda ni pagar nada.

- **Android / Chrome:** entrÃ¡ a la URL, esperÃ¡ un segundo y tocÃ¡ **"Instalar app"**
  (botÃ³n verde abajo a la derecha). Si no aparece, menÃº de Chrome â†’ *Instalar app*.
- **iPhone / Safari:** entrÃ¡ a la URL, tocÃ¡ **Compartir** (el cuadradito con la
  flecha) â†’ **Agregar a pantalla de inicio** â†’ *Agregar*.

Se abre a pantalla completa con el Ã­cono del bambÃº, sin barras del navegador.
Los cambios que subas al servidor llegan solos a la app instalada.

Los archivos de la PWA son:

| Archivo | QuÃ© hace |
|---|---|
| `static/manifest.json` | Nombre, colores, Ã­conos y acceso directo ("Mi rutina") |
| `static/sw.js` | Service worker en `/sw.js`: guarda lo estÃ¡tico y sirve el inicio sin internet |
| `static/icon-*.png`, `static/apple-touch-icon.png` | Ãconos del bambÃº |
| `generar_iconos.py` | Vuelve a generar los Ã­conos (necesita `Pillow`) |

> Los datos del alumno (`/api/`) **nunca se guardan en cachÃ©**: siempre se leen
> del servidor. Si no hay internet se muestra el inicio guardado.

## Actualizar los videos de YouTube

```bash
python buscar_videos.py                     # videos genÃ©ricos, los que faltan
python buscar_videos_expertos.py            # tutoriales de los 10 referentes
python buscar_videos_expertos.py --forzar   # vuelve a buscar todos
python buscar_videos_expertos.py --no-compartir  # solo el referente asignado
```

`expertos.json` tiene los 10 canales y `mapeo_ejercicios.json` dice quÃ©
referente explica cada ejercicio. El buscador valida que el tÃ­tulo coincida con
el ejercicio y que un mismo video no se reparta entre dos ejercicios. Guarda
todo en `videos.json`. Si no hay video compatible, mantiene el anterior como
respaldo (sin autor); si no hay ninguno, la app muestra un link de bÃºsqueda.

## Publicar en Render (la nube)

1. SubÃ­ este carpeta a tu repo de GitHub (`espacio-bambu`).
2. En [render.com](https://render.com): **New â†’ Blueprint** y elegÃ­ ese repo.
   Render lee el `render.yaml` y crea el servicio + la base de datos.
3. En **Environment** del servicio, pegÃ¡ tu clave de Gemini:
   `GEMINI_API_KEY` (la sacÃ¡s gratis en https://aistudio.google.com/apikey).
4. Listo: Render te da una URL pÃºblica tipo `https://espacio-bambu.onrender.com`.

> Sin la clave de Gemini la app funciona igual: el consejo y el chat usan un
> texto de respaldo generado por las reglas del motor.

## IA (Gemini)

| Variable de entorno | QuÃ© hace | Default |
|---|---|---|
| `GEMINI_API_KEY` | Clave de Google AI Studio. Sin ella, modo respaldo (tambiÃ©n se puede leer de `.gemini_key`) | â€” |
| `GEMINI_MODEL` | Modelo a usar. Si no se define, la app prueba una cadena de modelos que responden (3.8-flash â†’ flash-latest â†’ 3.5-flash â†’ flash-lite) | cadena automÃ¡tica |
| `GEMINI_TIMEOUT` | Segundos de espera de la API | `25` |

La IA **nunca rompe la app**: si falla o tarda, se usa el texto de respaldo.

Localmente tambiÃ©n podÃ©s crear un archivo `.gemini_key` con la clave adentro
(este archivo estÃ¡ en `.gitignore` y no se sube).

## CÃ³mo decide los ejercicios y pesos

`motor.py` (el "cÃ³mo") + `ejercicios.py` (biblioteca con 77 ejercicios activos):

1. Filtra por equipamiento disponible, nivel y molestias marcadas.
2. Arma los dÃ­as segÃºn los elegidos (full/upper/lower/push/pullâ€¦).
3. Rota ejercicios: prioriza los que nunca hizo y evita repetir los de la
   semana anterior.
4. Aplica la onda del microciclo (series/descanso) segÃºn las semanas realmente entrenadas.
5. Calcula el **peso sugerido**: % del peso corporal por ejercicio Ã— factor de
   nivel Ã— factor de objetivo + progresiÃ³n (tope 16 semanas) Â± ajuste por el RPE
   de la semana anterior. Redondea a 2,5 kg (barra), 1 kg (mancuerna) o 5 kg
   (stack).

> âš ï¸ Las rutinas son orientativas y no reemplazan la evaluaciÃ³n de un
> profesional. La app lo dice en cada pantalla.

## Archivos

| Archivo | QuÃ© hace |
|---|---|
| `app.py` | Servidor Flask + API |
| `motor.py` | Generador de rutinas y cargas |
| `ejercicios.py` | Biblioteca de ejercicios y equipamiento real |
| `ia.py` | IntegraciÃ³n con Gemini (con respaldo) |
| `buscar_videos.py` | Busca tutoriales genÃ©ricos en YouTube |
| `buscar_videos_expertos.py` | Busca tutoriales en los canales de los referentes |
| `expertos.json` | Los 10 referentes y sus canales |
| `mapeo_ejercicios.json` | QuÃ© referente explica cada ejercicio |
| `videos.json` | Videos y autores por ejercicio |
| `wsgi.py` | Entrada para gunicorn (Render) |
| `dbadapter.py` | SQLite local / Postgres en la nube |

