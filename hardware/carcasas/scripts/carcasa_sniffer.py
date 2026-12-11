# CROWDIA · Carcasa del nodo sniffer (v2: encaje de la LCD desde adentro)
# Modelo paramétrico en CadQuery. Genera tres piezas para imprimir en 3D:
#   1. frente        tapa frontal (ventana de la LCD, rejilla del parlante, LED RGB, USB de la Pi)
#   2. cuerpo        caja trasera (PCB, Pi, interruptor, USB del cargador, compartimiento de la batería, XL6009)
#   3. tapa_baterias tapa del compartimiento de la batería (encaja a presión, va aparte)
#
# Sistema de coordenadas (mm), visto desde el frente:
#   X: de izquierda a derecha (0 a 100)
#   Z: de abajo hacia arriba (0 a 165)
#   Y: profundidad, del frente hacia atrás. Y = 0 es el borde abierto del cuerpo y la cara interna del frente.
#      El frente ocupa Y de -2.5 a 0 y el cuerpo de 0 a 44.5.
#
# Uso:  python3 carcasa_sniffer.py <carpeta_salida>
import sys
import math
import cadquery as cq

# ---------------------------------------------------------------- parámetros generales
PARED = 2.5            # espesor de paredes
ANCHO = 100.0          # X exterior
ALTO = 165.0           # Z exterior
PROF_CUERPO = 44.5     # Y del cuerpo (sin el frente)
T_FRENTE = 2.5         # espesor del frente
R_ESQ = 4.0            # radio de las esquinas exteriores
HOLG = 0.25            # holgura de encaje entre piezas impresas

XI0, XI1 = PARED, ANCHO - PARED              # interior en X: 2.5 .. 97.5
ZI0, ZI1 = PARED, ALTO - PARED               # interior en Z: 2.5 .. 162.5
PARED_TRAS = 3.0       # pared trasera más gruesa: deja un reborde de 1,4 mm para la tapa
YI1 = PROF_CUERPO - PARED_TRAS               # cara interna de la pared trasera: 41.5

# ---------------------------------------------------------------- PCB del sniffer (Gerber del 5/12)
PCB_X0 = XI0 + 3.0     # borde izquierdo de la PCB (3 mm de holgura a la pared)
PCB_Z0 = 30.6          # borde inferior de la PCB
PCB_Y = 30.0           # cara de componentes (mira al frente); deja 30 mm para componentes (15) y cables Dupont
PCB_T = 1.6
PCB_W, PCB_H = 88.646, 82.049
PCB_RECORTE = (40.132, 50.299)                 # esquina inferior izquierda sin placa
PCB_AGUJEROS = [(42.418, 2.293), (86.487, 2.420)]   # Ø3,2 (M3)
PCB_APOYOS = [(2.2, 80.0), (44.0, 81.0), (86.5, 80.5)]  # puntos sin pads donde la placa se apoya atrás

def pcb(xl, yl):
    """Coordenadas locales de la PCB (origen abajo a la izquierda) -> globales X, Z."""
    return PCB_X0 + xl, PCB_Z0 + yl

