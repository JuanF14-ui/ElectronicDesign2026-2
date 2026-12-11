# CROWDIA · Carcasa del gateway (v1)
# Modelo paramétrico en CadQuery. Tres piezas:
#   1. frente        tapa frontal (LED RGB y tornillos)
#   2. cuerpo        caja trasera (PCB del gateway, USB del ESP32, compartimiento de la batería)
#   3. tapa_baterias tapa del compartimiento (es la MISMA pieza que la del sniffer)
#
# Coordenadas (mm), vistas desde el frente: X de izquierda a derecha, Z de abajo hacia arriba,
# Y hacia atrás. Y = 0 es el borde abierto del cuerpo; el frente ocupa Y de -2.5 a 0.
#
# Distribución: la PCB arriba; el portapilas abajo y a la derecha, lejos de la antena del ESP32
# (que está arriba a la izquierda); a la izquierda del portapilas queda libre el paso del cable USB
# del ESP32, que entra por la pared de abajo.
#
# Uso:  python3 carcasa_gateway.py <carpeta_salida>
import sys
import cadquery as cq
from carcasa_sniffer import caja, cil, caja_redondeada, prisma_xy

# ---------------------------------------------------------------- generales
PARED, PARED_TRAS, T_FRENTE, R_ESQ, HOLG = 2.5, 3.0, 2.5, 4.0, 0.25
XI0 = ZI0 = PARED

# ---------------------------------------------------------------- PCB del gateway (Gerber del 5/12)
PCB_W, PCB_H, PCB_T = 100.0, 60.0, 1.6
PCB_X0 = XI0 + 3.0                   # 3 mm de holgura a la pared izquierda
PCB_Y = 27.0                         # cara de componentes: 27 mm libres al frente (módulos de ~15 mm + jumpers)
PCB_AGUJEROS = [(1.492, 1.453), (98.393, 1.580), (98.520, 58.476), (1.492, 58.603)]   # Ø2,2 (M2)
def pcb(xl, yl):
    return PCB_X0 + xl, PCB_Z0 + yl

# ---------------------------------------------------------------- compartimiento de la batería (igual al sniffer)
PORTA_L, PORTA_A, PORTA_P = 79.0, 21.0, 22.0
COMP_Z0 = 4.0
COMP_Z1 = COMP_Z0 + PORTA_A + 1.0                 # 26.0
REPISA_T = TABIQUE_T = TAPA_T = 1.6
PCB_Z0 = COMP_Z1 + REPISA_T + 3.0                 # 30.6: la PCB va encima del compartimiento
ZI1 = PCB_Z0 + PCB_H + 9.5                        # 100.1: deja los postes de arriba por encima de la PCB
                                                  # (si no, el de la izquierda tapa el tornillo de la PCB)
ALTO = ZI1 + PARED                                # 96.1
YI1 = PCB_Y + PCB_T + 3.5                         # 32.1: cara interna de la pared trasera
PROF_CUERPO = YI1 + PARED_TRAS                    # 35.1
REBORDE_T = PARED_TRAS - TAPA_T                   # 1.4
Y_REBORDE = YI1 + REBORDE_T                       # 33.5
TABIQUE_Y1 = Y_REBORDE - 0.5 - PORTA_P            # 11.0
TABIQUE_Y0 = TABIQUE_Y1 - TABIQUE_T               # 9.4
ZONA_LENGUETA, ZONA_GANCHO, SOCAVADO, REB = 2.0, 3.0, 3.0, 2.5
PORTA_L_H = PORTA_L + 0.6
CAV_L = ZONA_LENGUETA + PORTA_L_H + ZONA_GANCHO + SOCAVADO   # 87.6

