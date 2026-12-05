import csv
import os
from collections import defaultdict

def analizar_eventos_y_dispositivos(csv_sismos, csv_disp):
    """
    Analiza eventos sísmicos y dispositivos detectados para generar un resumen.
    Filtra dispositivos con RSSI > -65 dBm como criterio de cercanía (personas).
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
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    # Convertir RSSI a float, manejar posibles errores
                    rssi = float(row.get("rssi", -100))
                    if rssi >= -65:
                        key = row.get("id_hash") or row.get("mac", "unknown")
                        dispositivos_cercanos.add(key)
                except ValueError:
                    continue
        
        reporte.append(f"\n## Personas detectadas (RSSI >= -65dBm): {len(dispositivos_cercanos)}")
    
    return "\n".join(reporte)

def generar_reporte_archivo(ruta_sismos, ruta_disp, salida):
    res = analizar_eventos_y_dispositivos(ruta_sismos, ruta_disp)
    with open(salida, "w") as f:
        f.write(res)
    return res
