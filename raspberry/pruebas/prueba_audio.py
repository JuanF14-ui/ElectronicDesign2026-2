# CROWDIA - Prueba de la cadena de audio (GPIO13 -> filtro RC -> PAM8403 -> parlante)
# Uso:
#   python3 prueba_audio.py tono            # seno de 440 Hz, 2 s
#   python3 prueba_audio.py barrido         # 300 Hz ... 10 kHz: comprueba la respuesta del filtro
#   python3 prueba_audio.py voz "Hola"      # voz con espeak-ng
#   python3 prueba_audio.py todo
import argparse, math, os, struct, subprocess, sys, tempfile, wave

#AUDIO_DEV = "plughw:Headphones"   # ver `aplay -l`
AUDIO_DEV = "plughw:1,0"
SR = 48000


def reproducir(ruta):
    subprocess.run(["aplay", "-q", "-D", AUDIO_DEV, ruta], check=True)


def tono(f=440, seg=2.0, vol=0.5):
    # vol 0-1 respecto a la escala completa del PWM. Con el divisor 1k/100 ohm,
    # vol = 1.0 da ~0,15 V pico en el PAM8403 (por debajo del limite de ~0,3 V).
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as t:
        ruta = t.name
    with wave.open(ruta, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        for n in range(int(SR * seg)):
            s = int(32767 * vol * math.sin(2 * math.pi * f * n / SR))
            w.writeframes(struct.pack("<hh", s, s))
    try:
        reproducir(ruta)
    finally:
        os.remove(ruta)


def barrido():
    # Con fc ~ 5,3 kHz, 300 Hz-3 kHz deben sonar casi igual; 6 y 10 kHz, mas bajos
    for f in (300, 1000, 3000, 6000, 10000):
        print(f"{f} Hz")
        tono(f, seg=1.5)


def voz(texto="Prueba de audio del sistema Crowdia"):
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as t:
        ruta = t.name
    try:
        subprocess.run(["espeak-ng", "-v", "es", "-s", "140", "-a", "180", "-w", ruta, texto], check=True)
        reproducir(ruta)
    finally:
        os.remove(ruta)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Prueba de audio CROWDIA")
    ap.add_argument("modo", choices=["tono", "barrido", "voz", "todo"])
    ap.add_argument("texto", nargs="?", default="Prueba de audio del sistema Crowdia")
    a = ap.parse_args()
    if a.modo in ("tono", "todo"): tono()
    if a.modo in ("barrido", "todo"): barrido()
    if a.modo in ("voz", "todo"): voz(a.texto)
