# Verifica la carcasa del sniffer: choques entre piezas y con los componentes (envolventes).
import os, sys, math, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cadquery as cq
import carcasa_sniffer as C

caja, cil = C.caja, C.cil

def vol(a, b):
    try:
        i = a.intersect(b)
        v = i.val().Volume() if i.vals() else 0.0
        return v
    except Exception as e:
        return float('nan')

fr, cu, ta = C.frente(), C.cuerpo(), C.tapa()

# --- envolventes de componentes
comp = {}
def pcb_L(y0, y1):
    b = caja(C.PCB_X0, C.PCB_X0 + C.PCB_W, y0, y1, C.PCB_Z0, C.PCB_Z0 + C.PCB_H)
    return b.cut(caja(C.PCB_X0 - 1, C.PCB_X0 + C.PCB_RECORTE[0], y0 - 1, y1 + 1, C.PCB_Z0 - 1, C.PCB_Z0 + C.PCB_RECORTE[1]))
comp['PCB placa'] = pcb_L(C.PCB_Y, C.PCB_Y + C.PCB_T)
comp['PCB componentes (15 mm)'] = pcb_L(C.PCB_Y - 15, C.PCB_Y)
comp['PCB soldaduras (2 mm)'] = pcb_L(C.PCB_Y + C.PCB_T, C.PCB_Y + C.PCB_T + 2)
for n, xl in (('U5', 47.498), ('U6', 62.738)):
    x, z0 = C.pcb(xl, 17.2); _, z1 = C.pcb(xl, 48.1)
    comp[f'Dupont en {n} (27 mm)'] = caja(x - 2, x + 2, C.PCB_Y - 27, C.PCB_Y, z0, z1)
comp['Parlante Ø40 x 20'] = cil((C.PARL_XC, C.PARL_ZC), C.PARL_D / 2, 'y', 0.3, 20)
bw, bh, bz = C.LCD_BISEL
comp['LCD marco'] = caja(50 - bw / 2, 50 + bw / 2, C.LCD_Y_FRENTE + 0.02, C.LCD_Y_PCB, C.LCD_ZC - bh / 2, C.LCD_ZC + bh / 2)
comp['LCD placa + chips'] = caja(C.LCD_X0, C.LCD_X0 + C.LCD_W, C.LCD_Y_PCB, C.LCD_Y_PCB + 5.5, C.LCD_Z0, C.LCD_Z0 + C.LCD_H)
comp['LCD Dupont (arriba izq.)'] = caja(C.LCD_X0 + 6, C.LCD_X0 + 48, C.LCD_Y_PCB + 5.5, C.LCD_Y_PCB + 30, C.LCD_Z0 + C.LCD_H - 5, C.LCD_Z0 + C.LCD_H)
px1, py0 = C.pi_xy(0, 0); px0, py1 = C.pi_xy(65, 30)
comp['Pi placa'] = caja(px0, px1, py0, py1, C.PI_Z_COMP, C.PI_Z_PCB_SUP)
comp['Pi componentes (3,2)'] = caja(px0, px1, py0, py1, C.PI_Z_COMP - 3.2, C.PI_Z_COMP)
gx1, _ = C.pi_xy(7.1, 0); gx0, _ = C.pi_xy(57.9, 0)
comp['Pi Dupont GPIO'] = caja(gx0, gx1, py1 - 6, py1, C.PI_Z_COMP - 28, C.PI_Z_COMP - 3.2)
comp['microSD de la Pi'] = caja(px1, px1 + 2, py0 + 10, py0 + 22, C.PI_Z_COMP - 1.5, C.PI_Z_COMP)
comp['Interruptor'] = caja(C.SW_XC - 6, C.SW_XC + 6, C.SW_YC - 8, C.SW_YC + 8, C.ZI1 - 18, C.ZI1)
comp['LED RGB'] = cil((C.LED_XC, C.LED_ZC), 2.9, 'y', 0.02, 9)
comp['XL6009 placa'] = caja(C.XL_X0, C.XL_X0 + C.XL_L, C.XL_Y, C.XL_Y + C.XL_T, C.XL_Z0, C.XL_Z0 + C.XL_A)
comp['XL6009 componentes (12,4)'] = caja(C.XL_X0 + 1.5, C.XL_X0 + C.XL_L - 1.5, C.XL_Y - 12.4, C.XL_Y, C.XL_Z0 + 1.5, C.XL_Z0 + C.XL_A - 1.5)
comp['Portapilas 79x21x22'] = caja(C.PORTA_X0 + 0.3, C.PORTA_X1 - 0.3, C.TABIQUE_Y1, C.TABIQUE_Y1 + C.PORTA_P, C.COMP_Z0 + 0.5, C.COMP_Z1 - 0.5)

