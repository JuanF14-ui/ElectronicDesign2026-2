# 9. Carcasas (CAD): datos de partida

Aquí está todo lo que hace falta para diseñar en CAD las carcasas del **gateway** y del **nodo
sniffer**: los bocetos, lo que va dentro de cada una, las medidas de las PCB y lo que las placas exigen.

> **Estado (10 de diciembre de 2026):** bocetos listos y PCB del 5/12 medidas. El diseño en CAD empieza
> por el gateway y luego sigue con el sniffer.

---

## 9.1 Requisito del equipo: no hacerlas al ras

**Las carcasas no se deben ajustar al ras de las PCB.** Queda poco margen para ubicar la placa y los
periféricos (Pi, LCD, parlante, batería, cables), y una carcasa justa obliga a reimprimir por cualquier
diferencia de medida.

Valores de partida para el CAD (propuesta, **estimado**; se ajustan cuando estén las medidas reales):

| Dónde | Holgura propuesta | Por qué |
|---|---|---|
| Entre el borde de la PCB y la pared interna | ≥ 3 mm por lado | Tolerancia de la impresión 3D y espacio para meter y sacar la placa |
| Encima de las regletas U5 y U6 del sniffer | ≥ 20 mm libres | La carcasa plástica de un Dupont mide unos 14 mm, y el cable necesita espacio para doblarse |
| Entre módulos externos (Pi, LCD, batería) y la pared | ≥ 2 mm | Igual que arriba |
| Paso de cables entre zonas | Canales o huecos de ≥ 8 × 5 mm | Para el cable plano de la LCD y los Dupont de la Pi |

---

## 9.2 Bocetos