# USB del ESP32 DevKit: en el borde de abajo del módulo, centrado en x = 18,7 de la PCB
USB_X = PCB_X0 + 18.71
USB_SEMI = 6.25                      # mitad del ancho de la abertura (12,5 mm para el plástico del conector)
XB = USB_X + USB_SEMI + 0.5          # cara izquierda del bloque del compartimiento
KX0 = XB + 2.0
KX1 = KX0 + CAV_L
XI1 = KX1 + 3.7
ANCHO = XI1 + PARED                  # ≈ 127
OX0, OX1 = KX0 + SOCAVADO, KX1
RX0, RX1 = OX0 - REB, OX1 + REB
RZ0, RZ1 = COMP_Z0 - REB, COMP_Z1 + REB
PORTA_X0 = OX0 + ZONA_LENGUETA
PORTA_X1 = PORTA_X0 + PORTA_L_H
GANCHO_Z = (10.0, 20.0)
ALETA_T = 1.2
ALETA_X1 = OX1 - 1.2
ALETA_X0 = ALETA_X1 - ALETA_T
ALETA_Y0 = Y_REBORDE - 8.0
PESTANA_Y0 = ALETA_Y0 + 1.8

# ---------------------------------------------------------------- otros
LED_D = 5.1
LED_XC, LED_ZC = (PCB_X0 + PCB_W + XI1) / 2, 78.0       # a la derecha de la PCB, arriba
TORN_PILOTO, TORN_PASO, ESQ = 2.6, 3.4, 7.0
TORN_C = [(XI0 + ESQ / 2, ZI0 + ESQ / 2), (XI1 - ESQ / 2, ZI0 + ESQ / 2),
          (XI0 + ESQ / 2, ZI1 - ESQ / 2), (XI1 - ESQ / 2, ZI1 - ESQ / 2)]


def cuerpo():
    c = caja_redondeada(0, ANCHO, 0, PROF_CUERPO, 0, ALTO, R_ESQ, 'y')
    c = c.cut(caja_redondeada(XI0, XI1, -1, YI1, ZI0, ZI1, 1.5, 'y'))

    # postes de las esquinas (abajo: hasta la pared trasera o el tabique; arriba: rampa de 45°)
    c = c.union(caja(XI0, XI0 + ESQ, 0, YI1 + 0.01, ZI0, ZI0 + ESQ))
    c = c.union(caja(XI1 - ESQ, XI1, 0, TABIQUE_Y0 + 0.01, ZI0, ZI0 + ESQ))
    zt0, zt1 = ZI1 - ESQ, ZI1
    c = c.union(prisma_xy([(XI0, 0), (XI0 + ESQ, 0), (XI0 + ESQ, 14), (XI0, 21)], zt0, zt1))
    c = c.union(prisma_xy([(XI1 - ESQ, 0), (XI1, 0), (XI1, 21), (XI1 - ESQ, 14)], zt0, zt1))
    for (x, z) in TORN_C:
        c = c.cut(cil((x, z), TORN_PILOTO / 2, 'y', -1, 14))

    # compartimiento de la batería (abajo a la derecha)
    c = c.union(caja(XB, XI1, TABIQUE_Y0, YI1, ZI0, COMP_Z1 + REPISA_T))
    c = c.cut(caja(KX0, KX1, TABIQUE_Y1, YI1 + 0.01, COMP_Z0, COMP_Z1))
    c = c.cut(caja(OX0, OX1, YI1 - 0.01, Y_REBORDE + 0.01, COMP_Z0, COMP_Z1))
    c = c.cut(caja_redondeada(RX0, RX1, Y_REBORDE, PROF_CUERPO + 1, RZ0, RZ1, 1.7, 'y'))
    c = c.cut(caja(RX1 - 0.5, RX1 + 2.7, PROF_CUERPO - 1.2, PROF_CUERPO + 1, 10, 20))
    for (x0, x1) in ((PORTA_X0 - 1.0, PORTA_X0 - 0.2), (PORTA_X1 + 0.2, PORTA_X1 + 1.0)):
        c = c.union(caja(x0, x1, TABIQUE_Y1, TABIQUE_Y1 + 5, COMP_Z0, COMP_Z1))
    c = c.union(prisma_xy([(KX1 + 0.01, PESTANA_Y0), (KX1 - 1.0, PESTANA_Y0),
                           (KX1 - 1.0, PESTANA_Y0 + 0.4), (KX1 + 0.01, PESTANA_Y0 + 1.4)], GANCHO_Z[0], GANCHO_Z[1]))
    for (x0, x1) in ((KX0 + 7, KX0 + 15), (KX1 - 15, KX1 - 7)):
        c = c.cut(caja_redondeada(x0, x1, TABIQUE_Y0 - 1, TABIQUE_Y1 + 1, 17.0, 24.0, 1.5, 'y'))

    # PCB: postes cortos con tornillo M2 desde el frente
    for (xl, yl) in PCB_AGUJEROS:
        x, z = pcb(xl, yl)
        c = c.union(cil((x, z), 2.5, 'y', PCB_Y + PCB_T, YI1 + 0.01))
        c = c.cut(cil((x, z), 0.8, 'y', PCB_Y, PCB_Y + PCB_T + 3.3))

    # USB del ESP32 por la pared de abajo (el conector queda a ~5,6 mm delante de la PCB si el
    # DevKit va soldado con la regleta normal; la abertura cubre de 0,5 a 12 mm)
    c = c.cut(caja_redondeada(USB_X - USB_SEMI, USB_X + USB_SEMI, PCB_Y - 12, PCB_Y - 0.5, -1, ZI0 + 0.5, 2.0, 'z'))
    return c


