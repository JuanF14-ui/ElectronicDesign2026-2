import socket
import time
import hashlib
from config import (PUERTO, DURACION_SCAN, UMBRAL_RSSI, SAL, MACS_SISTEMA,
                    PAQ_MIN, AGRUPAR_DB, CSV_DISP, CSV_RESUMEN)
from utils import decir, guardar
from lcd import pantalla
from buzzer import zumbador

ENCABEZADO_DISP = ["fecha", "ventana", "id_hash", "aleatoria", "paquetes",
                   "rssi_max", "tipos", "estado", "grupo"]
ENCABEZADO_RESUMEN = ["fecha", "ventana", "mac_vistas", "contados_crudo", "fijas",
                      "estables", "grupos_efimeros", "estimado", "celulares_est"]


# Utilidades de MAC
def hash_mac(mac):
    return hashlib.sha256((SAL + mac).encode()).hexdigest()[:12]


def es_aleatoria(mac):
    return (int(mac[1], 16) & 2) != 0


# Clasificacion
def estado_de(mac, datos, ventana, historial):
    if mac in MACS_SISTEMA:
        return "sistema"
    if datos["max"] < UMBRAL_RSSI:
        return "debil"
    if not es_aleatoria(mac):
        return "fija"
    if datos["n"] >= PAQ_MIN or historial.get(mac) == ventana - 1:
        return "estable"
    return "efimera"


def agrupar_efimeras(vistos, estados):
    rssi_estables = [vistos[m]["max"] for m in estados if estados[m] == "estable"]
    efimeras = sorted((m for m in estados if estados[m] == "efimera"),
                      key=lambda m: -vistos[m]["max"])   # de mas fuerte a mas debil

    grupos = {}
    cantidad = 0
    rssi_anterior = None
    for mac in efimeras:
        rssi = vistos[mac]["max"]
        if any(abs(rssi - r) <= AGRUPAR_DB for r in rssi_estables):
            grupos[mac] = "=estable"
            continue
        if rssi_anterior is None or rssi_anterior - rssi > AGRUPAR_DB:
            cantidad += 1                                # empieza un grupo nuevo
        grupos[mac] = f"G{cantidad}"
        rssi_anterior = rssi
    return grupos, cantidad


# Reporte
def guardar_ventana(fecha, ventana, vistos, estados, grupos, cuentas):
    for mac, d in vistos.items():
        guardar(CSV_DISP, ENCABEZADO_DISP,
                [fecha, ventana, hash_mac(mac), es_aleatoria(mac), d["n"], d["max"],
                 "/".join(sorted(d["tipos"])), estados[mac], grupos.get(mac, "")])
    guardar(CSV_RESUMEN, ENCABEZADO_RESUMEN,
            [fecha, ventana, len(vistos), cuentas["crudo"], cuentas["fijas"],
             cuentas["estables"], cuentas["grupos"], cuentas["estimado"], cuentas["celulares"]])


def imprimir_ventana(fecha, ventana, vistos, estados, grupos, cuentas):
    c = cuentas
    texto = f"\n\n[SCAN {ventana}] {fecha[11:]} | Estimado {c['estimado']} dispositivos"
    texto += f" ({c['fijas']} fijos + {c['estables']} aleatorios estables + {c['grupos']} grupos efimeros)"
    texto += f" | sin agrupar habria contado {c['crudo']}\n"
    texto += f"{'MAC':<18} {'paquetes':>8} {'RSSI max':>8}  {'tipo':<9} {'estado':<8} {'grupo':<8} nota\n"

    if not vistos:
        texto += "(no llego ningun paquete del ESP32)"
    else:
        filas = []
        for mac, d in sorted(vistos.items(), key=lambda x: -x[1]["max"]):
            tipos = "/".join(sorted(d["tipos"]))
            nota = MACS_SISTEMA.get(mac, "")
            filas.append(f"{mac:<18} {d['n']:>8} {d['max']:>8}  {tipos:<9} "
                         f"{estados[mac]:<8} {grupos.get(mac, ''):<8} {nota}")
        texto += "\n".join(filas)
    decir(texto + "\n")


def reportar(ventana, vistos, historial):
    estados = {mac: estado_de(mac, d, ventana, historial) for mac, d in vistos.items()}
    grupos, n_grupos = agrupar_efimeras(vistos, estados)

    fijas = list(estados.values()).count("fija")
    estables = list(estados.values()).count("estable")
    efimeras = list(estados.values()).count("efimera")
    cuentas = {
        "crudo": fijas + estables + efimeras,   # sin agrupar
        "fijas": fijas,
        "estables": estables,
        "grupos": n_grupos,
        "estimado": fijas + estables + n_grupos,
        "celulares": estables + n_grupos,
    }

    fecha = time.strftime("%Y-%m-%d %H:%M:%S")
    guardar_ventana(fecha, ventana, vistos, estados, grupos, cuentas)
    imprimir_ventana(fecha, ventana, vistos, estados, grupos, cuentas)

    if vistos:
        pantalla["l2"] = f"Cel:{cuentas['celulares']} Eq:{cuentas['estimado']} S{ventana}"
    else:
        pantalla["l2"] = f"Sin ESP32  S{ventana}"
    return cuentas["celulares"]


# Recepcion
def leer_paquete(sock):
    try:
        datos, _ = sock.recvfrom(1024)
        _nodo, mac, tipo, rssi = datos.decode().strip().split(",")[:4]
        return mac, tipo, int(rssi)
    except (socket.timeout, ValueError, UnicodeDecodeError):
        return None


def escuchar_ventana(sock):
    vistos = {}
    fin = time.time() + DURACION_SCAN
    while time.time() < fin:
        paquete = leer_paquete(sock)
        if paquete is None:
            continue
        mac, tipo, rssi = paquete
        d = vistos.setdefault(mac, {"n": 0, "max": -200, "tipos": set()})
        d["n"] += 1
        d["max"] = max(d["max"], rssi)
        d["tipos"].add(tipo)
    return vistos


def sniffer():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("0.0.0.0", PUERTO))
    sock.settimeout(1.0)

    ventana = 0
    historial = {}
    celulares_antes = 0
    while True:
        ventana += 1
        vistos = escuchar_ventana(sock)
        celulares = reportar(ventana, vistos, historial)

        for mac in vistos:
            historial[mac] = ventana

        if celulares > celulares_antes:
            zumbador.pitidos(min(celulares - celulares_antes, 3))
        celulares_antes = celulares
