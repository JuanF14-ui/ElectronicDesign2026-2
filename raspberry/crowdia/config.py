import os
import argparse

ETIQUETAS = ["sacudida", "golpe", "golpes_repetidos", "caminar", "puerta",
             "objeto_cae", "sensor_movido", "otro"]

_parser = argparse.ArgumentParser(description="CROWDIA: sismometro + dispositivos")
_parser.add_argument("--etiqueta", choices=ETIQUETAS, default="",
                     help="etiqueta provisional para los eventos de esta sesion")
ARGS = _parser.parse_args()

CARPETA = os.path.expanduser("~/.picoclaw/workspace/crowdia")
CARPETA_EVT = os.path.expanduser("~/.picoclaw/workspace/crowdia/eventos")
os.makedirs(CARPETA, exist_ok=True)
os.makedirs(CARPETA_EVT, exist_ok=True)

CSV_DISP = os.path.join(CARPETA, "dispositivos_v3.csv")
CSV_RESUMEN = os.path.join(CARPETA, "resumen_v3.csv")
CSV_SISMO = os.path.join(CARPETA, "sismos_v3.csv")
CSV_INDICE = os.path.join(CARPETA_EVT, "indice.csv")

# LCD 16x2
LCD_RS, LCD_E = 17, 18
LCD_D = [27, 22, 23, 24]     # D4, D5, D6, D7
LCD_COLS = 16

# BUZZER
BUZZER_PIN = 26
BUZZER_ACTIVO = True
FREQ_TONO = 440
BUZZER_MG = 50

# SNIFFER
PUERTO = 5005
DURACION_SCAN = 60           # segundos
UMBRAL_RSSI = -65            # umbral MAC
SAL = "crowdia-2026"
MACS_SISTEMA = {
    "2C:CF:67:9B:6D:5C": "Raspberry Pi",
    "78:1C:3C:E3:E8:38": "ESP32 NODO_1",
}
PAQ_MIN = 10                 # paquetes para confirmar una MAC aleatoria
AGRUPAR_DB = 4               # MAC efimeras a +-4 dB se cuentan como un solo equipo

# SISMOMETRO
I2C_BUS = 3
ADDR = 0x68
FS = 50
CAL_S = 10                   # segundos
HP_S = 0.5

STA_S = 0.5                  # promedio corto
LTA_S = 60                   # promedio largo
ON = 4.0
OFF = 2.5
UMBRAL_MIN = 15

ALERTA_MG = 39
T_MIN = 2.0
FRAC_MIN = 0.2

# Intensidades
LIM = [1.7, 14, 39, 92, 180, 340, 650]
NOM = ["I", "II-III", "IV", "V", "VI", "VII", "VIII", "IX+"]

# GRABADOR DE EVENTOS
PRE_S = 5
POST_S = 2
MAX_S = 60