# contactos que son a propósito (apoyo de una pieza en la carcasa)
esperado = {('frente', 'LCD placa + chips'): 'los postes sostienen la LCD',
            ('cuerpo', 'PCB soldaduras (2 mm)'): 'postes y apoyos de la PCB (se revisan aparte contra los pads)',
            ('cuerpo', 'Pi placa'): 'postes de la Pi'}

print('== Choques carcasa / componentes (mm3)')
mal = 0
for (pn, p) in (('frente', fr), ('cuerpo', cu), ('tapa', ta)):
    for cn, cg in comp.items():
        v = vol(p, cg)
        if v > 0.01:
            nota = esperado.get((pn, cn))
            print(f'  {"ok " if nota else "XX "} {pn:7s} vs {cn:28s} {v:9.2f}  {nota or ""}')
            if not nota: mal += 1
print('== Choques entre componentes')
for (a, ga), (b, gb) in itertools.combinations(comp.items(), 2):
    v = vol(ga, gb)
    if v > 0.01:
        print(f'  ?? {a} vs {b}: {v:.2f}')
print('== Choques entre piezas de la carcasa (armada)')
for (a, ga), (b, gb) in (( ('frente', fr), ('cuerpo', cu) ), ( ('tapa', ta), ('cuerpo', cu) ), ( ('tapa', ta), ('frente', fr) )):
    v = vol(ga, gb)
    print(f'  {"ok " if v < 0.01 else "XX "} {a} vs {b}: {v:.3f}')
    if v >= 0.01: mal += 1

# --- apoyos de la PCB contra los pads (agujeros del Gerber del 5/12)
import zipfile
def leer_drl(texto):
    # agujeros (x, y, diámetro) de un archivo Excellon de EasyEDA
    tools, cur, hits = {}, None, []
    for ln in texto.splitlines():
        ln = ln.strip()
        m = re.match(r'^T(\d+)C([\d.]+)$', ln)
        if m: tools[m.group(1)] = float(m.group(2)); continue
        m = re.match(r'^T(\d+)$', ln)
        if m: cur = m.group(1); continue
        m = re.match(r'^X(-?\d+)Y(-?\d+)', ln)
        if m and cur: hits.append((int(m.group(1)) / 1000.0, int(m.group(2)) / 1000.0, tools[cur]))
    return hits
import re
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
with zipfile.ZipFile(os.path.join(RAIZ, 'pcb_sniffer', 'gerber_sniffer_2026-12-05.zip')) as z:
    drl = z.read('Drill_PTH_Through.DRL').decode()
x0g, y0g = -78.359, 15.614   # esquina inferior izquierda de la PCB en el Gerber
huecos = [(x - x0g, y - y0g, d) for (x, y, d) in leer_drl(drl)]
print('== Distancia de postes/apoyos al pad más cercano (pad ≈ Ø2)')
for (xl, yl), r in [(p, 3.25) for p in C.PCB_AGUJEROS] + [(p, 1.75) for p in C.PCB_APOYOS]:
    dmin = min(math.hypot(xl - hx, yl - hy) - hd / 2 - 0.5 for (hx, hy, hd) in huecos if math.hypot(xl - hx, yl - hy) > 0.5)
    libre = dmin - r
    print(f'  {"ok " if libre > 0.3 else "XX "} ({xl:5.1f}, {yl:5.1f}) r={r}: espacio libre hasta el pad {libre:.2f} mm')

# --- espesores y holguras clave
print('== Datos clave')
print(f'  caja exterior: {C.ANCHO} x {C.ALTO} x {C.PROF_CUERPO + C.T_FRENTE} mm')
print(f'  espacio frente->PCB (componentes + Dupont): {C.PCB_Y:.1f} mm')
print(f'  holgura PCB->pared: izq {C.PCB_X0 - C.XI0:.2f}  der {C.XI1 - C.PCB_X0 - C.PCB_W:.2f}  abajo {C.PCB_Z0 - (C.COMP_Z1 + C.REPISA_T):.2f}  arriba hasta LCD {C.LCD_Z0 - C.PCB_Z0 - C.PCB_H:.2f}')
print(f'  compartimiento: {C.KX1 - C.KX0:.1f} (con socavado) x {C.COMP_Z1 - C.COMP_Z0:.1f} x {C.YI1 - C.TABIQUE_Y1:.1f}+{C.REBORDE_T}; portapilas {C.PORTA_L}x{C.PORTA_A}x{C.PORTA_P}')
print(f'  material bajo el rebaje de la tapa (abajo): {C.RZ0:.2f} mm; a los lados: {C.RX0:.2f} / {C.ANCHO - C.RX1:.2f} mm')
print(f'  USB cargador: de la cara del conector (X≈{C.pcb(77.4,0)[0]:.1f}) a la cara exterior: {C.ANCHO - C.pcb(77.4,0)[0]:.1f} mm')
print('RESULTADO:', 'sin choques inesperados' if mal == 0 else f'{mal} choques a revisar')
