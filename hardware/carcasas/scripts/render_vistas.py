# Vistas previas de la carcasa (render simple con matplotlib, sin OpenGL).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
import cadquery as cq
import carcasa_sniffer as C

def subdividir(T, L=4.0):
    # parte en 4 los triángulos con lados mayores a L (mejora el orden de dibujo)
    for _ in range(8):
        e = np.max(np.linalg.norm(T[:, [1, 2, 0]] - T, axis=2), axis=1)
        g = e > L
        if not g.any(): break
        A, B, Cc = T[g, 0], T[g, 1], T[g, 2]
        ab, bc, ca = (A + B) / 2, (B + Cc) / 2, (Cc + A) / 2
        nuevos = np.concatenate([np.stack([A, ab, ca], 1), np.stack([ab, B, bc], 1),
                                 np.stack([ca, bc, Cc], 1), np.stack([ab, bc, ca], 1)])
        T = np.concatenate([T[~g], nuevos])
    return T

def malla(wp, tol=0.08):
    tris = []
    for s in wp.vals():
        v, t = s.tessellate(tol, 0.2)
        v = np.array([[p.x, p.y, p.z] for p in v])
        tris.append(v[np.array(t)])
    return subdividir(np.concatenate(tris))

def render(objs, archivo, az, el, titulo, tam=(9, 9), notas=None, lim=None):
    c = np.array([math.cos(math.radians(el)) * math.sin(math.radians(az)),
                  -math.cos(math.radians(el)) * math.cos(math.radians(az)),
                  math.sin(math.radians(el))])
    r = np.cross([0, 0, 1], c); r /= np.linalg.norm(r)
    u = np.cross(c, r)
    luz = c + np.array([0.35, -0.2, 0.6]); luz /= np.linalg.norm(luz)
    polys, cols, prof = [], [], []
    for tri, color, alpha in objs:
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        nn = np.linalg.norm(n, axis=1); ok = nn > 1e-9
        tri, n = tri[ok], n[ok] / nn[ok][:, None]
        vis = np.ones(len(n), bool)      # sin descarte de caras (la orientacion de la teselacion no es confiable)
        tri, n = tri[vis], n[vis]
        k = 0.38 + 0.62 * np.clip(np.abs(n @ luz), 0, 1)
        base = np.array(matplotlib.colors.to_rgb(color))
        rgb = np.clip(base[None, :] * k[:, None] + 0.04, 0, 1)
        p2 = np.stack([tri @ r, tri @ u], axis=-1)
        polys.append(p2); prof.append((tri @ c).mean(axis=1))
        cols.append(np.concatenate([rgb, np.full((len(rgb), 1), alpha)], axis=1))
    P = np.concatenate(polys); Cc = np.concatenate(cols); D = np.concatenate(prof)
    o = np.argsort(D)
    fig, ax = plt.subplots(figsize=tam, dpi=130)
    pc = PolyCollection(P[o], facecolors=Cc[o], edgecolors=Cc[o], linewidths=0.15)
    ax.add_collection(pc)
    allp = P.reshape(-1, 2)
    if lim is None:
        lo, hi = allp.min(0), allp.max(0)
    else:
        lo, hi = np.array(lim[0]), np.array(lim[1])
    pad = 0.04 * (hi - lo).max()
    ax.set_xlim(lo[0] - pad, hi[0] + pad); ax.set_ylim(lo[1] - pad, hi[1] + pad)
    ax.set_aspect('equal'); ax.axis('off')
    ax.set_title(titulo, fontsize=12, loc='left')
    if notas:
        for (xyz, txt) in notas:
            q = np.array(xyz); ax.annotate(txt, (q @ r, q @ u), fontsize=8.5, color='#b00020',
                                          xytext=(8, 8), textcoords='offset points',
                                          arrowprops=dict(arrowstyle='-', color='#b00020', lw=0.7),
                                          bbox=dict(boxstyle='round,pad=0.2', fc='white', ec='#b00020', lw=0.5, alpha=0.9))
    fig.savefig(archivo, bbox_inches='tight', facecolor='white')
    plt.close(fig)

