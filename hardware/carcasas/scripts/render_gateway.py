import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_vistas as R
import carcasa_gateway as G
import verificar_gateway as V
out = sys.argv[1]
fr, cu, ta = V.fr, V.cu, V.ta
CREMA, AZUL = '#e9e4d6', '#5b8bd0'
comps = [(n, g, c) for (n, g, c) in V.env() if c]
mfr, mcu, mta = R.malla(fr), R.malla(cu), R.malla(ta)
R.render([(mcu, CREMA, 1.0)] + [(R.malla(g), c, 1.0) for (n, g, c) in comps], f'{out}/g1_interior_con_componentes.png', 25, 22,
         'Gateway: cuerpo abierto con los componentes (sin el frente)', tam=(10, 8),
         notas=[((G.pcb(18.7, 53)[0], 20, G.pcb(18.7, 53)[1]), 'Antena del ESP32'),
                ((G.USB_X, 21, 0), 'USB del ESP32 (programar)'),
                (((G.PORTA_X0 + G.PORTA_X1) / 2, 12, 20), 'Portapilas (atrás)'),
                ((G.LED_XC, 2, G.LED_ZC), 'LED RGB')])
R.render([(mfr, CREMA, 1.0)], f'{out}/g2_frente_exterior.png', 15, 12, 'Gateway: frente (pieza 1), por fuera', tam=(10, 8))
R.render([(mcu, CREMA, 1.0), (mta, AZUL, 1.0)], f'{out}/g3_atras_con_tapa.png', 155, 20, 'Gateway: cuerpo y tapa de la batería, desde atrás', tam=(10, 8))
R.render([(mcu, CREMA, 1.0)], f'{out}/g4_abajo_usb.png', 20, -55, 'Gateway visto desde abajo: abertura del USB del ESP32', tam=(10, 8))
def mover(m, dy):
    m = m.copy(); m[:, :, 1] += dy; return m
R.render([(mover(mfr, -55), CREMA, 1.0), (mcu, CREMA, 1.0), (mover(mta, 40), AZUL, 1.0)] + [(R.malla(g), c, 1.0) for (n, g, c) in comps],
         f'{out}/g5_explotado.png', 40, 18, 'Gateway: ensamble explotado', tam=(11, 8))