def frente():
    f = caja_redondeada(0, ANCHO, -T_FRENTE, 0, 0, ALTO, R_ESQ, 'y')
    e0, e1 = HOLG, HOLG + 1.2
    f = f.union(caja(XI0 + e0, XI0 + e1, 0, 3, ZI0 + 9, ZI1 - 9))
    f = f.union(caja(XI1 - e1, XI1 - e0, 0, 3, ZI0 + 9, ZI1 - 9))
    f = f.union(caja(XI0 + 9, XI1 - 9, 0, 3, ZI0 + e0, ZI0 + e1))
    f = f.union(caja(XI0 + 9, XI1 - 9, 0, 3, ZI1 - e1, ZI1 - e0))
    f = f.cut(cil((LED_XC, LED_ZC), LED_D / 2, 'y', -T_FRENTE - 1, 4))
    for (x, z) in TORN_C:
        f = f.cut(cil((x, z), TORN_PASO / 2, 'y', -T_FRENTE - 1, 4))
        f = f.cut(cq.Workplane("XY").add(cq.Solid.makeCone(3.3, TORN_PASO / 2, 1.5,
                                                            cq.Vector(x, -T_FRENTE - 0.001, z), cq.Vector(0, 1, 0))))
    return f


def tapa():
    t = caja_redondeada(RX0 + 0.2, RX1 - 0.2, Y_REBORDE, Y_REBORDE + TAPA_T, RZ0 + 0.2, RZ1 - 0.2, 1.5, 'y')
    for (z0, z1) in ((8.0, 14.0), (16.0, 22.0)):
        t = t.union(caja(OX0 + 0.2, OX0 + 1.4, YI1 - 1.6, Y_REBORDE + 0.01, z0, z1))
        t = t.union(caja(RX0, OX0 + 1.4, YI1 - 1.6, YI1 - 0.6, z0, z1))
    z0, z1 = GANCHO_Z
    t = t.union(caja(ALETA_X0, ALETA_X1, ALETA_Y0, Y_REBORDE + 0.01, z0 + 0.3, z1 - 0.3))
    t = t.union(prisma_xy([(ALETA_X1 - 0.01, ALETA_Y0), (ALETA_X1 + 0.8, ALETA_Y0 + 0.8),
                           (ALETA_X1 + 0.8, ALETA_Y0 + 1.1), (ALETA_X1 - 0.01, PESTANA_Y0 - 0.2)], z0 + 0.3, z1 - 0.3))
    return t


if __name__ == '__main__':
    import os
    from cadquery import exporters
    out = sys.argv[1] if len(sys.argv) > 1 else 'salida_gateway'
    os.makedirs(out, exist_ok=True)
    piezas = {'gateway_frente': frente(), 'gateway_cuerpo': cuerpo(), 'gateway_tapa_baterias': tapa()}
    for n, p in piezas.items():
        exporters.export(p, f'{out}/{n}.stl', tolerance=0.03, angularTolerance=0.15)
        exporters.export(p, f'{out}/{n}.step')
        bb = p.val().BoundingBox()
        print(f'{n}: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm  volumen {p.val().Volume()/1000:.1f} cm3  valido={p.val().isValid()}')
    print(f'caja exterior: {ANCHO:.1f} x {ALTO:.1f} x {PROF_CUERPO + T_FRENTE:.1f} mm')
