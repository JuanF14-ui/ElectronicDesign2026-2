import time
from config import LCD_RS, LCD_E, LCD_D, LCD_COLS

pantalla = {"l1": "CROWDIA", "l2": "Calibrando..."}

try:
    from luma.core.interface.parallel import bitbang_6800
    from luma.lcd.device import hd44780
    _lcd = hd44780(bitbang_6800(RS=LCD_RS, E=LCD_E, PINS=LCD_D), width=LCD_COLS, height=2)
except Exception as error:
    _lcd = None
    print(f"AVISO: LCD desactivada ({error})")


def _texto_actual():
    linea1 = pantalla["l1"][:LCD_COLS].ljust(LCD_COLS)
    linea2 = pantalla["l2"][:LCD_COLS].ljust(LCD_COLS)
    return linea1 + "\n" + linea2


def lcd_bucle():
    anterior = None
    while True:
        texto = _texto_actual()
        if _lcd and texto != anterior:
            try:
                _lcd.text = texto
                anterior = texto
            except Exception:
                pass
        time.sleep(0.5)


def limpiar():
    if _lcd:
        _lcd.clear()
