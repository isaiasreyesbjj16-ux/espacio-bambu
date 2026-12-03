# -*- coding: utf-8 -*-
"""
Biblioteca de ejercicios de ESPACIO BAMBU.

Cada ejercicio define:
  id        identificador unico
  nombre    como se muestra al alumno
  patron    familia de movimiento (para armar los dias)
  equipo    equipamiento requerido (filtro segun la ficha del alumno)
  nivel     inicio | intermedio | avanzado
  musculo   grupo principal (para notas y progresion)
  q         consulta de busqueda en YouTube (tutorial en espanol)
  evita     lesiones/molestias frente a las cuales NO conviene usarlo
            (valores: rodilla, hombro, espalda, cuello)

Los videos se resuelven en videos.json (lo genera buscar_videos.py).
Si un ejercicio no tiene video guardado, la interfaz muestra un link de
busqueda a YouTube como respaldo.
"""

EJERCICIOS = [
    # ---------------- EMPUJE HORIZONTAL ----------------
    dict(id="press_banca_barra", nombre="Press de banca con barra", patron="empuje_h",
         equipo=["barra"], nivel="intermedio", musculo="pecho",
         q="como hacer press de banca con barra tecnica", evita=["hombro"]),
    dict(id="press_mancuernas_banca", nombre="Press de banca con mancuernas", patron="empuje_h",
         equipo=["mancuernas"], nivel="inicio", musculo="pecho",
         q="press de banca con mancuernas tecnica", evita=[]),
    dict(id="press_inclinado_mancuernas", nombre="Press inclinado con mancuernas", patron="empuje_h",
         equipo=["mancuernas"], nivel="intermedio", musculo="pecho",
         q="press inclinado con mancuernas tecnica", evita=["hombro"]),
    dict(id="fondos_paralelas", nombre="Fondos en paralelas", patron="empuje_h",
         equipo=["peso_corporal"], nivel="avanzado", musculo="pecho",
         q="como hacer fondos en paralelas", evita=["hombro"]),
    dict(id="pecho_maquina", nombre="Press de pecho en maquina", patron="empuje_h",
         equipo=["maquina"], nivel="inicio", musculo="pecho",
         q="press de pecho en maquina como se hace", evita=[]),
    dict(id="aperturas_polea", nombre="Aperturas en polea (cruceros)", patron="empuje_h",
         equipo=["polea"], nivel="inicio", musculo="pecho",
         q="aperturas en polea para pecho tecnica", evita=[]),
    dict(id="cruce_poleas_bajo", nombre="Cruce de poleas de abajo hacia arriba", patron="empuje_h",
         equipo=["polea"], nivel="intermedio", musculo="pecho",
         q="cruce de poleas bajo a alto tecnica pecho", evita=["hombro"]),

    # ---------------- EMPUJE VERTICAL ----------------
    dict(id="press_militar_barra", nombre="Press militar con barra", patron="empuje_v",
         equipo=["barra"], nivel="intermedio", musculo="hombro",
         q="press militar con barra tecnica", evita=["hombro", "cuello"]),
    dict(id="press_militar_mancuernas", nombre="Press de hombros con mancuernas", patron="empuje_v",
         equipo=["mancuernas"], nivel="inicio", musculo="hombro",
         q="press de hombros con mancuernas sentado", evita=["hombro"]),
    dict(id="laterales_mancuernas", nombre="Elevaciones laterales", patron="empuje_v",
         equipo=["mancuernas"], nivel="inicio", musculo="hombro",
         q="elevaciones laterales con mancuernas tecnica", evita=[]),
    dict(id="hombro_maquina", nombre="Press de hombros en maquina", patron="empuje_v",
         equipo=["maquina"], nivel="inicio", musculo="hombro",
         q="press de hombros en maquina como se hace", evita=["hombro"]),
    dict(id="face_pull", nombre="Face pull (remo a la cara)", patron="empuje_v",
         equipo=["polea"], nivel="inicio", musculo="hombro",
         q="face pull remo a la cara tecnica", evita=[]),

    # ---------------- TRACCION HORIZONTAL ----------------
    dict(id="remo_barra", nombre="Remo con barra", patron="traccion_h",
         equipo=["barra"], nivel="intermedio", musculo="espalda",
         q="remo con barra para espalda tecnica", evita=["espalda"]),
    dict(id="remo_mancuerna", nombre="Remo con mancuerna a un brazo", patron="traccion_h",
         equipo=["mancuernas"], nivel="inicio", musculo="espalda",
         q="remo con mancuerna a un brazo tecnica", evita=[]),
    dict(id="remo_maquina", nombre="Remo en maquina", patron="traccion_h",
         equipo=["maquina"], nivel="inicio", musculo="espalda",
         q="remo en maquina para espalda como se hace", evita=[]),
    dict(id="remo_polea_baja", nombre="Remo en polea baja", patron="traccion_h",
         equipo=["polea"], nivel="inicio", musculo="espalda",
         q="remo en polea baja sentado tecnica", evita=[]),
    dict(id="remo_unilateral_polea", nombre="Remo unilateral en polea baja", patron="traccion_h",
         equipo=["polea"], nivel="inicio", musculo="espalda",
         q="remo unilateral en polea baja tecnica", evita=[]),
    dict(id="remo_polea_alta_inclinado", nombre="Remo alto en polea (jalón al pecho)", patron="traccion_h",
         equipo=["polea"], nivel="intermedio", musculo="espalda",
         q="remo alto en polea jalón al pecho", evita=["hombro"]),

    # ---------------- TRACCION VERTICAL ----------------
    dict(id="dominadas", nombre="Dominadas", patron="traccion_v",
         equipo=["peso_corporal"], nivel="avanzado", musculo="espalda",
         q="como hacer dominadas tecnica", evita=["muneca"]),
    dict(id="dominadas_asistidas", nombre="Dominadas asistidas en maquina", patron="traccion_v",
         equipo=["maquina"], nivel="inicio", musculo="espalda",
         q="dominadas asistidas en maquina como se hace", evita=[]),
    dict(id="jalon_polea_alta", nombre="Jalón en polea alta", patron="traccion_v",
         equipo=["polea"], nivel="inicio", musculo="espalda",
         q="jalón en polea alta para espalda tecnica", evita=["hombro"]),
    dict(id="jalon_agarre_cerrado", nombre="Jalón al pecho agarre cerrado", patron="traccion_v",
         equipo=["polea"], nivel="inicio", musculo="espalda",
         q="jalon al pecho agarre cerrado supino tecnica", evita=["hombro"]),
    dict(id="pullover_polea", nombre="Pull-over en polea alta", patron="traccion_v",
         equipo=["polea"], nivel="inicio", musculo="espalda",
         q="pullover en polea alta tecnica dorsales", evita=["hombro"]),
    dict(id="remo_vertical_maquina", nombre="Remo vertical en maquina", patron="traccion_v",
         equipo=["maquina"], nivel="inicio", musculo="espalda",
         q="remo vertical en maquina como se hace", evita=[]),

    # ---------------- SENTADILLA ----------------
    dict(id="sentadilla_barra", nombre="Sentadilla con barra", patron="sentadilla",
         equipo=["barra"], nivel="intermedio", musculo="pierna",
         q="sentadilla con barra tecnica correcta", evita=["rodilla"]),
    dict(id="sentadilla_frontal_barra", nombre="Sentadilla frontal con barra", patron="sentadilla",
         equipo=["barra"], nivel="intermedio", musculo="pierna",
         q="sentadilla frontal con barra tecnica", evita=["rodilla", "muneca"]),
    dict(id="estocada_barra", nombre="Estocada con barra", patron="sentadilla",
         equipo=["barra"], nivel="intermedio", musculo="pierna",
         q="estocada con barra tecnica caminando", evita=["rodilla"]),
    dict(id="sentadilla_goblet", nombre="Sentadilla goblet con mancuerna", patron="sentadilla",
         equipo=["mancuernas"], nivel="inicio", musculo="pierna",
         q="sentadilla goblet con mancuerna tecnica", evita=[]),
    dict(id="sentadilla_maquina", nombre="Sentadilla en maquina (smith o hack)", patron="sentadilla",
         equipo=["maquina"], nivel="inicio", musculo="pierna",
         q="sentadilla en maquina smith tecnica", evita=["rodilla"]),
    dict(id="sentadilla_bulgara", nombre="Sentadilla bulgara", patron="sentadilla",
         equipo=["mancuernas"], nivel="avanzado", musculo="pierna",
         q="sentadilla bulgara con mancuernas tecnica", evita=["rodilla"]),
    dict(id="prensa_pies", nombre="Prensa de piernas 90°", patron="sentadilla",
         equipo=["prensa"], nivel="inicio", musculo="pierna",
         q="prensa de piernas 90 grados tecnica", evita=["rodilla"]),
    dict(id="prensa_unilateral", nombre="Prensa de piernas unilateral", patron="sentadilla",
         equipo=["prensa"], nivel="intermedio", musculo="pierna",
         q="prensa de piernas unilateral tecnica", evita=["rodilla"]),
    dict(id="sissy_squat", nombre="Sissy squat", patron="sentadilla",
         equipo=["sissy_squat"], nivel="intermedio", musculo="pierna",
         q="sissy squat tecnica cuadriceps", evita=["rodilla"]),
    dict(id="sentadilla_isometrica_pared", nombre="Isometria de sentadilla en pared", patron="sentadilla",
         equipo=["peso_corporal"], nivel="inicio", musculo="pierna",
         q="sentadilla isometrica en pared cuanto tiempo", evita=[]),

    # ---------------- BISEGADERA DE CADERA ----------------
    dict(id="peso_muerto_barra", nombre="Peso muerto convencional", patron="bisagra",
         equipo=["barra"], nivel="avanzado", musculo="espalda",
         q="peso muerto convencional tecnica", evita=["espalda", "rodilla"]),
    dict(id="peso_muerto_rumano", nombre="Peso muerto rumano", patron="bisagra",
         equipo=["barra"], nivel="intermedio", musculo="isquios",
         q="peso muerto rumano tecnica", evita=["espalda"]),
    dict(id="peso_muerto_mancuernas", nombre="Peso muerto con mancuernas", patron="bisagra",
         equipo=["mancuernas"], nivel="inicio", musculo="isquios",
         q="peso muerto con mancuernas tecnica", evita=[]),
    dict(id="hip_thrust", nombre="Hip thrust con barra", patron="bisagra",
         equipo=["barra"], nivel="intermedio", musculo="gluteo",
         q="hip thrust con barra tecnica", evita=[]),
    dict(id="puentes_gluteo", nombre="Puentes de gluteo", patron="bisagra",
         equipo=["peso_corporal"], nivel="inicio", musculo="gluteo",
         q="puentes de gluteo en el piso tecnica", evita=[]),
    dict(id="buenos_dias_barra", nombre="Buenos dias con barra", patron="bisagra",
         equipo=["barra"], nivel="intermedio", musculo="isquios",
         q="buenos dias con barra tecnica", evita=["espalda"]),
    dict(id="hiperextensiones", nombre="Hiperextensiones en banco", patron="bisagra",
         equipo=["peso_corporal"], nivel="inicio", musculo="espalda",
         q="hiperextensiones en banco como se hace", evita=[]),

    # ---------------- Aislamiento pierna ----------------
    dict(id="curl_femoral", nombre="Curl femoral en camilla (isquiotibiales)", patron="isquios",
         equipo=["camilla_isquios"], nivel="inicio", musculo="isquios",
         q="curl femoral tumbado camilla tecnica", evita=[]),
    dict(id="curl_femoral_pie", nombre="Curl femoral de pie", patron="isquios",
         equipo=["maquina"], nivel="intermedio", musculo="isquios",
         q="curl femoral de pie tecnica", evita=["rodilla"]),
    dict(id="extension_cuadriceps", nombre="Extensión de cuádriceps en sillón", patron="isquios",
         equipo=["sillon_cuadriceps"], nivel="inicio", musculo="pierna",
         q="extension de cuadriceps en maquina tecnica", evita=["rodilla"]),
    dict(id="gemelos_pie", nombre="Gemelos de pie sin maquina", patron="gemelos",
         equipo=["peso_corporal"], nivel="inicio", musculo="gemelo",
         q="gemelos de pie sin maquina tecnica", evita=[]),
    dict(id="gemelos_prensa", nombre="Elevación de gemelos en prensa", patron="gemelos",
         equipo=["prensa"], nivel="inicio", musculo="gemelo",
         q="gemelos en prensa de piernas tecnica", evita=[]),
    dict(id="gemelos_sentado", nombre="Gemelos sentado", patron="gemelos",
         equipo=["maquina"], nivel="inicio", musculo="gemelo",
         q="gemelos sentado en maquina tecnica", evita=[]),

    # ---------------- CORE ----------------
    dict(id="plancha", nombre="Plancha frontal", patron="core",
         equipo=["peso_corporal"], nivel="inicio", musculo="core",
         q="plancha frontal tecnica cuanto tiempo", evita=["espalda"]),
    dict(id="plancha_lateral", nombre="Plancha lateral", patron="core",
         equipo=["peso_corporal"], nivel="intermedio", musculo="core",
         q="plancha lateral tecnica", evita=["hombro"]),
    dict(id="elevacion_piernas", nombre="Elevacion de piernas colgado", patron="core",
         equipo=["peso_corporal"], nivel="avanzado", musculo="core",
         q="elevacion de piernas colgado tecnica", evita=["espalda"]),
    dict(id="crunch_maquina", nombre="Crunch en maquina", patron="core",
         equipo=["maquina"], nivel="inicio", musculo="core",
         q="crunch en maquina como se hace", evita=[]),
    dict(id="crunch_polea_rodillas", nombre="Crunch en polea de rodillas", patron="core",
         equipo=["polea"], nivel="intermedio", musculo="core",
         q="crunch en polea de rodillas tecnica", evita=["rodilla"]),
    dict(id="pallof_press", nombre="Pallof press (anti-rotacion)", patron="core",
         equipo=["polea"], nivel="intermedio", musculo="core",
         q="pallof press anti rotation tecnica", evita=[]),
    dict(id="abdominales_rueda", nombre="Rueda abdominal", patron="core",
         equipo=["peso_corporal"], nivel="avanzado", musculo="core",
         q="rueda abdominal tecnica para principiantes", evita=["espalda"]),

    # ---------------- AGARRE / JIU JITSU ----------------
    dict(id="caminata_farmer", nombre="Caminata del farmer (pesa pesada)", patron="agarre",
         equipo=["mancuernas"], nivel="inicio", musculo="agarre",
         q="farmer walk caminata del agricultor tecnica", evita=["muneca"]),
    dict(id="agarre_toalla_barra", nombre="Colgarse de la barra con toalla", patron="agarre",
         equipo=["barra", "peso_corporal"], nivel="intermedio", musculo="agarre",
         q="ejercicio de agarre con toalla en la barra", evita=["hombro", "muneca"]),
    dict(id="farmer_curl_mancuernas", nombre="Farmer hold con curl", patron="agarre",
         equipo=["mancuernas"], nivel="inicio", musculo="agarre",
         q="farmer hold isometria con mancuernas", evita=["muneca"]),
    dict(id="rotacion_muneca_palo", nombre="Rotaciones de muneca con palo", patron="agarre",
         equipo=["peso_corporal"], nivel="inicio", musculo="agarre",
         q="ejercicios de movilidad de munecas para jiu jitsu", evita=[]),

    # ---------------- CUELLO / MOVILIDAD (seguridad jiu jitsu) ----------------
    dict(id="movilidad_cuello_suave", nombre="Movilidad de cuello asistida", patron="cuello",
         equipo=["peso_corporal"], nivel="inicio", musculo="cuello",
         q="movilidad de cuello ejercicios seguros", evita=[]),
    dict(id="puente_cuello_supervisado", nombre="Puente de cuello supervisado", patron="cuello",
         equipo=["peso_corporal"], nivel="avanzado", musculo="cuello",
         q="puente de cuello jiu jitsu con supervisión", evita=["cuello"]),

    # ---------------- MOVILIDAD ----------------
    dict(id="apertura_cadera_90_90", nombre="Apertura de cadera 90/90", patron="movilidad",
         equipo=["peso_corporal"], nivel="inicio", musculo="cadera",
         q="90 90 movilidad de cadera ejercicios", evita=[]),
    dict(id="gato_vaca", nombre="Movilidad de columna (gato-vaca)", patron="movilidad",
         equipo=["peso_corporal"], nivel="inicio", musculo="columna",
         q="movilidad de columna gato vaca", evita=[]),
    dict(id="estiramiento_isquios_pared", nombre="Estiramiento de isquios en pared", patron="movilidad",
         equipo=["peso_corporal"], nivel="inicio", musculo="isquios",
         q="estiramiento de isquios en pared", evita=[]),
    dict(id="rotador_hombro_banda", nombre="Rotadores de hombro con banda", patron="movilidad",
         equipo=["banda"], nivel="inicio", musculo="hombro",
         q="ejercicios de rotadores de hombro con banda", evita=[]),

    # ---------------- POTENCIA ----------------
    dict(id="salto_cajon", nombre="Salto al cajon", patron="potencia",
         equipo=["cajon"], nivel="intermedio", musculo="pierna",
         q="salto al cajon plyometrics tecnica", evita=["rodilla", "tobillo"]),
    dict(id="swing_kettlebell", nombre="Swing con kettlebell", patron="potencia",
         equipo=["kettlebell"], nivel="intermedio", musculo="gluteo",
         q="kettlebell swing tecnica", evita=["espalda"]),
    dict(id="remo_explosivo_bandas", nombre="Remo explosivo con banda", patron="potencia",
         equipo=["banda"], nivel="intermedio", musculo="espalda",
         q="remo explosivo con banda para deportes", evita=["espalda"]),

    # ---------------- KETTLEBELL ----------------
    dict(id="sentadilla_goblet_kettlebell", nombre="Sentadilla goblet con kettlebell", patron="sentadilla",
         equipo=["kettlebell"], nivel="inicio", musculo="pierna",
         q="goblet squat con kettlebell tecnica", evita=[]),
    dict(id="peso_muerto_kettlebell", nombre="Peso muerto con kettlebell", patron="bisagra",
         equipo=["kettlebell"], nivel="inicio", musculo="isquios",
         q="kettlebell deadlift tecnica", evita=["espalda"]),
    dict(id="press_kettlebell", nombre="Press de hombros con kettlebell", patron="empuje_v",
         equipo=["kettlebell"], nivel="intermedio", musculo="hombro",
         q="kettlebell press militar tecnica", evita=["hombro"]),
    dict(id="caminata_farmer_kettlebell", nombre="Caminata del farmer con kettlebells", patron="agarre",
         equipo=["kettlebell"], nivel="inicio", musculo="agarre",
         q="farmer carry con kettlebells tecnica", evita=["muneca"]),

    # ---------------- MAZAS (MACE) ----------------
    dict(id="maza_360", nombre="Maza 360 (molino)", patron="movilidad",
         equipo=["maza"], nivel="inicio", musculo="hombro",
         q="steel mace 360 tecnica", evita=["hombro", "espalda"]),
    dict(id="maza_10_a_2", nombre="Maza 10 a 2", patron="movilidad",
         equipo=["maza"], nivel="inicio", musculo="hombro",
         q="steel mace 10 to 2 tecnica", evita=["hombro", "espalda"]),
    dict(id="maza_paseo", nombre="Paseo de maza (mace carry)", patron="agarre",
         equipo=["maza"], nivel="inicio", musculo="agarre",
         q="steel mace carry tecnica", evita=["muneca", "hombro"]),

    # ---------------- CLAVAS CON PESO (tradicional) ----------------
    dict(id="clavas_circulos", nombre="Circulos con clavas", patron="movilidad",
         equipo=["clavas"], nivel="inicio", musculo="hombro",
         q="ejercicios con clavas indian clubs circulos", evita=["hombro"]),
    dict(id="clavas_swings", nombre="Swing cruzado con clavas", patron="potencia",
         equipo=["clavas"], nivel="intermedio", musculo="espalda",
         q="clavas con peso swing tecnica", evita=["hombro"]),
    dict(id="clavas_paseo", nombre="Paseo de clavas en alto", patron="agarre",
         equipo=["clavas"], nivel="inicio", musculo="agarre",
         q="clubbell carry clavas tecnica", evita=["hombro"]),

    # ---------------- TRX / SUSPENSION ----------------
    dict(id="trx_remo", nombre="Remo en TRX", patron="traccion_h",
         equipo=["trx"], nivel="inicio", musculo="espalda",
         q="remo en trx tecnica", evita=[]),
    dict(id="trx_press_pecho", nombre="Press de pecho en TRX", patron="empuje_h",
         equipo=["trx"], nivel="inicio", musculo="pecho",
         q="press de pecho con trx flexiones", evita=["hombro"]),
    dict(id="trx_sentadilla", nombre="Sentadilla asistida en TRX", patron="sentadilla",
         equipo=["trx"], nivel="inicio", musculo="pierna",
         q="sentadilla asistida con trx", evita=[]),
    dict(id="trx_plancha", nombre="Plancha con pies en TRX", patron="core",
         equipo=["trx"], nivel="intermedio", musculo="core",
         q="plancha con trx en los pies", evita=["espalda"]),

    # ---------------- BALON MEDICINAL ----------------
    dict(id="balon_slam", nombre="Slam con balon medicinal", patron="potencia",
         equipo=["balon"], nivel="intermedio", musculo="core",
         q="slam con balon medicinal tecnica", evita=["espalda"]),
    dict(id="balon_rotacion", nombre="Rotacion de tronco con balon", patron="core",
         equipo=["balon"], nivel="inicio", musculo="core",
         q="rotacion de tronco con balon medicinal", evita=[]),
    dict(id="balon_lanzamiento_pecho", nombre="Lanzamiento de pecho con balon", patron="empuje_h",
         equipo=["balon"], nivel="inicio", musculo="pecho",
         q="lanzamiento de pecho con balon medicinal", evita=["hombro"]),

    # ---------------- CAJON PLYOMETRICO ----------------
    dict(id="cajon_step_up", nombre="Subida al cajon", patron="sentadilla",
         equipo=["cajon"], nivel="inicio", musculo="pierna",
         q="step up al cajon tecnica", evita=["rodilla"]),
    dict(id="cajon_bajada_eccentrica", nombre="Bajada eccentrica del cajon", patron="sentadilla",
         equipo=["cajon"], nivel="intermedio", musculo="pierna",
         q="bajada eccentrica del cajon controlada", evita=["rodilla"]),

    # ---------------- MAS VARIANTES DE PRESS DE PECHO ----------------
    dict(id="press_banca_inclinado_barra", nombre="Press inclinado con barra", patron="empuje_h",
         equipo=["barra"], nivel="intermedio", musculo="pecho",
         q="press inclinado con barra tecnica", evita=["hombro"]),
    dict(id="press_declinado_mancuernas", nombre="Press declinado con mancuernas", patron="empuje_h",
         equipo=["mancuernas"], nivel="intermedio", musculo="pecho",
         q="press declinado con mancuernas tecnica", evita=["hombro"]),
    dict(id="aperturas_mancuernas_banca", nombre="Aperturas con mancuernas en banca", patron="empuje_h",
         equipo=["mancuernas"], nivel="inicio", musculo="pecho",
         q="aperturas con mancuernas en banca tecnica", evita=["hombro"]),
    dict(id="press_polea_alta", nombre="Press de pecho en polea alta", patron="empuje_h",
         equipo=["polea"], nivel="inicio", musculo="pecho",
         q="press de pecho en polea alta tecnica", evita=[]),

    # ---------------- EQUIPAMIENTO REAL DEL REEL ----------------
    dict(id="peso_muerto_trap_bar", nombre="Peso muerto con trap bar", patron="bisagra",
         equipo=["trap_bar"], nivel="intermedio", musculo="espalda",
         q="trap bar deadlift tecnica", evita=["espalda"]),
    dict(id="curl_banca_ez", nombre="Curl de brazos con barra EZ", patron="brazos",
         equipo=["barra_ez"], nivel="inicio", musculo="brazos",
         q="curl con barra ez tecnica brazos", evita=["muneca"]),
    dict(id="triceps_pushdown_polea", nombre="Extensión de tríceps en polea (pushdown)", patron="brazos",
         equipo=["polea"], nivel="inicio", musculo="brazos",
         q="triceps pushdown polea tecnica cuerda", evita=[]),
    dict(id="curl_biceps_polea", nombre="Curl de bíceps en polea baja", patron="brazos",
         equipo=["polea"], nivel="inicio", musculo="brazos",
         q="curl de biceps en polea baja tecnica", evita=[]),
    dict(id="dominadas_asistidas_banda", nombre="Dominadas asistidas con banda", patron="traccion_v",
         equipo=["banda", "barra"], nivel="inicio", musculo="espalda",
         q="dominadas asistidas con banda elastica tecnica", evita=["hombro"]),
    dict(id="soga_batalla", nombre="Soga de batalla (battle rope)", patron="potencia",
         equipo=["soga"], nivel="inicio", musculo="core",
         q="battle rope waves tecnica", evita=["espalda"]),
    dict(id="elevacion_piernas_espaldera", nombre="Elevacion de piernas en espaldera", patron="core",
         equipo=["espaldera"], nivel="inicio", musculo="core",
         q="elevacion de piernas colgado espaldera tecnica", evita=[]),
    dict(id="bolsa_golpes", nombre="Golpes a bolsa de boxeo", patron="potencia",
         equipo=["bolsa"], nivel="inicio", musculo="core",
         q="boxeo bolsa de golpes tecnica combinaciones", evita=["muneca"]),
    dict(id="gemelos_mancuernas", nombre="Gemelos con mancuernas", patron="gemelos",
         equipo=["mancuernas"], nivel="inicio", musculo="gemelo",
         q="gemelos con mancuernas de pie tecnica", evita=[]),
    dict(id="swing_mancuerna", nombre="Swing con mancuerna", patron="potencia",
         equipo=["mancuernas"], nivel="intermedio", musculo="gluteo",
         q="swing con mancuerna tecnica cadera", evita=["espalda"]),
]

