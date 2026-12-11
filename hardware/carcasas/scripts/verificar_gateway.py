# Verifica la carcasa del gateway contra las envolventes de los componentes
import os, sys, itertools, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import carcasa_gateway as G
import carcasa_sniffer as S
caja, cil = S.caja, S.cil
fr, cu, ta = G.frente(), G.cuerpo(), G.tapa()
def vol(a, b):
    i = a.intersect(b); return i.val().Volume() if i.vals() else 0.0
def env():
    L = []
    def m(nombre, x0, y0, x1, y1, alto, col):   # módulo según la serigrafía (coordenadas locales de la PCB)
        a, b = G.pcb(x0, y0); c, d = G.pcb(x1, y1)
        L.append((nombre, caja(a, c, G.PCB_Y - alto, G.PCB_Y, b, d), col))
    L.append(('PCB', caja(G.PCB_X0, G.PCB_X0 + G.PCB_W, G.PCB_Y, G.PCB_Y + G.PCB_T, G.PCB_Z0, G.PCB_Z0 + G.PCB_H), '#2e7d32'))
    L.append(('PCB soldaduras', caja(G.PCB_X0 + 4, G.PCB_X0 + G.PCB_W - 4, G.PCB_Y + G.PCB_T, G.PCB_Y + G.PCB_T + 2, G.PCB_Z0 + 4, G.PCB_Z0 + G.PCB_H - 4), '#555555'))
    m('ESP32 DevKit (regleta + placa + módulo)', 3.40, 3.35, 34.02, 55.35, 7.3, '#37474f')
    m('TP4056', 38.94, 41.11, 66.93, 58.31, 9, '#1565c0')
    m('microSD', 45.38, 12.79, 67.08, 33.79, 12, '#6a1b9a')
    m('XL6009 (14 mm)', 69.50, 14.98, 90.58, 58.16, 14, '#1e88e5')
    m('Zona de jumpers sobre la PCB', 0, 0, 100, 60, 27 - 0.3, None)
    L.append(('LED RGB', cil((G.LED_XC, G.LED_ZC), 2.9, 'y', 0.02, 9), '#f9a825'))
    L.append(('Portapilas', caja(G.PORTA_X0 + 0.3, G.PORTA_X1 - 0.3, G.TABIQUE_Y1, G.TABIQUE_Y1 + G.PORTA_P, G.COMP_Z0 + 0.5, G.COMP_Z1 - 0.5), '#333333'))
    zu = G.PCB_Z0 + 3.35
    L.append(('Conector USB (recorrido)', caja(G.USB_X - 5.75, G.USB_X + 5.75, G.PCB_Y - 5.6 - 4, G.PCB_Y - 5.6 + 4, -5, zu), None))
    return L
if __name__ == '__main__':
    comps = env()
    esperado = {('cuerpo', 'PCB soldaduras'): 'apoyo de los postes'}
    mal = 0
    print('== Choques carcasa / componentes (mm3)')
    for pn, p in (('frente', fr), ('cuerpo', cu), ('tapa', ta)):
        for n, g, _ in comps:
            if n == 'Zona de jumpers sobre la PCB' and pn == 'frente':
                continue
            v = vol(p, g)
            if v > 0.01:
                nota = esperado.get((pn, n)); print(f'  {"ok " if nota else "XX "} {pn} vs {n}: {v:.2f} {nota or ""}'); mal += 0 if nota else 1
    print('== Piezas entre sí')
    for (a, ga), (b, gb) in ((('frente', fr), ('cuerpo', cu)), (('tapa', ta), ('cuerpo', cu))):
        v = vol(ga, gb); print(f'  {"ok " if v < 0.01 else "XX "} {a} vs {b}: {v:.3f}'); mal += v >= 0.01
    # la tapa del gateway es idéntica a la del sniffer (desplazada)
    ts = S.tapa(); bg, bs = ta.val().BoundingBox(), ts.val().BoundingBox()
    d = (bs.xmin - bg.xmin, bs.ymin - bg.ymin, bs.zmin - bg.zmin)
    dif = ts.cut(ta.translate(d)).val().Volume() + ta.translate(d).cut(ts).val().Volume()
    print(f'== Tapa del gateway = tapa del sniffer: diferencia de volumen {dif:.4f} mm3')
    # distancia de la antena (arriba del DevKit) al portapilas
    ax, az = G.pcb(18.7, 53.0)
    print(f'== Antena del ESP32 a ~({ax:.0f}, {az:.0f}); portapilas de x {G.PORTA_X0:.0f} a {G.PORTA_X1:.0f}, z hasta {G.COMP_Z1:.0f}: distancia mínima ≈ {math.hypot(max(0, G.PORTA_X0 - (ax + 15)), az - 4 - G.COMP_Z1):.0f} mm')
    print(f'== Recorrido del cable USB desde la cara de abajo hasta el conector: {G.PCB_Z0 + 3.35:.1f} mm')
    print(f'== Material: a la derecha del rebaje {G.ANCHO - G.RX1:.2f} mm; bajo el rebaje {G.RZ0:.2f} mm; pared del bloque junto al USB {G.KX0 - G.XB:.1f} mm')
    print('RESULTADO:', 'sin choques inesperados' if mal == 0 else f'{mal} a revisar')
