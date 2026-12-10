# 8. PCB del nodo sniffer y del gateway

Las dos placas se diseñaron en **EasyEDA Standard** para fabricarlas en el **Laboratorio de Prototipado de
la UNAL** (Facultad de Ingeniería). Este documento explica **cómo se diseñaron y por qué quedaron así**,
qué hay en cada placa y qué falta corregir antes de fabricar.

> **Estado (10 de diciembre de 2026):** versión del **5 de diciembre** (Gerber). Antes de fabricar hay que
> resolver lo marcado con ❌ en [8.6](#86-revisión-de-la-versión-del-5-de-diciembre).

## Archivos

| Placa | Versión | Archivos | Dibujó |
|---|---|---|---|
| Nodo sniffer | **5/12 (actual)** | [Gerber (.zip)](../hardware/pcb_sniffer/gerber_sniffer_2026-12-05.zip) · [vista superior](img/pcb/sniffer_2026-12-05_superior.png) · [cobre](img/pcb/sniffer_2026-12-05_inferior.png) · [plano de cotas](img/pcb/plano_cotas_sniffer.png) | juanf14 |
| | 4/12 | [Esquemático (PDF)](../hardware/pcb_sniffer/esquematico_sniffer_2026-12-04.pdf) · [PCB (PDF)](../hardware/pcb_sniffer/pcb_sniffer_2026-12-04.pdf) | juanf14 |
| Gateway | **5/12 (actual)** | [Gerber (.zip)](../hardware/pcb_gateway/gerber_gateway_2026-12-05.zip) · [vista superior](img/pcb/gateway_2026-12-05_superior.png) · [cobre](img/pcb/gateway_2026-12-05_inferior.png) · [plano de cotas](img/pcb/plano_cotas_gateway.png) | ndhg2004 |
| | 4/12 | [Esquemático (PDF)](../hardware/pcb_gateway/esquematico_gateway_2026-12-04.pdf) · [PCB (PDF)](../hardware/pcb_gateway/pcb_gateway_2026-12-04.pdf) | ndhg2004 |

- Del 5/12 solo están los **Gerber**; el esquemático más reciente en el repositorio es el del 4/12. Si
  el esquemático cambió (por ejemplo, para agregar R5), hay que exportarlo de nuevo a PDF y subirlo.
- Las imágenes y los planos del 5/12 se generaron **directamente de los Gerber**, así que muestran lo
  que se va a fabricar. La "vista de cobre" está **vista desde abajo** (espejada), como se ve al soldar.
- Coordenadas de este documento: en mm, con el **origen en la esquina inferior izquierda** de cada
  placa y vistas desde el lado de los componentes (igual que los planos de cotas).

---

## 8.1 Las reglas del laboratorio y cómo se cumplieron

El laboratorio impone las condiciones. Casi todas las decisiones de diseño salen de aquí.

| Regla del laboratorio | Qué se configuró en EasyEDA | Medido en los Gerber del 5/12 |
|---|---|---|
| **Una sola cara** (no hacen doble cara) | Todo el cobre en la capa **Bottom**; los componentes van por Top | ✅ Top solo tiene pads, ninguna pista |
| **Sin vías** | No cambiar de capa en medio de una pista (EasyEDA pone una vía sola) | ✅ El archivo de vías está vacío en las dos |
| Ancho mínimo de pista: 0,6 mm "o 30 th" | Regla *Default* de 0,7–0,8 mm; potencia más ancha | ✅ Sniffer 0,65–1,5 mm · Gateway 0,7–1,3 mm |
| Separación mínima: 0,5 mm | *Clearance* de 0,5 mm | ✅ ≈ 0,5 mm en las dos (medido con resolución de 0,05 mm) |
| Agujeros de sujeción de 3 mm | Agujeros sin metalizar en las esquinas | Sniffer: 2 de Ø3,2 ✅ · Gateway: 4 de Ø2,2 ⚠️ (ver 8.6) |
| Tamaño máximo 120 × 100 mm | Contorno (*Board Outline*) dentro de ese tamaño | ✅ Sniffer 88,6 × 82,0 · Gateway 100,0 × 60,0 |
| Entrega | PDF de Bottom y Soldermask (con espejo), Edgecut y Silkscreen, más Gerber del contorno y del taladrado, por correo con materia, profesor y carrera | Pendiente (se genera al final) |

**Ojo con la regla del ancho:** el aviso del laboratorio dice "0,6 mm o 30 th", pero 30 th son 0,762 mm
(1 th = 0,0254 mm). Por eso la regla *Default* se puso en 0,7–0,8 mm. La separación se dejó en 0,5 mm
(no en 0,76): entre dos pines de una regleta de 2,54 mm no queda espacio para más.

---

## 8.2 Decisiones de diseño y su porqué

### 8.2.1 Qué va en la placa y qué va afuera

| Decisión | Por qué |
|---|---|
| **Todo es de agujero pasante (THT)** y casi todo son **módulos** (TP4056, XL6009, PAM8403, MPU6050, microSD) montados sobre regletas | Se sueldan a mano, se pueden cambiar si se dañan y la PCB solo tiene que llevar las conexiones entre módulos |
| En el sniffer, **la Raspberry Pi, la LCD, el parlante, el portapilas y el interruptor van fuera de la placa** y se conectan con regletas o cables | Son las piezas que se ven o se tocan desde afuera. Su posición la decide el **CAD de la carcasa**; si se soldaran a la PCB, no habría forma de acomodarlas. Además, la Pi no se puede soldar a la placa |
| El ESP32 sniffer (WROOM-32U) tampoco va en la PCB del sniffer | Se comunica con la Pi por Wi-Fi (UDP), así que no necesita cables a la placa |
| En el gateway, el **ESP32 DevKit va sobre la placa** | Es el único "cerebro" del gateway y su USB es el puerto de programación y de extracción de datos |

### 8.2.2 Conector a la Raspberry Pi: 1×12 y no 2×20

| Decisión | Por qué |
|---|---|
| Regleta **U5 de 1×12** solo con las 12 señales que se usan, conectada a la Pi con cables Dupont | En la placa se puede escoger **el orden de los pines** para que las pistas no se crucen. En la Pi cada cable va a su GPIO sin importar ese orden |
| Se descartó un conector de 2×20 con cable plano | Obliga a copiar el pinout de la Pi: aparecen cruces (más puentes), ocupa más y sobran 28 pines |
| **Los mismos GPIO de la protoboard** que ya funciona (tabla de [8.3.2](#832-jumpers-de-u5-a-la-raspberry-pi)) | El código no cambia. La IMU sigue en el I2C por software (GPIO5/6) porque el pin 3 de la Pi está desoldado ([2. Hardware](02_hardware_y_conexiones.md#pines-de-la-placa-que-no-se-pueden-usar)) |
| Regleta **U6 de 1×12** para la LCD, sin DB0–DB3 | La LCD trabaja en modo de 4 bits, como en la protoboard. Ojo: el cable no va "derecho", porque el pin 7 de U6 (DB4) va al pin 11 de la LCD |

### 8.2.3 Pads, pistas y cobre

| Decisión | Valor | Por qué |
|---|---|---|
| Agujero de las regletas | 1,0 mm (sniffer: 1,05 mm) | El pin cuadrado de 0,64 mm (≈ 0,9 mm de diagonal) entra sin forzar |
| Pad de las regletas | Redondo de 1,8 mm; el **pin 1** marcado (en U5 y U6, con un recuadro en la serigrafía) | Los agujeros del laboratorio no son metalizados, así que el pad se levanta fácil al soldar: más cobre lo sujeta mejor. Marcar el pin 1 evita conectar los Dupont al revés. Entre pads quedan 2,54 − 1,8 = 0,74 mm |
| Pistas de señal | 0,65–0,7 mm | Cumplen el mínimo del laboratorio y caben entre pads |
| Pistas de potencia | Sniffer: batería 1,3 mm, TP4056 → interruptor 1,5 mm, +5V y parlante 1,2 mm · Gateway: 1,3 mm (3V3: 1,0 mm) | Por ahí pasa la corriente de la Pi y del audio (cerca de 1 A en la batería, estimado). Una pista ancha calienta menos y pierde menos voltaje |
| **Plano de tierra** en Bottom (*copper pour* conectado a GND) | Toda el área libre | Une todas las tierras sin pistas extra (en una cara no hay otra capa para la tierra) y el laboratorio tiene que remover menos cobre |
| **Puentes de alambre** | Pads sueltos que se unen con un cable por encima | En una cara sin vías, cuando dos pistas se tienen que cruzar, una pasa por encima como cable. La lista de cada placa está en 8.3.5 y 8.4.3 |
| Nombres en la serigrafía | Señales junto a los pads, "Puente", nombres del equipo y logo UNAL (gateway) | Para conectar sin abrir el esquemático |

### 8.2.4 Ubicación

| Regla que se siguió | Por qué |
|---|---|
| Cada bloque cerca de los pines que usa (LCD junto a U6, IMU junto a SDA/SCL, filtro de audio junto a IO13) | En una placa de una cara, una buena ubicación ahorra la mayoría de los puentes |
| La cadena de potencia junta: batería → TP4056 → interruptor (→ XL6009) | Las pistas gruesas quedan cortas |
| Conectores externos hacia los bordes | Los cables no pasan por encima de los módulos y estorban menos en la carcasa |

### 8.2.5 Cómo se hizo en EasyEDA Standard (paso a paso)

Así se puede repetir o modificar cualquiera de las dos placas:

| Paso | Qué se hace | Dónde |
|---|---|---|
| 1 | Esquemático por bloques (IMU, LED de estado, MCU, audio, LCD, alimentación) | Editor de esquemático |
| 2 | Cambiar lo que va fuera de la placa (Pi, LCD, parlante, batería, interruptor) por **regletas** `HDR-M-2.54_1xN` o borneras, y poner a cada pin una **etiqueta de red** (tecla **N**) con el mismo nombre que en el resto del esquemático | Librería: **Shift+F** |
| 3 | Revisar que ninguna red tenga un solo pin (señal de una etiqueta mal escrita) | *Design Manager → Nets* |
| 4 | Pasar a PCB la primera vez: **Diseño → Convertir esquemático a PCB**. Si después cambia el esquemático: **Diseño → Actualizar PCB** (no volver a convertir, porque se pierde la ubicación) | Esquemático |
| 5 | Reglas: *Default* 0,7–0,8 mm y separación 0,5 mm; reglas de potencia más anchas para +5V, GND, batería e IN_BOOST | **Diseño → Regla de diseño** |
| 6 | Revisar que todas las huellas sean **THT** (pads *Multi-Layer* con agujero) y que coincidan con el módulo real, medido con calibrador | **Diseño → Gestor de huellas** |
| 7 | Ubicar los componentes (8.2.4) y dibujar el contorno | Capa *Board Outline* |
| 8 | Rutear **solo en Bottom** (tecla **B**; herramienta pista: **W**). Las *ratlines* azules desaparecen cuando la conexión queda hecha | Capa inferior |
| 9 | Donde no hay salida, poner un **puente** (dos pads con la misma red) | Herramienta **Pad** (**P**) |
| 10 | Plano de tierra en Bottom con la red GND | Herramienta *Copper Area* |
| 11 | **Diseño → Check DRC** y revisar que no quede **ninguna ratline** (una ratline es una conexión sin pista) | — |
| 12 | Exportar los PDF y los Gerber que pide el laboratorio y enviarlos por correo | **Fabricación → Gerber** e **Imprimir/Exportar PDF** |

---

## 8.3 PCB del nodo sniffer

![PCB del sniffer, vista superior (5/12)](img/pcb/sniffer_2026-12-05_superior.png)

![Plano de cotas del sniffer](img/pcb/plano_cotas_sniffer.png)

(Cobre visto desde abajo: [`sniffer_2026-12-05_inferior.png`](img/pcb/sniffer_2026-12-05_inferior.png).
Esquemático del 4/12: [`pcb_sniffer_esquematico.png`](img/pcb_sniffer_esquematico.png).)

### 8.3.1 Qué tiene

| Bloque | Componentes | Función |
|---|---|---|
| Conexión a la Pi | U5 (1×12) | Lleva +5V, GND y las señales de la LCD, la IMU, el audio y el buzzer |
| Pantalla | U6 (1×12), R4 = 220 Ω, U9 = potenciómetro 1 kΩ | LCD 16×2 en modo de 4 bits; RW a GND; R4 limita la luz de fondo; U9 da el contraste |
| IMU | P2 (MPU6050, módulo GY-521) | SDA y SCL al bus I2C 3 de la Pi; AD0 e INT sin conectar (dirección 0x68) |
| Buzzer | Q1 = 2N2222A, **R5 = 1 kΩ** (nueva el 5/12), BZ1 | El GPIO26 activa el transistor a través de R5 y el buzzer toma la corriente de 5 V |
| Audio | R1 = 1 kΩ, R2 = 100 Ω, C1 = 330 nF, C2 = 330 nF (334J), U3 = PAM8403, H1 = parlante | Filtro del PWM de GPIO13 y amplificador. Detalle en [7. Audio](07_audio_pam8403.md) |
| Alimentación | U10 = bornera de la batería, U1 = TP4056, SWITCH_POWER1 = interruptor (por cable) | Celda de litio → cargador TP4056 → interruptor → elevador a 5 V (XL6009, **no está en la placa**: ver 8.6) |
| Tierra extra | **P3 (1×5), nueva el 5/12** | Sus 5 pines están en el plano de GND: puntos de tierra para cables externos |
| Indicador | LED1 + R3 = 150 Ω | LED de encendido (va directo a 5 V, no lo controla la Pi) |

### 8.3.2 Jumpers de U5 a la Raspberry Pi

El pin 1 de U5 es el de abajo en la placa (tiene un recuadro en la serigrafía).

| U5 | Señal | Pin físico de la Pi | GPIO |
|---|---|---|---|
| 1 | +5V | 4 | — |
| 2 | RS (LCD) | 11 | 17 |
| 3 | DB4 (LCD) | 13 | 27 |
| 4 | DB5 (LCD) | 15 | 22 |
| 5 | DB6 (LCD) | 16 | 23 |
| 6 | E (LCD) | 12 | 18 |
| 7 | DB7 (LCD) | 18 | 24 |
| 8 | SDA (IMU) | 29 | 5 |
| 9 | SCL (IMU) | 31 | 6 |
| 10 | IO13 (audio) | 33 | 13 |
| 11 | Base (buzzer) | 37 | 26 |
| 12 | GND | 39 | — |

Son los mismos pines del [diagrama de conexiones](img/conexiones_raspberry.png), así que el código no
cambia. Para el segundo GND que recomendaba la revisión del 4/12, se puede llevar un cable de **un pin
de P3 al pin 25 de la Pi**.

### 8.3.3 Conector U6 a la LCD

| U6 | Pin de la LCD | Conexión |
|---|---|---|
| 1 | VSS | GND |
| 2 | VDD | +5V |
| 3 | V0 | Cursor del potenciómetro U9 |
| 4 | RS | U5-2 |
| 5 | RW | GND (por puente, ver 8.3.5) |
| 6 | E | U5-6 (por puente) |
| 7–10 | D4–D7 | U5-3, 4, 5, 7 |
| 11 | A (luz +) | +5V a través de R4 (220 Ω) |
| 12 | K (luz −) | GND |

### 8.3.4 Forma y sujeción

- **Forma en L**, de 88,6 × 82,0 mm. La esquina inferior izquierda (40,1 × 50,3 mm) no tiene placa: ahí
  no hay componentes, y ese hueco queda libre dentro de la carcasa. *(Motivo exacto por confirmar con
  quien la dibujó.)*
- **Dos agujeros de Ø3,2 mm** (tornillo M3), en (42,4 ; 2,3) y (86,5 ; 2,4). Los dos están abajo; la
  parte de arriba, donde va la IMU, no tiene agujeros (ver 8.6).

### 8.3.5 Puentes de alambre

Se sacaron de los Gerber, revisando qué pads quedan unidos por cobre. Coordenadas en mm.

| Señal | De | A | Largo aprox. |
|---|---|---|---|
| Audio (INPUT) | Pad junto a C2 (83,4 ; 58,7) | Pad junto a U3, entrada L (18,5 ; 57,8) | 65 mm |
| E (LCD) | Pad junto a U5 (43,4 ; 30,2) | Pad junto a U6 (66,5 ; 31,4) | 23 mm |
| Base (buzzer) | Pad junto a U5 (53,8 ; 46,7) | Pad junto a R5 (44,2 ; 10,9) | 37 mm |
| RW (LCD) a GND | Pad junto a U6 (67,3 ; 27,4) | Uno de los pads de GND sueltos: (75,6 ; 39,1) o (83,1 ; 29,9) | 14–16 mm |

⚠️ **El pad de R5 del lado izquierdo (44,2 ; 7,8) no tiene ninguna pista**, y el pad de puente de la
señal Base (44,2 ; 10,9) tampoco llega a R5. Parece que falta esa pista de unos 3 mm (en EasyEDA se
vería como una *ratline*). Ver 8.6.

### 8.3.6 Cambios del 4/12 al 5/12

| Cambio | Corrige |
|---|---|
| Se agregó **R5 = 1 kΩ** entre la señal Base y Q1 | ❌ 1 de la revisión del 4/12 (faltaba la resistencia de base) |
| Se agregó **P3**, una regleta de 5 pines de GND | ⚠️ 6 (un solo GND en U5), si se usa un pin de P3 como segundo retorno a la Pi |
| Se agregaron **2 agujeros de sujeción** de Ø3,2 mm | ⚠️ 7 (fijar la placa), en parte |
| La serigrafía de R3 ahora dice "330R" (antes decía "R1") | — |

---

## 8.4 PCB del gateway

![PCB del gateway, vista superior (5/12)](img/pcb/gateway_2026-12-05_superior.png)

![Plano de cotas del gateway](img/pcb/plano_cotas_gateway.png)

(Cobre visto desde abajo: [`gateway_2026-12-05_inferior.png`](img/pcb/gateway_2026-12-05_inferior.png).
Esquemático del 4/12: [`pcb_gateway_esquematico.png`](img/pcb_gateway_esquematico.png).)

### 8.4.1 Qué tiene

Recibe los datos del nodo sniffer y los guarda en una microSD. Va en un lugar seguro, con batería.

| Bloque | Componentes | Función |
|---|---|---|
| Microcontrolador | U1 = ESP32 DevKit V1 (30 pines), soldado a la placa | Recibe los datos (a futuro por ESP-NOW) y escribe en la microSD |
| Memoria | Módulo microSD (BOB-00544), a 3,3 V | Guarda los datos |
| Indicador | LED1 + R1 en GPIO2 | LED de estado controlado por el programa |
| Alimentación | Batería (soldada a B+ / B− del TP4056), U3 = TP4056, SWITCH_POWER (interruptor por cable), U2 = XL6009 | Celda de litio → cargador → interruptor → elevador a 5 V → VIN del ESP32 |

### 8.4.2 Conexiones del ESP32

| Señal | GPIO del ESP32 | Va a |
|---|---|---|
| MOSI | 23 | DI de la microSD |
| MISO | 19 | DO de la microSD |
| SCK | 18 | SCK de la microSD |
| CS | 5 | CS de la microSD |
| LED de estado | 2 | LED1 → R1 → GND (por puente) |
| 3V3 | — | VCC de la microSD |
| VIN | — | +5V del XL6009 |
| GND | — | GND común (el GND del lado izquierdo; el del lado derecho queda sin pista, lo une el DevKit por dentro) |

Los pines 23, 19, 18 y 5 son el SPI por defecto del ESP32 (VSPI), así que la librería `SD` de Arduino
los usa sin configurar nada más.

### 8.4.3 Forma, sujeción y puente

- **Rectangular de 100,0 × 60,0 mm**, con **4 agujeros de Ø2,2 mm** (tornillo M2) a unos 1,5 mm de
  cada borde.
- **Un puente de alambre** entre los dos pads marcados "Puente": (42,4 ; 32,4) y (41,2 ; 15,8), unos
  17 mm. Une R1 (LED) con GND.
- **Sin cambios visibles** frente a la versión del 4/12.

---

## 8.5 Lo que estas placas implican para las carcasas

Los datos para el CAD (cotas, qué va dentro, bocetos) están en [9. Carcasas](09_carcasas.md). Lo más
importante que sale de las placas:

- **El USB del TP4056 queda adentro en las dos placas**: en el sniffer, a ~12 mm del borde derecho y
  detrás de LED1 y R3; en el gateway, mirando hacia el XL6009. Para cargar desde afuera hay que llevar
  un cable desde los pads de entrada del TP4056 (+5V y −) a un puerto en la carcasa, o usar una extensión.
- En el sniffer, la IMU está en la parte de arriba, que **no tiene agujeros**: la carcasa tiene que
  sostener esa zona para que la placa no vibre.
- En el gateway, la tarjeta microSD entra por abajo del módulo, a 12,8 mm del borde inferior de la placa.

---

## 8.6 Revisión de la versión del 5 de diciembre

**❌ Corregir antes de fabricar**

| # | Placa | Problema | Por qué importa | Solución |
|---|---|---|---|---|
| 1 | Sniffer | **Falta la pista entre R5 y el puente de la señal Base** (ver 8.3.5) | Sin esa pista, el GPIO26 no llega al transistor y el buzzer no suena | Abrir la PCB en EasyEDA y revisar si queda alguna *ratline*. Si es así, trazar la pista (≈ 3 mm) o poner el puente directo hasta el pad de R5 |
| 2 | Sniffer | **El XL6009 no está en la placa**: el pad de salida del interruptor (IN_BOOST) queda suelto y la red **+5V no tiene por dónde recibir energía** | Si no se define, la placa no tiene alimentación de 5 V | Definir si el XL6009 va por cable (y entonces agregar un conector para su salida a +5V) o si se le pone su huella en la placa |
| 3 | Las dos | **XL6009 con una sola celda** | El datasheet del XL6009 da una entrada de 5 V a 32 V; una celda de litio da 3,0–4,2 V. Algunos vendedores dicen 3 V, pero el fabricante no lo garantiza. Con la Pi (estimado 0,3–0,6 A a 5 V, casi 1 A en la batería) el voltaje puede caer o la Pi se puede reiniciar | Medir con la carga real y la batería a ~3,5 V, o cambiarlo por un elevador hecho para una celda de litio (tipo power bank, 5 V y ≥ 2 A) |
| 4 | Sniffer | **La serigrafía dice 330R** en R1, R2, R3 y R4 | Si se suelda lo que dice la placa, el divisor del audio pasa de 0,091 a 0,5: entran ~0,8 V pico al PAM8403 (límite ~0,3 V) y **el audio se distorsiona** | Corregir los textos o soldar con la lista del esquemático: R1 = 1 kΩ, R2 = 100 Ω, R3 = 150 Ω, R4 = 220 Ω |

**⚠️ Revisar**

| # | Placa | Qué | Por qué | Qué hacer |
|---|---|---|---|---|
| 5 | Sniffer | La MPU6050 va a **5 V** (en la protoboard está a 3,3 V) | El GY-521 trae regulador a 3,3 V y normalmente sus pull-up van a esos 3,3 V (estimado; depende del módulo) | Medir SDA en reposo con todo a 5 V: debe dar **≤ 3,3 V**. Si da 5 V, alimentar la IMU con 3,3 V |
| 6 | Sniffer | Siguen faltando los condensadores del PAM8403 | La guía del audio pide 100 µF + 100 nF junto al módulo para evitar zumbidos | Agregarlos al lado de U3, entre +5V y GND (o soldarlos en los pines del módulo) |
| 7 | Sniffer | Vibración junto a la IMU, y la parte de arriba sin agujeros | El parlante y el buzzer comparten placa con un sensor que detecta ~15 mg | Agregar 1 o 2 agujeros arriba, o que la carcasa apoye esa zona. Comprobar que la alarma no dispare eventos |
| 8 | Sniffer | Puente de audio de 65 mm | Un cable largo con la señal de audio puede recoger ruido | Cable corto, pegado a la placa y lejos de las pistas de potencia |
| 9 | Sniffer | H1 (parlante) tiene pads de 0,65 mm a 1,27 mm | Son pequeños para el cable del parlante | Soldar cable delgado o cambiar a una huella de 2,54 mm |
| 10 | Sniffer | Consumo fijo | LED1: (5 − 2) V / 150 Ω ≈ 20 mA siempre. U9 de 1 kΩ entre 5 V y GND: 5 mA | Con batería: R3 de 1 kΩ (≈ 3 mA) y potenciómetro de 10 kΩ (0,5 mA) |
| 11 | Sniffer | C2 | El esquemático usa 330 nF y la guía del audio, 1 µF. Con 330 nF el corte de graves queda en ~24 Hz, lo cual está bien para voz | Escoger un valor y dejar igual la guía y el esquemático |
| 12 | Gateway | Agujeros de Ø2,2 mm a ~1,5 mm del borde | El laboratorio pide 3 mm, y entre el agujero y el borde quedan ~0,4 mm de material, que se puede romper | Pasarlos a Ø3,2 mm y alejarlos del borde, o fijar la placa con la carcasa (guías o pestañas) |
| 13 | Gateway | Elevar a 5 V y luego bajar a 3,3 V con el regulador del DevKit desperdicia energía | Eficiencia aproximada: 0,85 × 3,3 / 5 ≈ 56 % (estimado) | Opcional, si importa la autonomía: un regulador LDO de baja caída de la batería al pin 3V3 (≈ 3,3 / 3,7 ≈ 89 %) |
| 14 | Gateway | R1 = 150 Ω en el esquemático y 220 en la serigrafía | Con 3,3 V las dos sirven (≈ 9 mA o ≈ 6 mA) | Dejar el mismo valor en los dos |
| 15 | Gateway | Plano de tierra debajo de la antena del ESP32 | El cobre bajo la antena reduce el alcance, y eso importa para ESP-NOW | Quitar el cobre en esa zona (borde superior de U1) o dejar que la antena sobresalga del borde |
| 16 | Gateway | USB y batería a la vez | Al programar por USB, la salida del XL6009 y el USB llegan al mismo riel de 5 V (depende de si el DevKit tiene diodo; estimado) | Apagar el interruptor de la batería mientras se programa |
| ℹ️ 17 | Gateway | GPIO2 y GPIO5 son pines de arranque del ESP32 | El LED a GND mantiene GPIO2 en bajo, que es lo correcto para poder programarlo | Ninguno; no cambiar ese LED a una resistencia hacia 3,3 V |

**Al probar las placas:**
- **Ajustar el XL6009 a 5,0–5,1 V con su potenciómetro ANTES de conectar la Pi o el ESP32.** Estos
  módulos vienen ajustados a cualquier voltaje.
- **No conectar al mismo tiempo** el cargador USB de la Pi (`PWR IN`) y el +5V de la placa del sniffer:
  serían dos fuentes en el mismo riel, y el pin 4 no tiene la protección de la entrada USB.

---

## 8.7 Pendientes comunes

- Correr **Diseño → Check DRC** y confirmar que no queda ninguna *ratline* antes de exportar.
- Revisar que todos los símbolos de tierra (hay dos estilos en los esquemáticos) estén en la misma red
  `GND`.
- Exportar el esquemático del 5/12 a PDF y subirlo junto con los Gerber.
- **Hora de los datos:** ni la Pi Zero 2 W ni el ESP32 tienen reloj con batería, y sin internet la
  hora se pierde al apagarse. Si las marcas de tiempo importan, agregar un módulo RTC (por ejemplo,
  DS3231). En el gateway iría en el I2C libre (GPIO21/22). En la Pi, el DS3231 usa la misma dirección
  que la MPU6050 (0x68), así que habría que pasar la IMU a 0x69 (AD0 a 3,3 V).
