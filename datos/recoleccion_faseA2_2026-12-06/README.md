# Recolección fase A2 del Agente IA 1 (6 dic 2026, 11:56–12:45)

Segunda recolección de eventos de la IMU para entrenar el modelo que distingue un sismo de la actividad
humana. Reemplaza a la [recolección del 22/11](../recoleccion_faseA_2026-11-22/README.md): se repitió
desde cero, con una lista fija de acciones por clase y la regla de alerta corregida (P13/P14).

Grabado con `raspberry/crowdia/crowdia_integrado_v2.py --etiqueta CLASE` (una clase por sesión), con el
sensor fijo en el mismo sitio de la mesa (marcado con cinta) y el parlante fuera de la mesa.

## Qué hay

Mismo formato que la recolección del 22/11 (ver las columnas en su
[README](../recoleccion_faseA_2026-11-22/README.md#qué-hay)):

| Archivo | Contenido |
|---|---|
| `indice.csv` | Una fila por evento: lo que decidió la regla y la etiqueta |
| `evt_AAAAMMDD_HHMMSS.csv` | La señal de un evento (5 s antes del disparo hasta 2 s después del fin) |

`indice.csv` tiene finales de línea Windows (`\r\n`) porque lo escribe `csv.writer` de Python;
pandas y `csv.DictReader` lo leen sin problema.

## Resumen

| Etiqueta | Eventos | Horario | La regla dio ALERTA | Pico (mg) |
|---|---|---|---|---|
| `golpes_repetidos` | 30 | 11:56–12:15 | **8 de 30** (falsas alarmas) | 118–1854 |
| `sacudida` | 31 | 12:29–12:45 | 25 de 31 | 46–1441 |
| `golpe` | 2 | 11:58 | 0 de 2 | 103–277 |
| `otro` | 12 | 12:21–12:27 | — | — |
| **Total** | **75** | | | |

### Cómo se hizo cada clase

**`golpes_repetidos`** (dos sesiones: 11:56–12:05 y 12:06–12:15). Series de golpes con el puño sobre la mesa:

| Ritmo | Golpes por serie | Variaciones |
|---|---|---|
| Lento, ≈1 golpe/s | 3 a 8 | Fuerza media y fuerte; cerca del sensor, a media mesa y en el borde |
| Medio, 2–3 golpes/s | 5 a 12 | Suave, media y fuerte; las tres posiciones |
| Rápido (tamborileo) | 2 a 6 s seguidos | Suave, media y fuerte; las tres posiciones |

Entre series: esperar `Reposo` y luego 15–20 s.

**`sacudida`** (12:29–12:45). Mover la mesa de lado a lado de forma continua, de 5 a 15 s,
alternando dos direcciones (hacia uno / de izquierda a derecha):

| Bloque | Eventos | La regla dio ALERTA |
|---|---|---|
| Suaves (12:29–12:34) | 11 | 5 de 11 |
| Medias (12:36–12:40) | 10 | 10 de 10 |
| Fuertes (12:41–12:45) | 10 | 10 de 10 |

## Correcciones de etiquetas ya hechas

Se corrigieron en la Pi antes de subir:

| Archivos | Etiqueta al grabar | Etiqueta final | Por qué |
|---|---|---|---|
| `evt_20261206_115812.csv`, `evt_20261206_115814.csv` | `golpes_repetidos` | `golpe` | Una serie de golpes suaves se partió en 4 eventos; estos dos tienen un solo golpe (0,15 s sobre umbral) |
| Los 12 eventos de 12:21:29 a 12:27:09 | `sacudida` | `otro` | Pruebas antes de empezar la lista de sacudidas; no se usan para entrenar |

## Observaciones

- **La falla que debe resolver el modelo:** con la regla actual, 8 de los 30 eventos de
  `golpes_repetidos` dan falsa alarma. Los demás no alertan porque los golpes son picos cortos y no
  alcanzan el 20 % del tiempo por encima de 39 mg.
- **El pico no basta para separar las clases:** las sacudidas fuertes y los golpes repetidos tienen
  picos parecidos (500–1800 mg). Por eso el modelo necesita rasgos como IQR, CAV y número de picos.
- **Sacudidas suaves:** la regla pierde 6 de 11 porque se quedan cerca o por debajo de 39 mg
  (intensidad IV), donde no se considera que amerite alarma.
- **Series lentas con golpes suaves:** el evento se cierra entre golpe y golpe (el STA baja a ≈5 mg en
  menos de 1 s) y la serie se parte en varios eventos. Con golpes medios o fuertes a ≈1 golpe/s la serie
  queda en un solo evento.

## Pendiente

Faltan las clases `golpe` (meta 30), `objeto_cae` (15), `puerta` (15), `caminar` y `sensor_movido` (15).
