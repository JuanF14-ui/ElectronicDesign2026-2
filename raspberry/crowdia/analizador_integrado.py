import csv
import os
from collections import defaultdict

def analizar_eventos_y_dispositivos(csv_sismos, csv_disp):
    """
    Analiza eventos sísmicos y dispositivos detectados para generar un resumen.
    Cuenta los equipos cercanos (RSSI >= -65 dBm) del ultimo scan guardado,
    sin contar la Raspberry y el ESP32 (estado "sistema") ni los debiles.
    """
    reporte = ["# Reporte Integrado CROWDIA\n"]
    
    # Análisis de sismos
    if os.path.exists(csv_sismos):
        with open(csv_sismos, "r") as f:
            reader = list(csv.DictReader(f))
            reporte.append(f"## Sismos detectados: {len(reader)}")
            if reader:
                ult = reader[-1]
                reporte.append(f"- Último evento: {ult['fecha']} | Pico: {ult['pico_mg']} mg | Intensidad: {ult['intensidad']}")
    
    # Análisis de dispositivos (Filtro RSSI > -65)
    if os.path.exists(csv_disp):
        dispositivos_cercanos = set()
        with open(csv_disp, "r") as f:
            filas = list(csv.DictReader(f))
        ultima_fecha = filas[-1]["fecha"] if filas else None
        for row in filas:
            if row["fecha"] != ultima_fecha or row.get("estado") in ("sistema", "debil"):
                continue   # solo el ultimo scan, sin los equipos del sistema
            try:
                # La columna del CSV se llama rssi_max (antes leia "rssi", que no existe)
                rssi = float(row.get("rssi_max", -100))
                if rssi >= -65:
                    key = row.get("id_hash") or row.get("mac", "unknown")
                    dispositivos_cercanos.add(key)
            except ValueError:
                continue
        
        reporte.append(f"\n## Equipos cercanos en el ultimo scan (RSSI >= -65 dBm): {len(dispositivos_cercanos)}")
    
    return "\n".join(reporte)

def generar_reporte_archivo(ruta_sismos, ruta_disp, salida):
    res = analizar_eventos_y_dispositivos(ruta_sismos, ruta_disp)
    with open(salida, "w") as f:
        f.write(res)
    return res