Los bocetos están también en el repositorio del juego
[Game-for-LPSBOX-System](https://github.com/JuanF14-ui/Game-for-LPSBOX-System), donde el sistema se
llama **LPSBOX**. Aquí se copiaron en [`img/carcasas/`](img/carcasas/).

| | A mano (idea original) | Rediseño con IA |
|---|---|---|
| **Sniffer** | ![Boceto del sniffer](img/carcasas/boceto_sniffer_a_mano.jpg) | ![Render del sniffer](img/carcasas/render_ia_sniffer.jpg) |
| **Gateway** | ![Boceto del gateway](img/carcasas/boceto_gateway_a_mano.jpg) | ![Render del gateway](img/carcasas/render_ia_gateway.jpg) |

- Los renders de IA son una **referencia de estilo** (forma, colores, ubicación de las aberturas), no de
  medidas.
- El juego también tiene un `modelo3d.stl` del sniffer, pero es una malla generada a partir del render,
  sin escala real (y pensada para una Raspberry Pi 5). **No sirve como base del CAD.**

---

## 9.3 Qué pide cada boceto y qué hay en el hardware real

### Sniffer

| En el boceto | En el hardware real | Qué implica para el CAD |
|---|---|---|
| Antena arriba a la derecha | Antena del **ESP32-WROOM-32U** (conector IPEX) | Pasamuros para la antena o cable IPEX → SMA con el conector en la tapa |
| Interruptor de encendido arriba a la izquierda | SWITCH_POWER1 (va por cable a la placa) | Hueco del tamaño del interruptor (medirlo) |
| Pantalla frontal "ALERTA / Enviando datos" | **LCD 16×2** (el render muestra una pantalla tipo OLED, que no se usa) | Ventana del tamaño del área visible de la LCD y soporte con sus 4 agujeros |
| 3 botones de control manual | **No existen** en el hardware ni en la PCB | Decidir si se quitan del diseño o si se agregan (necesitarían GPIO libres y su conexión a la Pi) |
| Bocina con alarma y voz | Parlante de 8 Ω · 3 W (por cable a H1) y buzzer BZ1 (en la PCB) | Rejilla frente al parlante; el buzzer necesita un agujero o rejilla cerca |
| Puertos de almacenamiento y extracción de datos (en el render, 2 USB-A y microSD) | La **Pi Zero 2 W** tiene microSD, 2 micro-USB (uno de energía y uno de datos) y mini-HDMI; no tiene USB-A | Decidir qué puertos de la Pi quedan accesibles (como mínimo, la microSD) |
| Puerto de carga en el costado | USB del **TP4056**, que queda **adentro** de la placa (ver 9.6) | Puerto en la pared unido por cable a la entrada del TP4056 |
| LED (en el render) | LED1 de la PCB (encendido) | Agujero o guía de luz sobre LED1 |

### Gateway

| En el boceto | En el hardware real | Qué implica para el CAD |
|---|---|---|
| Antena arriba | El ESP32 DevKit tiene **antena de PCB** (WROOM-32); una antena externa sería solo decorativa | Nada de metal cerca del extremo superior del DevKit |
| 3 LED: "titila recibiendo info", amarillo "hay información", azul "no hay info" | La PCB tiene **un solo LED** (LED1, GPIO2) | Decidir si se agregan 2 LED más (con su GPIO y resistencia) o si se usa un solo LED con patrones |
| Puertos de almacenamiento y programación/extracción | USB del DevKit (borde inferior de la placa) y módulo microSD | Abertura para el USB y ranura para la microSD (ver 9.6) |
| Puerto de carga o alimentación en el costado | USB del TP4056, **adentro** de la placa | Igual que en el sniffer |
| Nombre "LPSBOX Gateway" | — | Relieve o placa con el nombre (el proyecto se llama CROWDIA; decidir cuál va) |

---

## 9.4 Qué va dentro de cada carcasa

### Sniffer

| Pieza | Medida | Fuente |
|---|---|---|
| PCB del sniffer (forma en L) | 88,6 × 82,0 mm, 2 agujeros M3 | Gerber del 5/12 ([plano](img/pcb/plano_cotas_sniffer.png)) |
| Raspberry Pi Zero 2 W | 65 × 30 mm, 4 agujeros M2,5 separados 58 × 23 mm | Dato del fabricante (verificar con calibrador) |
| LCD 16×2 (HD44780) | Típico 80 × 36 mm con agujeros a 75 × 31 mm (**estimado**, hay varias versiones) | Medir la de ustedes |
| ESP32-WROOM-32U en placa de desarrollo, con antena | — | Medir |
| Parlante 8 Ω · 3 W | — | Medir diámetro y profundidad |
| Batería (una celda de litio) y su portapilas | — | Definir el tipo (¿18650?) y medir |
| Interruptor | — | Medir |
| XL6009 (si va por cable; ver [8.6](08_pcb.md#86-revisión-de-la-versión-del-5-de-diciembre), punto 2) | 43,2 × 21,1 mm según su huella en el gateway | Medir el módulo |

### Gateway

| Pieza | Medida | Fuente |
|---|---|---|
| PCB del gateway (con ESP32, TP4056, XL6009 y microSD encima) | 100,0 × 60,0 mm, 4 agujeros M2 | Gerber del 5/12 ([plano](img/pcb/plano_cotas_gateway.png)) |
| Batería (una celda de litio) | — | Definir el tipo y medir |
| Interruptor | — | Medir |

---

## 9.5 Medidas de las PCB

Los planos de cotas tienen el contorno, los agujeros, los conectores y el contorno de cada módulo
(según la serigrafía). Origen en la esquina inferior izquierda, vista desde los componentes.

![Plano de cotas del gateway](img/pcb/plano_cotas_gateway.png)

![Plano de cotas del sniffer](img/pcb/plano_cotas_sniffer.png)

(Versiones editables: [`plano_cotas_gateway.svg`](img/pcb/plano_cotas_gateway.svg) y
[`plano_cotas_sniffer.svg`](img/pcb/plano_cotas_sniffer.svg).)

| Dato | Sniffer | Gateway |
|---|---|---|
| Contorno | L de 88,6 × 82,0 mm; recorte inferior izquierdo de 40,1 × 50,3 mm | 100,0 × 60,0 mm |
| Agujeros | 2 × Ø3,2 en (42,4 ; 2,3) y (86,5 ; 2,4) | 4 × Ø2,2 en (1,5 ; 1,5), (98,4 ; 1,6), (98,5 ; 58,5) y (1,5 ; 58,6) |
| Espesor de la placa | Confirmar con el laboratorio (estimado 1,6 mm) | Igual |
| Conectores por cable | U5 (Pi), U6 (LCD), H1 (parlante), U10 (batería), interruptor, P3 (GND) | Interruptor y batería (soldada al TP4056) |
| Pieza más alta | Medir (probablemente el MPU6050 o el TP4056 sobre sus regletas) | Medir (probablemente el ESP32 sobre sus regletas o el XL6009) |

---

## 9.6 Lo que las placas exigen a la carcasa

| # | Placa | Qué | Qué hacer en el CAD |
|---|---|---|---|
| 1 | Las dos | **El USB del TP4056 queda adentro**: en el sniffer, a ~12 mm del borde derecho y detrás de LED1 y R3; en el gateway, mirando hacia el XL6009 | Puerto de carga en la pared unido por cable a los pads de entrada del TP4056 (+5V y −), o una extensión USB |
| 2 | Sniffer | Solo hay **2 agujeros, los dos abajo**; la parte de arriba (con la IMU) queda sin apoyo | Apoyos o pestañas que sostengan la parte de arriba. La IMU tiene que quedar rígida: si la placa vibra, el sensor lo detecta |
| 3 | Sniffer | Parlante y buzzer vibran | Montar el parlante en una pared distinta a la que sostiene la PCB, si se puede |
| 4 | Gateway | Agujeros de **Ø2,2 mm a ~1,5 mm del borde** (solo ~0,4 mm de material) | Tornillos M2 con poco apriete, o sujetar la placa con guías y pestañas |
| 5 | Gateway | La **microSD** entra por abajo del módulo, a **12,8 mm del borde inferior** de la placa | Ranura en la pared alineada con el módulo (x ≈ 54–66 mm en el plano), o una tapa removible |
| 6 | Gateway | El **USB del DevKit** queda a ~3,4 mm del borde inferior | Abertura en la pared, alineada con el USB (x ≈ 15–22 mm en el plano) |
| 7 | Las dos | **Antenas** (ESP32 DevKit del gateway y ESP32-32U del sniffer) | Nada de metal ni tornillos cerca de la antena |
| 8 | Las dos | El **potenciómetro del XL6009** se ajusta antes de conectar la Pi o el ESP32 | Que se pueda ajustar sin desarmar todo, o ajustarlo antes de cerrar |
| 9 | Sniffer | El **contraste de la LCD** (U9) se ajusta una vez | Acceso con destornillador o ajustarlo antes de cerrar |
| 10 | Sniffer | La Pi Zero 2 W se calienta con los agentes corriendo | Ranuras de ventilación (el render las tiene) |

---

## 9.7 Medidas que faltan antes del CAD

Con calibrador, sobre las piezas reales:

| Pieza | Qué medir |
|---|---|
| Cada PCB ya montada | Altura de la pieza más alta sobre la placa; largo de las patas por debajo |
| LCD 16×2 | Largo, ancho, alto; agujeros; área visible; posición del conector |
| Parlante | Diámetro, profundidad, si trae agujeros u orejas |
| Batería y portapilas | Largo, ancho, alto |
| Interruptor (los dos) | Tamaño del hueco que necesita y profundidad |
| ESP32-WROOM-32U del sniffer | Placa y largo del cable de la antena |
| Antena | Diámetro de la rosca (si es SMA) y largo |
| XL6009 del sniffer (si va por cable) | Largo, ancho, alto |
| Raspberry Pi Zero 2 W | Confirmar 65 × 30 mm y la posición de los agujeros |

---

## 9.8 Siguiente paso

1. Tomar las medidas de 9.7.
2. Decidir los puntos abiertos: los botones y los puertos del sniffer, los LED del gateway y dónde va el
   XL6009 del sniffer.
3. Diseñar en CAD la carcasa del **gateway** y después la del **sniffer**.