# indice por id
POR_ID = {e["id"]: e for e in EJERCICIOS}

# Ejercicios que NO se ofrecen mas: el gimnasio no tiene estas maquinas.
# Se mantienen en POR_ID para que las rutinas guardadas con anterioridad sigan mostrando su nombre.
RETIRADOS = {
    "pecho_maquina", "hombro_maquina", "remo_maquina", "remo_vertical_maquina",
    "dominadas_asistidas", "sentadilla_maquina",
    "curl_femoral_pie",
    "gemelos_sentado", "crunch_maquina",
}

# valores de equipamiento aceptados en la ficha (segun el equipamiento del gimnasio)
EQUIPAMIENTO = [
    ("barra", "Barra / rack de sentadillas"),
    ("barra_ez", "Barra EZ / W"),
    ("trap_bar", "Trap bar / hexagonal"),
    ("mancuernas", "Mancuernas"),
    ("kettlebell", "Kettlebells / pesas rusas"),
    ("maza", "Mazas / mace"),
    ("clavas", "Clavas con peso"),
    ("polea", "Poleas (dorsalera/cruzada/cables)"),
    ("prensa", "Prensa de piernas (90°, pronto 45°)"),
    ("camilla_isquios", "Camilla de isquiotibiales"),
    ("sillon_cuadriceps", "Sillón de cuádriceps"),
    ("sissy_squat", "Sissy squat"),
    ("trx", "TRX / suspension"),
    ("espaldera", "Espaldera / rig"),
    ("balon", "Balon medicinal"),
    ("cajon", "Cajon plyometrico"),
    ("soga", "Soga de batalla"),
    ("bolsa", "Bolsa de boxeo"),
    ("banda", "Bandas elasticas"),
    ("peso_corporal", "Solo peso corporal"),
]

# lesiones/molestias que el alumno puede marcar (ademas puede escribirlas
# libre en el campo de texto de la ficha)
LESIONES = [
    ("rodilla", "Rodilla"),
    ("hombro", "Hombro"),
    ("espalda", "Espalda baja"),
    ("cuello", "Cuello"),
    ("muneca", "Muneca"),
    ("tobillo", "Tobillo"),
]

NIVELES = ["inicio", "intermedio", "avanzado"]

OBJETIVOS = [
    ("fuerza", "Ganar fuerza"),
    ("hipertrofia", "Ganar musculo (hipertrofia)"),
    ("grasa", "Bajar de peso / grasa"),
    ("jiu_jitsu", "Rendimiento en jiu jitsu"),
    ("movilidad", "Movilidad y salud general"),
]

DIAS_SEMANA = [
    ("lun", "Lunes"), ("mar", "Martes"), ("mie", "Miercoles"),
    ("jue", "Jueves"), ("vie", "Viernes"), ("sab", "Sabado"),
    ("dom", "Domingo"),
]