if __name__ == '__main__':
    out = sys.argv[1]
    fr, cu, ta = C.frente(), C.cuerpo(), C.tapa()
    import verificar_envolventes as E
    comps = E.envolventes()
    GRIS, CREMA, AZUL = '#9aa0a6', '#e9e4d6', '#5b8bd0'
    mfr, mcu, mta = malla(fr), malla(cu), malla(ta)

    # 1. cuerpo visto desde adelante (abierto) con los componentes
    objs = [(mcu, CREMA, 1.0)] + [(malla(g), col, 1.0) for (n, g, col) in comps]
    render(objs, f'{out}/v1_interior_con_componentes.png', 25, 22,
           'Cuerpo abierto con los componentes (sin el frente)',
           notas=[((C.SW_XC, C.SW_YC, C.ALTO), 'Interruptor'),
                  ((C.ANCHO, C.PCB_Y - 5, C.pcb(0, 70.1)[1]), 'USB del cargador (TP4056)'),
                  ((60, 5, C.PI_Z_COMP - 2), 'Raspberry Pi (boca abajo)'),
                  ((C.ANCHO / 2, 10, 15), 'XL6009'),
                  ((C.PARL_XC, 5, C.PARL_ZC), 'Parlante')])
    # 2. cuerpo solo, desde adelante
    render([(mcu, CREMA, 1.0)], f'{out}/v2_cuerpo_adelante.png', 25, 22, 'Cuerpo (pieza 2), visto desde adelante')
    # 3. cuerpo + tapa, desde atrás
    render([(mcu, CREMA, 1.0), (mta, AZUL, 1.0)], f'{out}/v3_cuerpo_atras_con_tapa.png', 155, 20,
           'Cuerpo y tapa de la batería, vistos desde atrás')
    # 4. cuerpo sin tapa desde atrás, con portapilas
    base = malla(cu.cut(C.caja(-1, 101, -5, 50, 36, 170)))
    render([(base, CREMA, 1.0)], f'{out}/v4_compartimiento_bateria.png', 150, 40,
           'Compartimiento de la batería sin tapa (parte baja del cuerpo, vista desde atrás)',
           notas=[((C.KX1 - 0.5, 37.4, 15), 'Pestaña del gancho'), ((C.OX0 - 1.5, 42.2, 15), 'Reborde (las lengüetas van debajo)'),
                  ((C.RX1 + 1.5, 44.5, 15), 'Muesca para abrir')])
    # 5. frente por fuera
    render([(mfr, CREMA, 1.0)], f'{out}/v5_frente_exterior.png', 15, 12, 'Frente (pieza 1), por fuera',
           notas=[((C.LED_XC, -2.5, C.LED_ZC), 'LED RGB'),
                  ((C.pi_xy(C.PI_USB_DATOS_X, 0)[0], -2.5, C.PI_Z_COMP - 1.3), 'USB de la Pi (programar)'),
                  ((50, -2.5, C.LCD_ZC), 'LCD 16×2'),
                  ((C.PARL_XC, -2.5, C.PARL_ZC), 'Parlante')])
    # 6. frente por dentro
    render([(mfr, CREMA, 1.0)], f'{out}/v6_frente_interior.png', 200, 25, 'Frente, por dentro (postes de la LCD y aro del parlante)')
    # 7. tapa sola
    render([(mta, AZUL, 1.0)], f'{out}/v7_tapa.png', -30, 35, 'Tapa de la batería (pieza 3), cara interna: lengüetas (izq.) y aleta con gancho (der.)')
    # 8. explotado
    def mover(m, dy):
        m = m.copy(); m[:, :, 1] += dy; return m
    objs = [(mover(mfr, -70), CREMA, 1.0), (mcu, CREMA, 1.0), (mover(mta, 45), AZUL, 1.0)]
    objs += [(malla(g), col, 1.0) for (n, g, col) in comps if not n.startswith('Dupont')]
    render(objs, f'{out}/v8_explotado.png', 40, 18, 'Ensamble explotado: frente, cuerpo con componentes y tapa', tam=(11, 9))
    # 9. corte lateral del compartimiento (para ver lengüetas y gancho)
    corte = caja = C.caja(-1, 101, -5, 50, 14.5, 166)
    cu_c = cu.cut(C.caja(-1, 101, -5, 50, 15.0, 170)); ta_c = ta.cut(C.caja(-1, 101, -5, 50, 15.0, 170))
    render([(malla(cu_c, 0.03), CREMA, 1.0), (malla(ta_c, 0.03), AZUL, 1.0)], f'{out}/v9_corte_tapa.png', 0, 89,
           'Corte a z = 15 mm, visto desde arriba: lengüetas (izq.) y gancho (der.) de la tapa', tam=(11, 5))
