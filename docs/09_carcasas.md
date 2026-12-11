# 9. Carcasas (CAD)

Diseño de las carcasas para imprimir en 3D del **nodo sniffer** y del **gateway**: qué pidió el equipo,
cómo se distribuyó todo por dentro, por qué quedó así y qué falta comprobar.

> **Estado (11 de diciembre de 2026):** sniffer **v2** y gateway **v1** listos para imprimir y probar.
> Algunas medidas son típicas y hay que confirmarlas con calibrador (ver [9.8](#98-qué-falta-comprobar)).

## Archivos

| Pieza | Sniffer (v2) | Gateway (v1) |
|---|---|---|
| Cuerpo | [`sniffer_cuerpo.stl`](../hardware/carcasas/sniffer/stl/sniffer_cuerpo.stl) | [`gateway_cuerpo.stl`](../hardware/carcasas/gateway/stl/gateway_cuerpo.stl) |
| Frente | [`sniffer_frente.stl`](../hardware/carcasas/sniffer/stl/sniffer_frente.stl) | [`gateway_frente.stl`](../hardware/carcasas/gateway/stl/gateway_frente.stl) |
| Tapa de la batería | [`sniffer_tapa_baterias.stl`](../hardware/carcasas/sniffer/stl/sniffer_tapa_baterias.stl) | [`gateway_tapa_baterias.stl`](../hardware/carcasas/gateway/stl/gateway_tapa_baterias.stl) (es la misma pieza) |
| Medidas exteriores | **100 × 165 × 47 mm** (ancho × alto × fondo) | **127 × 103 × 38 mm** |

- STEP para editar en otro programa: `hardware/carcasas/*/step/`.
- Modelos paramétricos (CadQuery), verificación y vistas: [`hardware/carcasas/`](../hardware/carcasas/README.md).
- Medidas en mm. Coordenadas de este documento: X de izquierda a derecha y Z de abajo hacia arriba, vistas
  desde el frente; Y es la profundidad (Y = 0 es el borde abierto del cuerpo).

---

## 9.1 Lo que pidió el equipo

| Requisito | Sniffer | Gateway |
|---|---|---|
| No hacer la carcasa al ras: margen para la PCB, los periféricos y los jumpers | ✅ | ✅ |
| Portapilas (79 × 21 × 22 mm) en un compartimiento atrás, con tapa aparte que encaje bien, como en un control remoto | ✅ | ✅ |
| El XL6009 va fuera de la PCB, junto a la parte de la batería (a propósito) | ✅ | — (en el gateway va en la PCB) |
| Hueco del USB del cargador (TP4056) | ✅ | — |
| Hueco del USB para programar | Raspberry Pi | ESP32 |
| Hueco para un LED RGB de 5 mm | ✅ | ✅ |
| Hueco para el interruptor (12 × 16 mm, 20 mm de alto) | ✅ | — ("no lleva nada más") |
| Ventana de la LCD (área visible 64,5 × 16 mm) con encaje desde adentro | ✅ | — |
| Más pequeña que el sniffer | — | ✅ (≈ 63 % del volumen) |

Los componentes de la PCB del sniffer ocupan como máximo **15 mm** de alto.

---

## 9.2 Bocetos

Los bocetos también están en el repositorio del juego
[Game-for-LPSBOX-System](https://github.com/JuanF14-ui/Game-for-LPSBOX-System), donde el sistema se
llama **LPSBOX**. Aquí se copiaron en [`img/carcasas/`](img/carcasas/).

| | A mano (idea original) | Rediseño con IA |
|---|---|---|
| **Sniffer** | ![Boceto del sniffer](img/carcasas/boceto_sniffer_a_mano.jpg) | ![Render del sniffer](img/carcasas/render_ia_sniffer.jpg) |
| **Gateway** | ![Boceto del gateway](img/carcasas/boceto_gateway_a_mano.jpg) | ![Render del gateway](img/carcasas/render_ia_gateway.jpg) |

Se tomaron como **referencia de estilo** (caja vertical, pantalla arriba, rejilla del parlante abajo a la
izquierda). Lo que piden y no existe en el hardware (3 botones en el sniffer, 3 LED y antena externa en el
gateway, puertos USB-A) no se incluyó. El `modelo3d.stl` del juego es una malla sin escala real y no se usó.

---

## 9.3 Decisiones comunes a las dos carcasas

### Tres piezas

| Pieza | Qué es | Por qué |
|---|---|---|
| **Cuerpo** | Caja abierta por delante: paredes, fondo, postes y compartimiento de la batería | Todo lo pesado (PCB, Pi, batería) se fija aquí, y se arma con el frente quitado |
| **Frente** | Tapa delantera con las ventanas y el LED; se atornilla al cuerpo | Se puede quitar para conectar jumpers o ajustar los potenciómetros sin desmontar nada |
| **Tapa de la batería** | Tapa trasera que encaja a presión | Cambiar la batería sin abrir la carcasa |

### Medidas y holguras

| Qué | Valor | Por qué |
|---|---|---|
| Paredes | 2,5 mm (la trasera, 3,0 mm) | Rígidas en PLA/PETG. La trasera es más gruesa para que quede un reborde de 1,4 mm donde se apoya la tapa |
| PCB a las paredes | 3 mm por cada lado | Tolerancia de la impresión y espacio para meter y sacar la placa |
| Delante de la PCB | Sniffer: 30 mm · Gateway: 27 mm | Componentes de hasta 15 mm, más los Dupont: una regleta (8,5 mm) más la carcasa del Dupont (unos 14 mm) más la curva del cable |
| Frente en el cuerpo | Pestañas de centrado de 1,2 mm con 0,25 mm de juego | El frente queda alineado sin forzar |
| Tornillos del frente | 4 × M3 × 12 autorroscantes en postes de 7 × 7 mm en las esquinas | Los postes de arriba terminan en una rampa de 45° para imprimirse sin soporte |

### Compartimiento de la batería y tapa

![Compartimiento sin tapa](../hardware/carcasas/sniffer/vistas/v4_compartimiento_bateria.png)

![Corte de la tapa](../hardware/carcasas/sniffer/vistas/v9_corte_tapa.png)

- **Base del portapilas:** una cavidad de 22 mm de alto (portapilas de 21 mm) con dos topes a los lados,
  para que no se corra. El portapilas se apoya con la abertura hacia la tapa, así que la batería se
  cambia con solo abrirla.
- **Tapa (como la de un control remoto):**
  - En el lado izquierdo, **dos lengüetas** que entran bajo el reborde (se mete primero esta punta, con
    la tapa inclinada).
  - En el lado derecho, una **aleta flexible de 8 mm con gancho**, que salta sobre una pestaña del
    cuerpo al presionar. Engancha 0,6 mm; la aleta de 1,2 mm de espesor se dobla sin quebrarse (≈ 2 %
    de deformación, aceptable en PLA y mejor en PETG).
  - **Para abrir:** hacer palanca con la uña en la muesca del lado derecho.
  - Holgura de 0,2 mm por lado en el rebaje y 0,6 mm bajo el reborde (las lengüetas se imprimen en
    voladizo y pueden ceder un poco).
- **Pasos de cables:** dos ranuras en la pared del compartimiento, para los cables del portapilas.
- **La tapa es la misma en las dos carcasas** (se comprobó que la geometría es idéntica).

### Impresión y tornillería

| Pieza | Orientación | Soporte |
|---|---|---|
| Cuerpo | Cara trasera sobre la cama | No (opcional: solo bajo el reborde de la tapa, si la impresora cuelga mucho) |
| Frente | Cara exterior sobre la cama | No |
| Tapa | Cara exterior sobre la cama | No |

PLA sirve; **PETG** aguanta mejor el gancho de la tapa.

---

## 9.4 Sniffer (v2)

![Interior del sniffer con los componentes](../hardware/carcasas/sniffer/vistas/v1_interior_con_componentes.png)

![Ensamble explotado del sniffer](../hardware/carcasas/sniffer/vistas/v8_explotado.png)

### Distribución, de arriba hacia abajo

| Zona | Qué hay | Por qué así |
|---|---|---|
| Arriba | **Raspberry Pi Zero 2 W boca abajo**, atornillada al techo con 4 postes. Su USB de datos queda pegado al frente | Es la única forma en que la Pi cabe sin hacer la caja más profunda: sus Dupont del GPIO bajan por detrás de la LCD hacia la PCB, y el USB sale directo por el frente |
| Pantalla | **LCD 16×2** encajada en el frente, con el **LED RGB** a la derecha | Como en el boceto. La LCD va en el frente para quedar lo más cerca posible de la ventana |
| Centro | **PCB del sniffer** con los componentes hacia el frente; el **parlante** va en el recorte en L de la placa | El recorte de la PCB (40 × 50 mm) queda justo detrás de la rejilla, así que el parlante no estorba a la placa |
| Abajo, atrás | **Compartimiento de la batería** | Atrás, como en un control remoto, y lejos de la IMU |
| Abajo, adelante | **XL6009** sobre una base con ranura, delante del compartimiento | Va junto a la batería, como pidió el equipo, y su potenciómetro se ajusta quitando el frente |

Por qué la batería va abajo y no detrás de la PCB: los 30 mm para los Dupont de la PCB, más la placa, más
el compartimiento (unos 25 mm), harían la caja de casi 60 mm de fondo. Abajo, el fondo queda en 47 mm.

### Huecos

| Hueco | Dónde | Medida | Notas |
|---|---|---|---|
| USB del cargador (TP4056) | Pared derecha, alineado con el módulo | 13 × 9,5 mm | El conector queda **17 mm hacia adentro** (el TP4056 está lejos del borde de la PCB), y R3 y LED1 quedan casi en el camino del cable |
| USB de datos de la Pi | Frente, arriba | 11,5 × 8 mm | Solo el de **datos**; el de alimentación (PWR) queda tapado para no alimentar la Pi por dos lados a la vez |
| LED RGB | Frente, a la derecha de la pantalla | Ø5,1 mm | El LED entra por dentro y el borde de su base lo detiene |
| Interruptor | Techo, a la derecha | 12,2 × 16,2 mm | Quedan 18 mm libres hacia abajo |
| Ventana de la LCD | Frente | 65,5 × 17 mm | Área visible de 64,5 × 16 mm, más 0,5 mm por lado |
| Rejilla del parlante | Frente, abajo a la izquierda | Ø34 mm (agujeros de Ø2,5) | Con un aro de Ø40,6 mm por dentro para centrar el parlante |
| Ventilación | Paredes laterales, a la altura de la LCD y la Pi | 6 ranuras por lado | La Pi se calienta con los agentes corriendo |

### Encaje de la LCD (v2)

![Encaje de la LCD por dentro](../hardware/carcasas/sniffer/vistas/v10_encaje_lcd_por_dentro.png)

![Corte del encaje con la LCD](../hardware/carcasas/sniffer/vistas/v12_corte_lcd.png)

- El marco metálico de la LCD se **hunde 1,2 mm** en la cara interna del frente y queda rodeado por una
  **pared de 3 mm** de alto, con 0,4 mm de juego por lado (hueco de 72,0 × 26,0 mm). Así la pantalla
  queda centrada en la ventana y lo más cerca posible de la superficie.
- La placa de la LCD se apoya en **4 postes** y se sujeta con **tornillos M2 × 14 pasantes**,
  avellanados por fuera y con tuerca detrás. Son pasantes porque el marco metálico queda a ~1,9 mm de
  los agujeros y no deja material para roscar; y son M2 porque los agujeros de estas LCD son de Ø2,5 mm.
- La v1 solo tenía la ventana y los postes: la LCD quedaba apoyada contra el frente, sin nada que la
  centrara.

### Sujeción de la PCB

- **2 tornillos M3 × 10** en los dos agujeros de la placa, que están abajo.
- Como la parte de arriba (donde va la IMU) no tiene agujeros, se apoya en **3 postes** que la sostienen
  por detrás para que no vibre. Se ubicaron con el Gerber, en puntos sin soldaduras: el más cercano queda
  a 1,5 mm de un pad.

### Tornillería del sniffer

| Qué | Cantidad |
|---|---|
| Frente al cuerpo | 4 × M3 × 12 autorroscantes |
| PCB | 2 × M3 × 10 autorroscantes |
| Raspberry Pi | 4 × M2,5 × 4 autorroscantes |
| LCD | 4 × M2 × 14 + tuercas |

---

## 9.5 Gateway (v1)

![Interior del gateway con los componentes](../hardware/carcasas/gateway/vistas/g1_interior_con_componentes.png)

![Ensamble explotado del gateway](../hardware/carcasas/gateway/vistas/g5_explotado.png)

### Distribución

| Zona | Qué hay | Por qué así |
|---|---|---|
| Arriba | **PCB del gateway** (100 × 60 mm), con 27 mm libres al frente para los módulos y los jumpers, y 9,5 mm libres encima | El margen de arriba deja los postes de las esquinas por encima de la placa; si no, el de la izquierda tapaba el tornillo de la PCB |
| Abajo a la derecha | **Compartimiento de la batería** (igual al del sniffer) | A **~54 mm de la antena** del ESP32, que está arriba a la izquierda. Una batería pegada a la antena le quita alcance, y el gateway es el que recibe por radio |
| Abajo a la izquierda | Paso del cable **USB del ESP32**, que entra por la pared de abajo | Ahí está el USB del DevKit |
| Frente, derecha | **LED RGB** | En el espacio libre junto a la PCB |

**Por qué es más ancha que el sniffer (127 mm):** el portapilas no puede ir debajo del ESP32 (taparía
su USB) ni arriba (quedaría junto a la antena), así que va abajo a la derecha, corrido después del paso
del cable. A cambio, es mucho más baja (103 mm) y delgada (38 mm). La otra opción, con la batería detrás
de la PCB, mide 111 × 71 × 60 mm.

### Huecos

| Hueco | Dónde | Medida | Notas |
|---|---|---|---|
| USB del ESP32 (programar) | Pared de abajo, a la izquierda | 12,5 × 11,5 mm | El cable entra **34 mm** hasta el conector. Supone el DevKit soldado con la regleta normal (conector a ~5,6 mm delante de la PCB) |
| LED RGB | Frente, a la derecha | Ø5,1 mm | |

### Lo que no lleva, y por qué

- **Hueco para cargar:** en la PCB del gateway, el USB del TP4056 apunta hacia el XL6009, que está a
  2,6 mm, y ahí no entra ningún cable. La batería se carga sacándola por la tapa.
- **Interruptor:** el equipo pidió que no lleve nada más. La regleta SWITCH_POWER de la PCB hay que
  puentearla, y el gateway se apaga sacando la batería.
- **Ranura para la microSD:** los datos salen por el USB del ESP32.

### Tornillería del gateway

| Qué | Cantidad |
|---|---|
| Frente al cuerpo | 4 × M3 × 12 autorroscantes |
| PCB | 4 × M2 × 5 autorroscantes (agujeros de Ø2,2 muy cerca del borde: apretar con suavidad) |

El tornillo de la esquina de arriba a la izquierda queda a ~11 mm de la antena. Si se nota menos
alcance, cambiarlo por uno de nylon.

---

## 9.6 Medidas de las PCB usadas

Las medidas salen de los Gerber del 5/12 (contorno, agujeros, módulos según la serigrafía):

![Plano de cotas del sniffer](img/pcb/plano_cotas_sniffer.png)

![Plano de cotas del gateway](img/pcb/plano_cotas_gateway.png)

---

## 9.7 Cómo se verificó

Cada versión se revisó con los scripts de `hardware/carcasas/scripts/`:

1. Se modelaron los componentes como **bloques** (PCB, módulos de 15 mm, cables Dupont, Pi, LCD,
   parlante, portapilas, XL6009, interruptor, LED, recorrido del cable USB).
2. Se calculó el **volumen de choque** entre cada pieza de la carcasa y cada bloque, y entre las piezas
   armadas (frente, cuerpo y tapa cerrada). Resultado: **sin choques** en las dos.
3. Se midió la distancia de los postes y apoyos de la PCB del sniffer a los **pads del Gerber**, para que
   no se apoyen sobre soldaduras.
4. Se comprobó que se puede **atornillar** cada tornillo de las PCB con el frente quitado.
5. Se comprobó que la **tapa del gateway** es idéntica a la del sniffer.

El único cruce que queda es de cables: los Dupont del GPIO de la Pi y los de la LCD se cruzan detrás de la
pantalla. Son flexibles y caben, pero conviene llevarlos hacia los lados.

---

## 9.8 Qué falta comprobar

| # | Qué | Por qué | Qué hacer |
|---|---|---|---|
| 1 | **Marco metálico de la LCD**: se usó 71,2 × 25,2 mm y 8,7 mm de alto (estándar de las 1602) | Si es más grande, la LCD no entra en el encaje | Medirlo con calibrador y cambiar `LCD_BISEL` en `carcasa_sniffer.py` |
| 2 | **Parlante**: se usó Ø40 mm | El aro del frente es para ese diámetro | Medir diámetro y profundidad (`PARL_D`) |
| 3 | **USB del cargador del sniffer** (17 mm hacia adentro) | R3 y LED1 quedan casi en el camino del conector | Probar con el cable que se va a usar antes de imprimir todo |
| 4 | **Altura del USB del ESP32** en el gateway | Si el DevKit va sobre regletas hembra, el conector queda más arriba que la abertura | Medir y ajustar la abertura en `carcasa_gateway.py` |
| 5 | **Interruptor**: hueco de 12,2 × 16,2 mm en una pared de 2,5 mm | Si es de presión, puede necesitar una pared más delgada o pegamento | Probar el ajuste |
| 6 | Sin espacio para el **ESP32 sniffer** ni su antena en el sniffer | No se pidió | Si va adentro, hay que ubicarlo |
| 7 | Al conectar el USB de la Pi o del ESP32, **apagar la batería** (o sacarla, en el gateway) | Esos puertos también alimentan la placa | — |
