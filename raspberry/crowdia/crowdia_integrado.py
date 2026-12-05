# CROWDIA_INTEGRADO

import time
import threading
import os

from config import CARPETA, CSV_SISMO, CSV_DISP
from utils import decir, listo
from lcd import lcd_bucle, limpiar
from buzzer import zumbador
from sismometro import sismo
from sniffer import sniffer
from analizador_integrado import generar_reporte_archivo

def tarea_analisis():
    """Hilo que genera un reporte cada 5 minutos."""
    while True:
        time.sleep(300)
        reporte = generar_reporte_archivo(CSV_SISMO, CSV_DISP, os.path.join(CARPETA, "reporte_auto.md"))
        decir("[ANALIZADOR] Reporte actualizado en reporte_auto.md")

def main():
    threading.Thread(target=lcd_bucle, daemon=True).start()
    threading.Thread(target=sismo, daemon=True).start()
    listo.wait()
    threading.Thread(target=sniffer, daemon=True).start()
    threading.Thread(target=tarea_analisis, daemon=True).start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        zumbador.apagar()
        limpiar()
        decir(f"\nDetenido. Datos guardados en {CARPETA}")


if __name__ == "__main__":
    main()
