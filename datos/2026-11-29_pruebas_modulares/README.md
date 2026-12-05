# Pruebas rápidas del programa modular (29 nov y 4 dic 2026)

Archivos que generó el programa modular (`raspberry/crowdia/`, v6) en la Raspberry Pi, en
`~/.picoclaw/workspace/crowdia/`. Fueron pruebas rápidas sin protocolo ni etiquetas. El análisis está en
[P16](../../docs/04_pruebas_y_resultados.md).

| Archivo | Contenido |
|---|---|
| `sismos_v3.csv` | 21 eventos del sismómetro (29/11 de 09:37 a 10:05 y 4/12 de 22:53 a 22:56) |
| `resumen_v3.csv` | 9 ventanas de conteo de dispositivos del 29/11 |
| `dispositivos_v3.csv` | Cada equipo visto en esas ventanas (MAC solo como `id_hash`) |

**Ojo:** la columna `alerta` de `sismos_v3.csv` salió de la versión con la regla de alerta equivocada
(solo por pico). Con la regla corregida, solo el evento del 4/12 a las 22:56:46 daría alerta.

Los 23 eventos grabados en `eventos/` no se subieron: no tienen etiqueta.
