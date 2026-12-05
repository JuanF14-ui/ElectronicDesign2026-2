# SISMOMETRO

import time
import math
import os
import csv
import threading
from collections import deque
import smbus

from config import (I2C_BUS, ADDR, FS, CAL_S, HP_S, STA_S, LTA_S, ON, OFF, UMBRAL_MIN,
                    ALERTA_MG, T_MIN, FRAC_MIN, BUZZER_MG, LIM, NOM,
                    PRE_S, POST_S, MAX_S, DURACION_SCAN,
                    CARPETA_EVT, CSV_SISMO, CSV_INDICE, ARGS)
from utils import decir, guardar, listo
from lcd import pantalla
from buzzer import zumbador

bus = None


def iniciar_sensor():
    global bus
    bus = smbus.SMBus(I2C_BUS)
    bus.write_byte_data(ADDR, 0x6B, 0)
    bus.write_byte_data(ADDR, 0x1A, 4)


def leer():
    d = bus.read_i2c_block_data(ADDR, 0x3B, 6)
    crudos = [(d[i] << 8) | d[i + 1] for i in (0, 2, 4)]
    return [(v - 65536 if v > 32767 else v) / 16384 for v in crudos]


def intensidad(mg):
    for limite, nombre in zip(LIM, NOM):
        if mg < limite:
            return nombre
    return NOM[-1]


def barra(mg):
    bloques = int(25 * math.log10(max(mg, 1)) / math.log10(650))
    return "█" * min(bloques, 25)


def armar_meta(t0, tipo, dur, dsig, frac, pmax, alerta):
    return {"t0": t0, "tipo": tipo, "dur": round(dur, 2), "dsig": round(dsig, 2),
            "frac": round(frac, 2), "pico": round(pmax * 1000, 1), "alerta": alerta}


def calibrar():
    decir(f"Calibrando {CAL_S} s: no toques el sensor ni la mesa")
    time.sleep(2)

    muestras = []
    fin = time.time() + CAL_S
    while time.time() < fin:
        muestras.append(leer())
        time.sleep(1 / FS)

    base = [sum(m[i] for m in muestras) / len(muestras) for i in range(3)]
    ruido = sum(math.dist(m, base) for m in muestras) / len(muestras)
    gravedad = math.sqrt(sum(x * x for x in base))

    pantalla["l1"] = "Listo"
    pantalla["l2"] = "Escaneando..."
    decir(f"Listo. Gravedad {gravedad:.3f} g | Ruido {ruido*1000:.1f} mg | {len(muestras) / CAL_S:.0f} Hz")
    decir(f"Escaneando dispositivos en ventanas de {DURACION_SCAN} s...")
    decir(f"Eventos se graban en {CARPETA_EVT} | etiqueta de la sesion: {ARGS.etiqueta or 'ninguna'}\n")
    return base, ruido


class Detector:

    def __init__(self, ruido):
        self.sta = ruido
        self.lta = ruido
        self.pico = 0.0
        self.r = 0.0
        self.en_evento = False
        self._reiniciar_evento(0.0)

    def _reiniciar_evento(self, ahora):
        self.t0 = ahora
        self.pmax = 0.0
        self.t_primera = 0.0
        self.t_ultima = 0.0
        self.excedencias = 0
        self.muestras = 0

    def actualizar(self, a):
        self.sta += (a - self.sta) / (STA_S * FS)
        if not self.en_evento:
            self.lta += (a - self.lta) / (LTA_S * FS)
        self.pico = max(self.pico * 0.995, a)
        self.r = self.sta / max(self.lta, 1e-4)

    def debe_disparar(self):
        return (not self.en_evento
                and self.r >= ON
                and self.sta * 1000 >= UMBRAL_MIN)

    def iniciar_evento(self, ahora):
        self.en_evento = True
        self._reiniciar_evento(ahora)

    def registrar(self, a, ahora):
        self.pmax = max(self.pmax, a)
        if a * 1000 >= ALERTA_MG:
            if self.excedencias == 0:
                self.t_primera = ahora
            self.t_ultima = ahora
            self.excedencias += 1
        if self.excedencias > 0:
            self.muestras += 1

    def debe_terminar(self):
        return self.en_evento and self.r <= OFF

    def duracion(self, ahora):
        return ahora - self.t0 if self.en_evento else 0.0

    @property
    def seg_sobre_umbral(self):
        return self.t_ultima - self.t_primera if self.excedencias > 1 else 0.0

    @property
    def fraccion(self):
        return self.excedencias / self.muestras if self.muestras > 0 else 0.0

    @property
    def alerta(self):
        # Regla de sismo (P13/P14): >= T_MIN s entre la primera y la ultima excedencia
        # y >= FRAC_MIN del tiempo por encima de ALERTA_MG. Un golpe aislado no la cumple.
        return (self.en_evento and self.seg_sobre_umbral >= T_MIN
                and self.fraccion >= FRAC_MIN)

    @property
    def alarma(self):
        # Buzzer: solo si hay alerta de sismo Y el pico es fuerte (>= BUZZER_MG)
        return self.alerta and self.pmax * 1000 >= BUZZER_MG


