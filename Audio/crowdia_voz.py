# CROWDIA - Modulo de voz (Raspberry Pi Zero 2 W -> PWM GPIO13 -> filtro RC -> PAM8403)
# Genera las frases con espeak-ng (una sola vez, se guardan como .wav) y las
# reproduce con aplay en un hilo aparte, para no frenar el sismometro (50 Hz).
# Conexiones y configuracion: docs/03_audio_pam8403.md
import os, subprocess, threading, queue, shutil

AUDIO_DEV = "plughw:Headphones"                  # salida PWM (ver `aplay -l`)
CARPETA_AUDIO = os.path.expanduser("~/crowdia/audio")
VOZ_IDIOMA = "es"
VOZ_VELOCIDAD = 140      # palabras por minuto
VOZ_AMPLITUD = 100       # 0-200 (espeak-ng). Con el divisor 1k/100 ohm, 100 = ~0,36 W a 8 ohm
VOZ_REPETIR_S = 8        # segundos entre repeticiones del aviso mientras dure la alarma

FRASES = {
    "listo": "Sistema Crowdia listo",
    "alerta_sismo": "Alerta de sismo. Protéjase.",
    "fin_alerta": "Fin de la alerta",
    "nuevo_dispositivo": "Nuevo dispositivo detectado",
}


class Voz:
    def __init__(self, regenerar=False):
        self.cola = queue.Queue(maxsize=4)
        self.activa = bool(shutil.which("espeak-ng") and shutil.which("aplay"))
        if not self.activa:
            print("AVISO: voz desactivada (instala espeak-ng y alsa-utils)")
            return
        os.makedirs(CARPETA_AUDIO, exist_ok=True)
        for clave, texto in FRASES.items():
            ruta = self._ruta(clave)
            if regenerar or not os.path.exists(ruta):
                self._sintetizar(texto, ruta)
        threading.Thread(target=self._bucle, daemon=True).start()

    def _ruta(self, clave):
        return os.path.join(CARPETA_AUDIO, clave + ".wav")

    def _sintetizar(self, texto, ruta):
        try:
            subprocess.run(["espeak-ng", "-v", VOZ_IDIOMA, "-s", str(VOZ_VELOCIDAD),
                            "-a", str(VOZ_AMPLITUD), "-w", ruta, texto],
                           check=True, timeout=20)
        except Exception as e:
            print(f"AVISO: no se pudo generar '{texto}' ({e})")

    def decir(self, clave_o_texto):
        # clave de FRASES (usa el .wav guardado) o texto libre (se sintetiza al vuelo)
        if not self.activa:
            return
        try:
            self.cola.put_nowait(clave_o_texto)
        except queue.Full:
            pass   # si hay mucho pendiente, se descarta: la alarma no debe acumular retraso

    def _bucle(self):
        while True:
            item = self.cola.get()
            try:
                if item in FRASES:
                    ruta = self._ruta(item)
                else:
                    ruta = os.path.join(CARPETA_AUDIO, "_tmp.wav")
                    self._sintetizar(item, ruta)
                if os.path.exists(ruta):
                    subprocess.run(["aplay", "-q", "-D", AUDIO_DEV, ruta], timeout=30)
            except Exception as e:
                print(f"AVISO: error de audio ({e})")


if __name__ == "__main__":
    # Prueba rapida: python3 crowdia_voz.py
    import time
    v = Voz(regenerar=True)
    for k in FRASES:
        v.decir(k)
    time.sleep(12)
