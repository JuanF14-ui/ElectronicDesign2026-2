import time
import threading
from config import BUZZER_PIN, BUZZER_ACTIVO, FREQ_TONO

try:
    from gpiozero import PWMOutputDevice
    _salida = PWMOutputDevice(BUZZER_PIN, frequency=FREQ_TONO, initial_value=0)
except Exception as error:
    _salida = None
    print(f"AVISO: buzzer desactivado ({error})")


class Buzzer:
    def __init__(self):
        self.alarma = False
        self.pendientes = 0
        self._lock = threading.Lock()
        threading.Thread(target=self._bucle, daemon=True).start()

    def pitidos(self, cantidad):
        with self._lock:
            self.pendientes += cantidad

    def apagar(self):
        self.alarma = False
        if _salida:
            _salida.off()

    def _encender(self, si):
        if not _salida:
            return
        potencia = 1.0 if BUZZER_ACTIVO else 0.5
        _salida.value = potencia if si else 0

    def _pitar(self, tiempo_on, tiempo_off):
        self._encender(True)
        time.sleep(tiempo_on)
        self._encender(False)
        time.sleep(tiempo_off)

    def _bucle(self):
        while True:
            if self.alarma:
                self._pitar(0.15, 0.15)
            elif self.pendientes > 0:
                with self._lock:
                    self.pendientes -= 1
                self._pitar(0.08, 0.25)
            else:
                time.sleep(0.05)


zumbador = Buzzer()