def guardar_evento(muestras, meta):
    nombre = "evt_" + time.strftime("%Y%m%d_%H%M%S", time.localtime(meta["t0"])) + ".csv"
    with open(os.path.join(CARPETA_EVT, nombre), "w", newline="") as f:
        escritor = csv.writer(f)
        escritor.writerow(["t_s", "ax_g", "ay_g", "az_g", "vib_mg"])
        for t, x, y, z, a in muestras:
            escritor.writerow([round(t - meta["t0"], 3), round(x, 5), round(y, 5),
                               round(z, 5), round(a * 1000, 2)])

    fecha = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(meta["t0"]))
    guardar(CSV_INDICE,
            ["archivo", "fecha", "fs_hz", "regla_tipo", "duracion_s", "sobre_umbral_s",
             "fraccion", "pico_mg", "alerta_regla", "etiqueta"],
            [nombre, fecha, FS, meta["tipo"], meta["dur"], meta["dsig"], meta["frac"],
             meta["pico"], meta["alerta"], ARGS.etiqueta])
    decir(f"[GRABADO] {nombre} ({len(muestras)} muestras, etiqueta: {ARGS.etiqueta or 'sin etiqueta'})")


class Grabador:

    def __init__(self):
        self.previo = deque(maxlen=PRE_S * FS)
        self.captura = None

    def _guardar_y_cerrar(self):
        c = self.captura
        threading.Thread(target=guardar_evento, args=(c["datos"], c["meta"]), daemon=True).start()
        self.captura = None

    def seguir(self, muestra, ahora, pmax):
        c = self.captura
        if c is None:
            return
        c["datos"].append(muestra)
        duracion = ahora - c["t0"]

        if c["meta"] is None and duracion > MAX_S:
            c["meta"] = armar_meta(c["t0"], "largo", duracion, 0, 0, pmax, False)

        pasaron_post = c["fin"] is not None and ahora >= c["fin"] + POST_S
        if pasaron_post or duracion > MAX_S:
            self._guardar_y_cerrar()

    def iniciar(self, ahora):
        if self.captura is not None:
            self._guardar_y_cerrar()
        self.captura = {"t0": ahora, "fin": None, "datos": list(self.previo), "meta": None}

    def terminar_evento(self, ahora, meta):
        if self.captura is not None:
            self.captura["fin"] = ahora
            self.captura["meta"] = meta


def mostrar_estado(det, ahora):
    sta_mg = det.sta * 1000
    pico_mg = det.pico * 1000
    pmax_mg = det.pmax * 1000
    dur = det.duracion(ahora)
    ints = intensidad(pmax_mg) if det.en_evento else "-"

    if det.alerta:
        estado = "ALERTA SISMO"
        pantalla["l1"] = f"ALERTA SISMO {ints}"
    elif det.en_evento:
        estado = f"EVENTO {dur:3.1f}s"
        pantalla["l1"] = f"EVT {dur:.0f}s {pmax_mg:.0f}mg {ints}"
    else:
        estado = "Reposo"
        pantalla["l1"] = f"Reposo {sta_mg:.0f} mg"

    linea = f"\r{estado:<12} |{barra(sta_mg):<25}|"
    linea += f" Vib {sta_mg:5.1f} mg | Pico {pico_mg:5.1f} mg"
    linea += f" | R {det.r:4.1f} | Int {ints:<6}  "
    decir(linea, fin="")


def cerrar_evento(det, grabador, ahora):
    dur = det.duracion(ahora)
    dsig = det.seg_sobre_umbral
    frac = det.fraccion
    alerta = det.alerta
    pmax_mg = det.pmax * 1000
    tipo = "golpe/impulso" if dsig < T_MIN else "sostenido"

    det.en_evento = False
    zumbador.alarma = False

    resumen = f"\n[SISMO] {time.strftime('%H:%M:%S')} Evento {tipo}: {dur:.1f} s"
    resumen += f" | sobre umbral {dsig:.1f} s ({frac*100:.0f}%) | pico {pmax_mg:.0f} mg"
    resumen += f" | int {intensidad(pmax_mg)}"
    resumen += " | ALERTA" if alerta else " | sin alerta"
    decir(resumen)

    guardar(CSV_SISMO,
            ["fecha", "tipo", "duracion_s", "sobre_umbral_s", "fraccion", "pico_mg", "intensidad", "alerta"],
            [time.strftime("%Y-%m-%d %H:%M:%S"), tipo, round(dur, 2), round(dsig, 2),
             round(frac, 2), round(pmax_mg, 1), intensidad(pmax_mg), alerta])

    grabador.terminar_evento(ahora, armar_meta(det.t0, tipo, dur, dsig, frac, det.pmax, alerta))


def sismo():
    iniciar_sensor()
    base, ruido = calibrar()
    listo.set()

    detector = Detector(ruido)
    grabador = Grabador()
    contador = 0
    t_siguiente = time.time()

    while True:
        try:
            s = leer()
        except OSError:
            time.sleep(1 / FS)
            continue

        base = [b + (v - b) / (HP_S * FS) for b, v in zip(base, s)]
        a = math.dist(s, base)
        ahora = time.time()
        muestra = (ahora, s[0], s[1], s[2], a)

        grabador.seguir(muestra, ahora, detector.pmax)
        grabador.previo.append(muestra)

        detector.actualizar(a)
        if detector.debe_disparar():
            detector.iniciar_evento(ahora)
            grabador.iniciar(ahora)
        if detector.en_evento:
            detector.registrar(a, ahora)

        zumbador.alarma = detector.alarma

        if detector.debe_terminar():
            cerrar_evento(detector, grabador, ahora)

        contador += 1
        if contador % 5 == 0:
            mostrar_estado(detector, ahora)

        t_siguiente += 1 / FS
        time.sleep(max(0, t_siguiente - time.time()))