# ---------------------------------------------------------------- compartimiento de la batería
PORTA_L, PORTA_A, PORTA_P = 79.0, 21.0, 22.0   # portapilas: largo (X), ancho (Z), alto (Y)
COMP_Z0 = 4.0                                   # piso del compartimiento
COMP_Z1 = COMP_Z0 + PORTA_A + 1.0               # 26.0
REPISA_T = 1.6                                  # repisa encima del compartimiento
TABIQUE_T = 1.6                                 # pared frontal del compartimiento
TAPA_T = 1.6                                    # espesor de la tapa
REBORDE_T = PARED_TRAS - TAPA_T                 # 1.4: reborde donde se apoya la tapa
Y_REBORDE = YI1 + REBORDE_T                     # 42.9: cara interna de la tapa
TABIQUE_Y1 = Y_REBORDE - 0.5 - PORTA_P          # 20.4: cara donde se apoya el portapilas
TABIQUE_Y0 = TABIQUE_Y1 - TABIQUE_T             # 18.8
ZONA_LENGUETA = 2.0                             # espacio para las lengüetas de la tapa (lado izquierdo)
ZONA_GANCHO = 3.0                               # espacio para el gancho de la tapa (lado derecho)
SOCAVADO = 3.0                                  # hueco bajo el reborde izquierdo para las lengüetas
PORTA_L_H = PORTA_L + 0.6
ABERT_L = ZONA_LENGUETA + PORTA_L_H + ZONA_GANCHO      # largo de la abertura trasera: 84.6
CAV_L = ABERT_L + SOCAVADO                              # largo de la cavidad: 87.6
KX0 = ANCHO / 2 - CAV_L / 2                             # 6.2
KX1 = KX0 + CAV_L                                       # 93.8
OX0, OX1 = KX0 + SOCAVADO, KX1                          # abertura: 9.2 .. 93.8
REB = 2.5                                               # ancho del reborde alrededor de la abertura
RX0, RX1 = OX0 - REB, OX1 + REB                         # rebaje de la tapa en X: 6.7 .. 96.3
RZ0, RZ1 = COMP_Z0 - REB, COMP_Z1 + REB                 # rebaje de la tapa en Z: 1.5 .. 28.5
PORTA_X0 = OX0 + ZONA_LENGUETA                          # 11.2
PORTA_X1 = PORTA_X0 + PORTA_L_H                         # 90.8

# gancho de la tapa (lado derecho) y pestaña fija del cuerpo donde engancha
GANCHO_Z = (10.0, 20.0)
ALETA_T = 1.2
ALETA_X1 = OX1 - 1.2                 # cara exterior de la aleta flexible: 92.6
ALETA_X0 = ALETA_X1 - ALETA_T        # 91.4
ALETA_Y0 = Y_REBORDE - 8.0           # punta de la aleta: 34.9
PESTANA_Y0 = 36.7                    # cara de bloqueo de la pestaña del cuerpo

# ---------------------------------------------------------------- XL6009 (va adelante del compartimiento)
XL_L, XL_A, XL_T = 43.0, 21.0, 1.6
XL_X0 = ANCHO / 2 - XL_L / 2         # 28.5
XL_Z0 = 4.5
XL_Y = 15.0                          # cara de componentes de la placa del XL6009 (mira al frente)

# ---------------------------------------------------------------- LCD 16x2
# Área visible: 64,5 x 16 mm (medida de la LCD del equipo). El resto es el estándar de las 1602 de
# 80 x 36 mm (agujeros Ø2,5 a 75 x 31 mm, marco metálico 71,2 x 25,2 mm): CONFIRMAR con calibrador.
LCD_W, LCD_H = 80.0, 36.0
LCD_X0 = ANCHO / 2 - LCD_W / 2       # 10
LCD_Z0 = PCB_Z0 + PCB_H + 3.0        # 115.65
LCD_ZC = LCD_Z0 + LCD_H / 2
LCD_AGUJ = (75.0, 31.0)              # separación de los agujeros de montaje (Ø2,5 -> tornillo M2)
LCD_VA = (64.5, 16.0)                # área visible (dato del equipo)
LCD_VENTANA = (LCD_VA[0] + 1.0, LCD_VA[1] + 1.0)   # 65,5 x 17: 0,5 mm de margen por lado
LCD_BISEL = (71.2, 25.2, 8.7)        # marco metálico: ancho, alto, altura sobre la placa (8,7-9,0 con luz LED)
ASIENTO_HOLG = 0.4                   # holgura del encaje alrededor del marco
ASIENTO_PROF = 1.2                   # cuánto se hunde el marco en la cara interna del frente
ASIENTO_BORDE = (1.6, 3.0)           # pared del encaje: espesor y altura
LCD_Y_FRENTE = -ASIENTO_PROF         # cara del marco metálico (dentro del frente)
LCD_Y_PCB = LCD_Y_FRENTE + LCD_BISEL[2]   # cara frontal de la placa de la LCD: 7.5

