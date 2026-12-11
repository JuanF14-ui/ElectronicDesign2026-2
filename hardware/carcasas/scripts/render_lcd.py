# Vistas de detalle del encaje de la LCD (v2)
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_vistas as R
import carcasa_sniffer as C
out = sys.argv[1]
fr = C.frente()
zona = C.caja(2, 98, -5, 20, C.LCD_ZC - 26, C.LCD_ZC + 24)
recorte = fr.intersect(zona)
bw, bh, bz = C.LCD_BISEL
marco = C.caja(50 - bw / 2, 50 + bw / 2, C.LCD_Y_FRENTE, C.LCD_Y_PCB, C.LCD_ZC - bh / 2, C.LCD_ZC + bh / 2)
placa = C.caja(C.LCD_X0, C.LCD_X0 + C.LCD_W, C.LCD_Y_PCB, C.LCD_Y_PCB + 1.6, C.LCD_Z0, C.LCD_Z0 + C.LCD_H)
vidrio = C.caja(50 - C.LCD_VA[0] / 2, 50 + C.LCD_VA[0] / 2, C.LCD_Y_FRENTE - 0.05, C.LCD_Y_FRENTE + 0.3, C.LCD_ZC - C.LCD_VA[1] / 2, C.LCD_ZC + C.LCD_VA[1] / 2)
CREMA = '#e9e4d6'
# 1. encaje visto por dentro, sin LCD
R.render([(R.malla(recorte, 0.03), CREMA, 1.0)], f'{out}/v10_encaje_lcd_por_dentro.png', 200, 30,
         'Encaje de la LCD, cara interna del frente (sin la LCD)', tam=(10, 6),
         notas=[((50, 3.0, C.LCD_ZC + 13.4), 'Pared del encaje: 3 mm de alto'),
                ((50 - 36, C.LCD_Y_FRENTE, C.LCD_ZC - 6), 'Rebaje de 1,2 mm para el marco'),
                ((50 + 37.5, C.LCD_Y_PCB, C.LCD_ZC + 15.5), 'Poste + tornillo M2')])
# 2. mismo encaje con la LCD puesta
R.render([(R.malla(recorte, 0.03), CREMA, 1.0), (R.malla(marco), '#90a4ae', 1.0), (R.malla(placa), '#1b5e20', 1.0)],
         f'{out}/v11_encaje_lcd_con_lcd.png', 200, 30, 'Encaje con la LCD puesta (marco gris, placa verde)', tam=(10, 6))
# 3. corte vertical por el centro (x = 50), visto de lado
corte = recorte.cut(C.caja(50, 110, -10, 30, 0, 200))
m = C.caja(50 - bw / 2, 50, C.LCD_Y_FRENTE, C.LCD_Y_PCB, C.LCD_ZC - bh / 2, C.LCD_ZC + bh / 2)
pl = C.caja(C.LCD_X0, 50, C.LCD_Y_PCB, C.LCD_Y_PCB + 1.6, C.LCD_Z0, C.LCD_Z0 + C.LCD_H)
vi = C.caja(50 - C.LCD_VA[0] / 2, 50, C.LCD_Y_FRENTE - 0.05, C.LCD_Y_FRENTE + 0.3, C.LCD_ZC - C.LCD_VA[1] / 2, C.LCD_ZC + C.LCD_VA[1] / 2)
R.render([(R.malla(corte, 0.03), CREMA, 1.0), (R.malla(m), '#90a4ae', 1.0), (R.malla(pl), '#1b5e20', 1.0), (R.malla(vi), '#7ec8e3', 1.0)],
         f'{out}/v12_corte_lcd.png', 90, 0, 'Corte por el centro de la LCD, visto de lado (el frente a la izquierda)', tam=(7, 8),
         notas=[((50, -2.5, C.LCD_ZC + 8.5), 'Ventana 17 mm (área visible 16)'),
                ((50, C.LCD_Y_FRENTE, C.LCD_ZC - 12.6), 'Marco hundido 1,2 mm'),
                ((50, C.LCD_Y_PCB + 0.8, C.LCD_ZC - 18), 'Placa de la LCD')])
# 4. frente completo por fuera
R.render([(R.malla(fr), CREMA, 1.0)], f'{out}/v5_frente_exterior.png', 15, 12, 'Frente v2, por fuera')
