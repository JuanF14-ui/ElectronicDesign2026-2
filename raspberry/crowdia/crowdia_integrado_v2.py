# CROWDIA_INTEGRADO_V2
# Sismometro + dispositivos + LCD + buzzer + VOZ (parlante con PAM8403).
#
# Usa los mismos modulos que crowdia_integrado.py (config, utils, lcd, buzzer, sismometro,
# sniffer, analizador_integrado) mas crowdia_voz.py, SIN modificar ninguno de ellos.
# Por eso crowdia_integrado.py sigue funcionando igual que antes.
#
# Que agrega frente a crowdia_integrado.py:
#   1. Voz: "Sistema Crowdia listo" al terminar la calibracion, "Alerta de sismo" repetida
#      cada VOZ_REPETIR_S segundos mientras dura la alarma, "Fin de la alerta" al terminar y,
#      si VOZ_NUEVO_DISPOSITIVO = True, "Nuevo dispositivo detectado".
#   2. La regla de alerta de las pruebas P13/P14 va escrita aqui (clase DetectorV2), asi
#      funciona igual aunque en la Pi este la version vieja de sismometro.py:
#        alerta (sismo)  = >= T_MIN s sobre umbral y >= FRAC_MIN del tiempo por encima de ALERTA_MG
#        alarma (buzzer y voz) = alerta y pico >= BUZZER_MG
#
# Uso (en la carpeta donde estan los demas modulos):
#   python3 crowdia_integrado_v2.py
#   python3 crowdia_integrado_v2.py --etiqueta golpe
import os
import math
import time
import socket
import threading

from config import (CARPETA, CSV_SISMO, CSV_DISP, FS, HP_S, T_MIN, FRAC_MIN,
                    BUZZER_MG, PUERTO)
from utils import decir, guardar, listo
from lcd import pantalla, lcd_bucle, limpiar
from buzzer import zumbador
import sismometro as sm
import sniffer as sn
from analizador_integrado import generar_reporte_archivo
from crowdia_voz import Voz, VOZ_REPETIR_S

VOZ_NUEVO_DISPOSITIVO = True   # False: la voz no avisa cada celular nuevo (el buzzer si pita)

decir("CROWDIA v2: sismometro + dispositivos + LCD + buzzer + voz")
voz = Voz()   # genera los .wav la primera vez (puede tardar unos segundos)


# ============ SISMOMETRO CON LA REGLA DE ALERTA ============
class DetectorV2(sm.Detector):

    @property
    def alerta(self):
        # Sismo: el tiempo entre la primera y la ultima excedencia de ALERTA_MG es >= T_MIN
        # y al menos FRAC_MIN de ese tiempo estuvo por encima. Un golpe aislado no lo cumple.
        return (self.en_evento and self.seg_sobre_umbral >= T_MIN
                and self.fraccion >= FRAC_MIN)

    @property
    def alarma(self):
        # Buzzer y voz: solo si hay sismo Y el pico es fuerte
        return self.alerta and self.pmax * 1000 >= BUZZER_MG


def mostrar_estado(det, ahora):
    sta_mg = det.sta * 1000
    pico_mg = det.pico * 1000
    pmax_mg = det.pmax * 1000
    dur = det.duracion(ahora)
    ints = sm.intensidad(pmax_mg) if det.en_evento else "-"

    if det.alerta:
        estado = "ALERTA SISMO"
        pantalla["l1"] = f"ALERTA SISMO {ints}"
    elif det.en_evento:
        estado = f"EVENTO {dur:3.1f}s"
        pantalla["l1"] = f"EVT {dur:.0f}s {pmax_mg:.0f}mg {ints}"
    else:
        estado = "Reposo"
        pantalla["l1"] = f"Reposo {sta_mg:.0f} mg"

    linea = f"\r{estado:<12} |{sm.barra(sta_mg):<25}|"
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
    resumen += f" | int {sm.intensidad(pmax_mg)}"
    resumen += " | ALERTA" if alerta else " | sin alerta"
    decir(resumen)

    guardar(CSV_SISMO,
            ["fecha", "tipo", "duracion_s", "sobre_umbral_s", "fraccion", "pico_mg", "intensidad", "alerta"],
            [time.strftime("%Y-%m-%d %H:%M:%S"), tipo, round(dur, 2), round(dsig, 2),
             round(frac, 2), round(pmax_mg, 1), sm.intensidad(pmax_mg), alerta])

    grabador.terminar_evento(ahora, sm.armar_meta(det.t0, tipo, dur, dsig, frac, det.pmax, alerta))


def sismo():
    sm.iniciar_sensor()
    base, ruido = sm.calibrar()
    voz.decir("listo")
    listo.set()

    detector = DetectorV2(ruido)
    grabador = sm.Grabador()
    contador = 0
    t_siguiente = time.time()
    t_voz = 0.0            # ultima vez que se dijo "Alerta de sismo"
    hablo_alerta = False   # si en este evento ya sono la voz de alerta

    while True:
        try:
            s = sm.leer()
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

        alarma = detector.alarma
        zumbador.alarma = alarma
        if alarma and ahora - t_voz >= VOZ_REPETIR_S:
            voz.decir("alerta_sismo")
            t_voz = ahora
            hablo_alerta = True

        if detector.debe_terminar():
            cerrar_evento(detector, grabador, ahora)
            if hablo_alerta:
                voz.decir("fin_alerta")
            hablo_alerta = False
            t_voz = 0.0

        contador += 1
        if contador % 5 == 0:
            mostrar_estado(detector, ahora)

        t_siguiente += 1 / FS
        time.sleep(max(0, t_siguiente - time.time()))


# ============ DISPOSITIVOS ============
def sniffer():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("0.0.0.0", PUERTO))
    sock.settimeout(1.0)

    ventana = 0
    historial = {}
    celulares_antes = 0
    while True:
        ventana += 1
        vistos = sn.escuchar_ventana(sock)
        celulares = sn.reportar(ventana, vistos, historial)   # imprime, guarda CSV y escribe la LCD

        for mac in vistos:
            historial[mac] = ventana

        if celulares > celulares_antes:
            zumbador.pitidos(min(celulares - celulares_antes, 3))
            if VOZ_NUEVO_DISPOSITIVO and not zumbador.alarma:   # no tapar una alerta de sismo
                voz.decir("nuevo_dispositivo")
        celulares_antes = celulares


# ============ REPORTE CADA 5 MINUTOS ============
def tarea_analisis():
    while True:
        time.sleep(300)
        generar_reporte_archivo(CSV_SISMO, CSV_DISP, os.path.join(CARPETA, "reporte_auto.md"))
        decir("[ANALIZADOR] Reporte actualizado en reporte_auto.md")


# ============ ARRANQUE ============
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