# ---------------------------------------------------------------- Raspberry Pi Zero 2 W (65 x 30)
PI_X1 = 79.5                         # extremo de la microSD (x = 0 de la Pi)
PI_Y0 = 2.0                          # borde de los conectores (mira al frente)
PI_STANDOFF = 3.5
PI_Z_PCB_SUP = ZI1 - PI_STANDOFF     # cara de soldadura (arriba): 159.0
PI_Z_COMP = PI_Z_PCB_SUP - 1.0       # cara de componentes (abajo): 158.0
PI_USB_DATOS_X = 41.4                # posición del micro-USB de datos en la Pi
def pi_xy(xp, yp):
    """Coordenadas de la Pi (x a lo largo, y hacia el GPIO) -> globales X, Y. La Pi va boca abajo bajo el techo."""
    return PI_X1 - xp, PI_Y0 + yp
PI_AGUJEROS = [(3.5, 3.5), (61.5, 3.5), (3.5, 26.5), (61.5, 26.5)]

# ---------------------------------------------------------------- parlante (medida típica, CONFIRMAR)
PARL_D = 40.0
PARL_XC, PARL_ZC = pcb(PCB_RECORTE[0] / 2, PCB_RECORTE[1] / 2)   # centrado en el recorte de la PCB

# ---------------------------------------------------------------- otros
LED_D = 5.1                          # LED RGB de 5 mm
LED_XC, LED_ZC = 93.0, 145.0
SW_W, SW_L, SW_H = 12.0, 16.0, 20.0  # interruptor: ancho (X), largo (Y), alto
SW_XC, SW_YC = 88.5, 30.0
TORN_PILOTO = 2.6                    # agujero guía para tornillo M3 autorroscante
TORN_PASO = 3.4
ESQ = 7.0                            # lado de los postes de las esquinas
TORN_C = [(XI0 + ESQ / 2, ZI0 + ESQ / 2), (XI1 - ESQ / 2, ZI0 + ESQ / 2),
          (XI0 + ESQ / 2, ZI1 - ESQ / 2), (XI1 - ESQ / 2, ZI1 - ESQ / 2)]


# ================================================================= ayudas
def caja(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))

def cil(c, r, eje, a0, a1):
    """Cilindro de radio r. eje = 'x', 'y' o 'z'; c = las otras dos coordenadas; de a0 a a1 sobre el eje."""
    if eje == 'y':
        p, d = cq.Vector(c[0], a0, c[1]), cq.Vector(0, 1, 0)
    elif eje == 'x':
        p, d = cq.Vector(a0, c[0], c[1]), cq.Vector(1, 0, 0)
    else:
        p, d = cq.Vector(c[0], c[1], a0), cq.Vector(0, 0, 1)
    return cq.Workplane("XY").add(cq.Solid.makeCylinder(r, a1 - a0, p, d))

def caja_redondeada(x0, x1, y0, y1, z0, z1, r, eje):
    b = caja(x0, x1, y0, y1, z0, z1)
    return b.edges("|" + eje.upper()).fillet(r)

def prisma_xy(pts, z0, z1):
    """Perfil en el plano X-Y extruido en Z."""
    return cq.Workplane("XY").polyline(pts).close().extrude(z1 - z0).translate((0, 0, z0))

def prisma_xz(pts, y0, y1):
    """Perfil en el plano X-Z extruido en Y (de y0 a y1)."""
    w = cq.Workplane("XZ").polyline(pts).close().extrude(-(y1 - y0))
    return w.translate((0, y0, 0))


