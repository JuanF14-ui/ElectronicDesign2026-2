# Envolventes de los componentes del sniffer (para las vistas previas)
import carcasa_sniffer as C
caja, cil = C.caja, C.cil
def envolventes():
    L = []
    def pcb_L(y0, y1):
        b = caja(C.PCB_X0, C.PCB_X0 + C.PCB_W, y0, y1, C.PCB_Z0, C.PCB_Z0 + C.PCB_H)
        return b.cut(caja(C.PCB_X0 - 1, C.PCB_X0 + C.PCB_RECORTE[0], y0 - 1, y1 + 1, C.PCB_Z0 - 1, C.PCB_Z0 + C.PCB_RECORTE[1]))
    L.append(('PCB', pcb_L(C.PCB_Y, C.PCB_Y + C.PCB_T), '#2e7d32'))
    # módulos de la PCB según la serigrafía (altura 12-15 mm)
    for (x0, y0, x1, y1, h, col) in ((2.20, 59.73, 27.74, 80.25, 10, '#c62828'), (30.74, 59.70, 45.98, 80.02, 11, '#6a1b9a'),
                                     (48.37, 61.52, 76.37, 78.71, 8, '#1565c0'), (50.63, 52.06, 60.63, 59.76, 10, '#00838f')):
        a, b = C.pcb(x0, y0); c, d = C.pcb(x1, y1)
        L.append(('modulo', caja(a, c, C.PCB_Y - h, C.PCB_Y, b, d), col))
    for xl in (47.498, 62.738):
        x, z0 = C.pcb(xl, 17.2); _, z1 = C.pcb(xl, 48.1)
        L.append(('regleta', caja(x - 1.27, x + 1.27, C.PCB_Y - 8.5, C.PCB_Y, z0, z1), '#212121'))
        L.append(('Dupont', caja(x - 1.27, x + 1.27, C.PCB_Y - 22.5, C.PCB_Y - 8.5, z0, z1), '#455a64'))
    L.append(('Parlante', cil((C.PARL_XC, C.PARL_ZC), C.PARL_D / 2, 'y', 0.3, 18), '#424242'))
    bw, bh, bz = C.LCD_BISEL
    L.append(('LCD', caja(C.LCD_X0, C.LCD_X0 + C.LCD_W, C.LCD_Y_PCB, C.LCD_Y_PCB + 1.6, C.LCD_Z0, C.LCD_Z0 + C.LCD_H), '#1b5e20'))
    L.append(('LCD marco', caja(50 - bw / 2, 50 + bw / 2, C.LCD_Y_FRENTE + 0.02, C.LCD_Y_PCB, C.LCD_ZC - bh / 2, C.LCD_ZC + bh / 2), '#90a4ae'))
    px1, py0 = C.pi_xy(0, 0); px0, py1 = C.pi_xy(65, 30)
    L.append(('Pi', caja(px0, px1, py0, py1, C.PI_Z_COMP, C.PI_Z_PCB_SUP), '#388e3c'))
    gx1, _ = C.pi_xy(7.1, 0); gx0, _ = C.pi_xy(57.9, 0)
    L.append(('Pi GPIO', caja(gx0, gx1, py1 - 5, py1, C.PI_Z_COMP - 8.5, C.PI_Z_COMP), '#212121'))
    L.append(('Interruptor', caja(C.SW_XC - 6, C.SW_XC + 6, C.SW_YC - 8, C.SW_YC + 8, C.ZI1 - 18, C.ALTO + 2), '#d32f2f'))
    L.append(('LED', cil((C.LED_XC, C.LED_ZC), 2.5, 'y', -1.5, 8.6), '#f9a825'))
    L.append(('XL6009', caja(C.XL_X0, C.XL_X0 + C.XL_L, C.XL_Y, C.XL_Y + C.XL_T, C.XL_Z0, C.XL_Z0 + C.XL_A), '#1e88e5'))
    L.append(('XL6009 comp', caja(C.XL_X0 + 6, C.XL_X0 + 20, C.XL_Y - 9, C.XL_Y, C.XL_Z0 + 4, C.XL_Z0 + 17), '#263238'))
    L.append(('Portapilas', caja(C.PORTA_X0 + 0.3, C.PORTA_X1 - 0.3, C.TABIQUE_Y1, C.TABIQUE_Y1 + C.PORTA_P, C.COMP_Z0 + 0.5, C.COMP_Z1 - 0.5), '#333333'))
    return L