# ================================================================= 2. CUERPO
def cuerpo():
    c = caja_redondeada(0, ANCHO, 0, PROF_CUERPO, 0, ALTO, R_ESQ, 'y')
    c = c.cut(caja_redondeada(XI0, XI1, -1, YI1, ZI0, ZI1, 1.5, 'y'))

    # --- postes de las esquinas para los tornillos del frente
    abajo_y1 = TABIQUE_Y0
    for (x, z) in TORN_C[:2]:
        c = c.union(caja(x - ESQ / 2, x + ESQ / 2, 0, abajo_y1, z - ESQ / 2, z + ESQ / 2))
    # arriba: 14 mm y luego una rampa de 45° hacia la pared lateral (se imprime sin soporte)
    zt0, zt1 = ZI1 - ESQ, ZI1
    c = c.union(prisma_xy([(XI0, 0), (XI0 + ESQ, 0), (XI0 + ESQ, 14), (XI0, 21)], zt0, zt1))
    c = c.union(prisma_xy([(XI1 - ESQ, 0), (XI1, 0), (XI1, 21), (XI1 - ESQ, 14)], zt0, zt1))
    for (x, z) in TORN_C:
        c = c.cut(cil((x, z), TORN_PILOTO / 2, 'y', -1, 14))

    # --- compartimiento de la batería (abajo, atrás)
    c = c.union(caja(XI0, XI1, TABIQUE_Y0, YI1, ZI0, COMP_Z1 + REPISA_T))      # bloque
    c = c.cut(caja(KX0, KX1, TABIQUE_Y1, YI1 + 0.01, COMP_Z0, COMP_Z1))      # cavidad (con socavado a la izquierda)
    c = c.cut(caja(OX0, OX1, YI1 - 0.01, Y_REBORDE + 0.01, COMP_Z0, COMP_Z1))  # abertura en el reborde
    c = c.cut(caja_redondeada(RX0, RX1, Y_REBORDE, PROF_CUERPO + 1, RZ0, RZ1, 1.7, 'y'))  # rebaje de la tapa
    c = c.cut(caja(RX1 - 0.5, RX1 + 2.7, PROF_CUERPO - 1.2, PROF_CUERPO + 1, 10, 20))   # muesca para la uña
    # topes del portapilas sobre el tabique
    for (x0, x1) in ((PORTA_X0 - 1.0, PORTA_X0 - 0.2), (PORTA_X1 + 0.2, PORTA_X1 + 1.0)):
        c = c.union(caja(x0, x1, TABIQUE_Y1, TABIQUE_Y1 + 5, COMP_Z0, COMP_Z1))
    # pestaña donde engancha la aleta de la tapa (con rampa de 45° del lado de la tapa)
    c = c.union(prisma_xy([(KX1 + 0.01, PESTANA_Y0), (KX1 - 1.0, PESTANA_Y0),
                           (KX1 - 1.0, PESTANA_Y0 + 0.4), (KX1 + 0.01, PESTANA_Y0 + 1.4)], GANCHO_Z[0], GANCHO_Z[1]))
    # pasos de cables del compartimiento al resto de la caja
    for (x0, x1) in ((13.0, 21.0), (79.0, 87.0)):
        c = c.cut(caja_redondeada(x0, x1, TABIQUE_Y0 - 1, TABIQUE_Y1 + 1, 17.0, 24.0, 1.5, 'y'))

    # --- base del XL6009: ranura para el borde de abajo, topes en los extremos y apoyos atrás
    c = c.union(caja(XL_X0 - 0.5, XL_X0 + XL_L + 0.5, XL_Y - 1.4, TABIQUE_Y0, ZI0, XL_Z0 + 1.5))
    c = c.cut(caja(XL_X0 - 0.5, XL_X0 + XL_L + 0.5, XL_Y - 0.4, XL_Y + XL_T + 0.4, XL_Z0 - 0.5, XL_Z0 + 2))
    for (x0, x1) in ((XL_X0 - 1.7, XL_X0 - 0.5), (XL_X0 + XL_L + 0.5, XL_X0 + XL_L + 1.7)):
        c = c.union(caja(x0, x1, XL_Y - 0.4, TABIQUE_Y0, ZI0, XL_Z0 + 9))
    for x in (XL_X0 + 9.5, XL_X0 + XL_L - 9.5):
        c = c.union(cil((x, XL_Z0 + XL_A - 3), 1.6, 'y', XL_Y + XL_T, TABIQUE_Y0 + 0.01))

    # --- PCB: postes con tornillo y apoyos
    for (xl, yl) in PCB_AGUJEROS:
        x, z = pcb(xl, yl)
        c = c.union(cil((x, z), 3.25, 'y', PCB_Y + PCB_T, YI1 + 0.01))
        c = c.cut(cil((x, z), TORN_PILOTO / 2, 'y', PCB_Y, PCB_Y + PCB_T + 9))
    for (xl, yl) in PCB_APOYOS:
        x, z = pcb(xl, yl)
        c = c.union(cil((x, z), 1.75, 'y', PCB_Y + PCB_T, YI1 + 0.01))

    # --- Raspberry Pi: postes colgando del techo
    for (xp, yp) in PI_AGUJEROS:
        x, y = pi_xy(xp, yp)
        c = c.union(cil((x, y), 2.75, 'z', PI_Z_PCB_SUP, ZI1 + 0.01))
        c = c.cut(cil((x, y), 1.05, 'z', PI_Z_PCB_SUP - 0.01, PI_Z_PCB_SUP + 3.2))

    # --- interruptor en el techo
    c = c.cut(caja(SW_XC - SW_W / 2 - 0.1, SW_XC + SW_W / 2 + 0.1, SW_YC - SW_L / 2 - 0.1, SW_YC + SW_L / 2 + 0.1,
                   ZI1 - 1, ALTO + 1))

    # --- USB del cargador (TP4056) en la pared derecha
    zc = pcb(0, 70.1)[1]
    c = c.cut(caja_redondeada(XI1 - 1, ANCHO + 1, PCB_Y - 9.5, PCB_Y, zc - 6.5, zc + 6.5, 2.0, 'x'))

    # --- ventilación en las paredes laterales (zona de la LCD y la Pi)
    for z in (122, 127, 132, 137, 142, 147):
        for (x0, x1) in ((-1, XI0 + 1), (XI1 - 1, ANCHO + 1)):
            c = c.cut(caja_redondeada(x0, x1, 8, 24, z - 0.9, z + 0.9, 0.85, 'x'))
    return c


# ================================================================= 1. FRENTE
def frente():
    f = caja_redondeada(0, ANCHO, -T_FRENTE, 0, 0, ALTO, R_ESQ, 'y')

    # pestañas de centrado que entran en el cuerpo
    e0, e1 = HOLG, HOLG + 1.2
    f = f.union(caja(XI0 + e0, XI0 + e1, 0, 3, ZI0 + 9, ZI1 - 9))
    f = f.union(caja(XI1 - e1, XI1 - e0, 0, 3, ZI0 + 9, ZI1 - 9))
    f = f.union(caja(XI0 + 9, XI1 - 9, 0, 3, ZI0 + e0, ZI0 + e1))

    # ventana de la LCD (con chaflán por fuera)
    vw, vh = LCD_VENTANA
    f = f.cut(caja_redondeada(ANCHO / 2 - vw / 2, ANCHO / 2 + vw / 2, -T_FRENTE - 1, 1, LCD_ZC - vh / 2, LCD_ZC + vh / 2, 1.0, 'y'))
    f = f.faces("<Y").edges(cq.selectors.BoxSelector((ANCHO / 2 - vw / 2 - 1, -T_FRENTE - 0.1, LCD_ZC - vh / 2 - 1),
                                                     (ANCHO / 2 + vw / 2 + 1, -T_FRENTE + 0.1, LCD_ZC + vh / 2 + 1))).chamfer(0.8)

    # encaje de la LCD desde adentro: el marco metálico se hunde 1,2 mm en el frente y queda
    # rodeado por una pared de 3 mm; la placa de la LCD se apoya en 4 postes
    bw, bh, bz = LCD_BISEL
    aw, ah = bw + 2 * ASIENTO_HOLG, bh + 2 * ASIENTO_HOLG          # hueco del encaje: 72,0 x 26,0
    ew, eh = ASIENTO_BORDE
    f = f.union(caja(ANCHO / 2 - aw / 2 - ew, ANCHO / 2 + aw / 2 + ew, 0, eh, LCD_ZC - ah / 2 - ew, LCD_ZC + ah / 2 + ew))
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = ANCHO / 2 + sx * LCD_AGUJ[0] / 2, LCD_ZC + sz * LCD_AGUJ[1] / 2
            f = f.union(cil((x, z), 3.0, 'y', 0, LCD_Y_PCB))
    f = f.cut(caja(ANCHO / 2 - aw / 2, ANCHO / 2 + aw / 2, LCD_Y_FRENTE, LCD_Y_PCB + 1, LCD_ZC - ah / 2, LCD_ZC + ah / 2))
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = ANCHO / 2 + sx * LCD_AGUJ[0] / 2, LCD_ZC + sz * LCD_AGUJ[1] / 2
            # tornillo M2 pasante desde el frente (avellanado) con tuerca detrás de la LCD:
            # el marco queda a ~1,9 mm del agujero, así que el poste no alcanza para roscar
            f = f.cut(cil((x, z), 1.15, 'y', -T_FRENTE - 1, LCD_Y_PCB + 0.1))
            f = f.cut(cq.Workplane("XY").add(cq.Solid.makeCone(2.2, 1.15, 1.05, cq.Vector(x, -T_FRENTE - 0.001, z), cq.Vector(0, 1, 0))))

    # LED RGB de 5 mm
    f = f.cut(cil((LED_XC, LED_ZC), LED_D / 2, 'y', -T_FRENTE - 1, 1))

    # rejilla del parlante y aro para centrarlo
    paso = 4.0
    for i in range(-5, 6):
        for j in range(-5, 6):
            x = PARL_XC + i * paso + (paso / 2 if j % 2 else 0)
            z = PARL_ZC + j * paso * math.sqrt(3) / 2
            if math.hypot(x - PARL_XC, z - PARL_ZC) <= 17.0:
                f = f.cut(cil((x, z), 1.25, 'y', -T_FRENTE - 1, 1))
    aro = cil((PARL_XC, PARL_ZC), PARL_D / 2 + 0.3 + 1.0, 'y', 0, 3).cut(cil((PARL_XC, PARL_ZC), PARL_D / 2 + 0.3, 'y', -1, 4))
    f = f.union(aro)

    # USB de datos de la Raspberry Pi (para programar)
    x, _ = pi_xy(PI_USB_DATOS_X, 0)
    zc = PI_Z_COMP - 1.3
    f = f.cut(caja_redondeada(x - 5.75, x + 5.75, -T_FRENTE - 1, 1, zc - 4, zc + 4, 2.0, 'y'))

    # tornillos de las esquinas (avellanados)
    for (x, z) in TORN_C:
        f = f.cut(cil((x, z), TORN_PASO / 2, 'y', -T_FRENTE - 1, 4))
        f = f.cut(cq.Workplane("XY").add(cq.Solid.makeCone(3.3, TORN_PASO / 2, 1.5,
                                                            cq.Vector(x, -T_FRENTE - 0.001, z), cq.Vector(0, 1, 0))))
    return f


# ================================================================= 3. TAPA DE LA BATERÍA
def tapa():
    t = caja_redondeada(RX0 + 0.2, RX1 - 0.2, Y_REBORDE, Y_REBORDE + TAPA_T, RZ0 + 0.2, RZ1 - 0.2, 1.5, 'y')
    # lengüetas del lado izquierdo: bajan por la abertura y se meten bajo el reborde
    for (z0, z1) in ((8.0, 14.0), (16.0, 22.0)):
        t = t.union(caja(OX0 + 0.2, OX0 + 1.4, YI1 - 1.6, Y_REBORDE + 0.01, z0, z1))     # bajante
        t = t.union(caja(RX0 + 0.0, OX0 + 1.4, YI1 - 1.6, YI1 - 0.6, z0, z1))             # lengüeta (0,6 mm bajo el reborde)
    # aleta flexible con gancho del lado derecho
    z0, z1 = GANCHO_Z
    t = t.union(caja(ALETA_X0, ALETA_X1, ALETA_Y0, Y_REBORDE + 0.01, z0 + 0.3, z1 - 0.3))
    t = t.union(prisma_xy([(ALETA_X1 - 0.01, ALETA_Y0), (ALETA_X1 + 0.8, ALETA_Y0 + 0.8),
                           (ALETA_X1 + 0.8, ALETA_Y0 + 1.1), (ALETA_X1 - 0.01, PESTANA_Y0 - 0.2)], z0 + 0.3, z1 - 0.3))
    return t


if __name__ == '__main__':
    import os
    from cadquery import exporters
    out = sys.argv[1] if len(sys.argv) > 1 else 'salida'
    os.makedirs(out, exist_ok=True)
    piezas = {'sniffer_frente': frente(), 'sniffer_cuerpo': cuerpo(), 'sniffer_tapa_baterias': tapa()}
    for n, p in piezas.items():
        exporters.export(p, f'{out}/{n}.stl', tolerance=0.03, angularTolerance=0.15)
        exporters.export(p, f'{out}/{n}.step')
        bb = p.val().BoundingBox()
        print(f'{n}: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm  volumen {p.val().Volume()/1000:.1f} cm3  valido={p.val().isValid()}')
