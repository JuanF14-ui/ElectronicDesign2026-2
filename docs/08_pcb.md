# 8. PCB del nodo sniffer y del gateway

Diseños hechos por el equipo en EasyEDA (versión del 4 de diciembre de 2026), con la revisión que se
les hizo ese mismo día. Los archivos originales están en [`hardware/`](../hardware/).

| Placa | Esquemático | PCB | Dibujó |
|---|---|---|---|
| Nodo sniffer | [PDF](../hardware/pcb_sniffer/esquematico_sniffer_2026-12-04.pdf) | [PDF](../hardware/pcb_sniffer/pcb_sniffer_2026-12-04.pdf) | juanf14 |
| Gateway | [PDF](../hardware/pcb_gateway/esquematico_gateway_2026-12-04.pdf) | [PDF](../hardware/pcb_gateway/pcb_gateway_2026-12-04.pdf) | ndhg2004 |

> **Estado:** en diseño. Antes de fabricar hay que corregir lo marcado con ❌ en las secciones 8.1.4 y
> 8.2.3.

---

## 8.1 PCB del nodo sniffer

![Esquemático del sniffer](img/pcb_sniffer_esquematico.png)

![PCB del sniffer](img/pcb_sniffer_placa.png)

### 8.1.1 Qué va en la placa y qué no

La **Raspberry Pi** y el **ESP32 sniffer** no van soldados a la placa: la Pi se conecta con **jumpers**
al conector U5 y el ESP32 sigue enviando los datos por Wi-Fi.

| Bloque | Componentes | Función |
|---|---|---|
| Conexión a la Pi | U5 (12 pines) | Lleva +5V, GND y las señales de la LCD, la IMU, el audio y el buzzer |
| Pantalla | U6 (12 pines), R4 = 220 Ω, U9 = potenciómetro 1 kΩ | LCD 16×2 en modo de 4 bits; RW va a GND; R4 limita la luz de fondo; U9 da el contraste |
| IMU | P2 (MPU6050) | SDA y SCL al bus I2C 3 de la Pi; AD0 e INT sin conectar (dirección 0x68) |
| Buzzer | Q1 = 2N2222A, BZ1 | El GPIO26 activa el transistor y el buzzer toma la corriente de 5 V |
| Audio | R1 = 1 kΩ, R2 = 100 Ω, C1 = 330 nF, C2 = 330 nF (334J), U3 = PAM8403, H1 = parlante | Filtro del PWM de GPIO13 y amplificador. Detalle en [7. Audio](07_audio_pam8403.md) |
| Alimentación | U10 = batería, U1 = TP4056, SWITCH_POWER1, U4 = XL6009 | Celda de litio → cargador TP4056 → interruptor → elevador a 5 V |
| Indicador | LED1 + R3 = 150 Ω | LED de encendido (va directo a 5 V, no lo controla la Pi) |

### 8.1.2 Jumpers de U5 a la Raspberry Pi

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
cambia.

### 8.1.3 Conector U6 a la LCD

| U6 | Pin de la LCD | Conexión |
|---|---|---|
| 1 | VSS | GND |
| 2 | VDD | +5V |
| 3 | V0 | Cursor del potenciómetro U9 |
| 4 | RS | U5-2 |
| 5 | RW | GND |
| 6 | E | U5-6 |
| 7–10 | D4–D7 | U5-3, 4, 5, 7 |
| 11 | A (luz +) | +5V a través de R4 (220 Ω) |
| 12 | K (luz −) | GND |

### 8.1.4 Revisión del 4 de diciembre

**❌ Corregir antes de fabricar**

| # | Problema | Por qué importa | Solución |
|---|---|---|---|
| 1 | **Q1 no tiene resistencia de base**: la señal `Base` va directo del GPIO26 a la base | La unión base-emisor se comporta como un diodo: el GPIO quedaría casi en corto a 0,7 V y tendría que entregar mucha más corriente de la que aguanta. Puede dañar el GPIO o la Pi | Resistencia de **1 kΩ** en serie entre U5-11 y la base de Q1 (como en la protoboard que funciona hoy) |
| 2 | **El XL6009 no está garantizado con una sola celda** | El datasheet del XL6009 da una entrada de 5 V a 32 V; una celda de litio da 3,0–4,2 V. Algunos vendedores dicen 3 V, pero el fabricante no lo garantiza. Con la Pi (estimado 0,3–0,6 A a 5 V, casi 1 A en la batería) puede caer el voltaje o reiniciarse | Medir con la carga real y la batería a ~3,5 V, o cambiarlo por un elevador hecho para una celda de litio (tipo power bank, 5 V y ≥ 2 A) |
| 3 | **La serigrafía dice 330R** en R1, R2 y R4, y "R1" dentro de R3 | Si se suelda lo que dice la placa, el divisor del audio pasa de 0,091 a 0,5: entran ~0,8 V pico al PAM8403 (límite ~0,3 V) y **el audio se distorsiona** | Corregir los textos o soldar con la lista de materiales del esquemático: R1 = 1 kΩ, R2 = 100 Ω, R3 = 150 Ω, R4 = 220 Ω |

**⚠️ Revisar**

| # | Qué | Por qué | Qué hacer |
|---|---|---|---|
| 4 | La MPU6050 va a **5 V** (hoy está a 3,3 V) | El GY-521 trae regulador a 3,3 V y normalmente sus pull-up van a esos 3,3 V (estimado; depende del módulo) | Medir SDA en reposo con todo a 5 V: debe dar **≤ 3,3 V**. Si da 5 V, alimentar la IMU con 3,3 V |
| 5 | Faltan los condensadores del PAM8403 | La guía del audio pide 100 µF + 100 nF junto al módulo para evitar zumbidos | Agregarlos al lado de U3, entre +5V y GND |
| 6 | Un solo GND en U5 | Por ese jumper vuelve la corriente de todo y además es la referencia del I2C y del audio | Agregar un segundo GND al conector (la Pi tiene libres los pines 20 y 25) |
| 7 | Vibración junto a la IMU | El parlante y el buzzer comparten placa con un sensor que detecta ~15 mg | Fijar la placa con tornillos y comprobar que la alarma no dispare eventos. Si dispara, montar la MPU6050 aparte |
| 8 | Consumo fijo | LED1: (5 − 2) V / 150 Ω ≈ 20 mA siempre. U9 de 1 kΩ entre 5 V y GND: 5 mA | Con batería: R3 de 1 kΩ (≈ 3 mA) y potenciómetro de 10 kΩ (0,5 mA) |
| 9 | C2 | El esquemático usa 330 nF y la guía del audio, 1 µF. Con 330 nF el corte de graves queda en ~24 Hz, lo cual está bien para voz | Escoger un valor y dejar igual la guía y el esquemático |

**Al probar la placa:**
- **Ajustar el XL6009 a 5,0–5,1 V con su potenciómetro ANTES de conectar la Pi.** Estos módulos
  vienen ajustados a cualquier voltaje.
- **No conectar al mismo tiempo** el cargador USB de la Pi (`PWR IN`) y el +5V de la placa: serían dos
  fuentes en el mismo riel, y el pin 4 no tiene la protección de la entrada USB.

---

## 8.2 PCB del gateway

![Esquemático del gateway](img/pcb_gateway_esquematico.png)

![PCB del gateway](img/pcb_gateway_placa.png)

### 8.2.1 Qué hace

Recibe los datos del nodo sniffer y los guarda en una microSD. Va en un lugar seguro, con batería.

| Bloque | Componentes | Función |
|---|---|---|
| Microcontrolador | U1 = ESP32 DevKit V1 (30 pines), soldado a la placa | Recibe los datos (a futuro por ESP-NOW) y escribe en la microSD |
| Memoria | BOB1 = módulo microSD (BOB-00544), a 3,3 V | Guarda los datos |
| Indicador | LED1 + R1 en GPIO2 | LED de estado controlado por el programa |
| Alimentación | BAT1, U3 = TP4056, SWITCH_POWER1, U2 = XL6009 | Celda de litio → cargador → interruptor → elevador a 5 V → VIN del ESP32 |

### 8.2.2 Conexiones del ESP32

| Señal | GPIO del ESP32 | Va a |
|---|---|---|
| MOSI | 23 | DI de la microSD |
| MISO | 19 | DO de la microSD |
| SCK | 18 | SCK de la microSD |
| CS | 5 | CS de la microSD |
| LED de estado | 2 | LED1 → R1 → GND |
| 3V3 | — | VCC de la microSD |
| VIN | — | +5V del XL6009 |
| GND | — | GND común |

Los pines 23, 19, 18 y 5 son el SPI por defecto del ESP32 (VSPI), así que la librería `SD` de Arduino
los usa sin configurar nada más.

En la placa hay dos pads marcados **"Puente"**: son puentes de cable para cruzar pistas en una placa
de una sola cara.

### 8.2.3 Revisión del 4 de diciembre

| # | Qué | Por qué | Qué hacer |
|---|---|---|---|
| ❌ 1 | **XL6009 con una sola celda** (igual que en el sniffer) | Entrada mínima de 5 V según el datasheet | Medir con la carga real o cambiar el elevador |
| ⚠️ 2 | Elevar a 5 V y luego bajar a 3,3 V con el regulador del DevKit desperdicia energía | Eficiencia aproximada: 0,85 × 3,3 / 5 ≈ 56 % (estimado) | Opcional, si importa la autonomía: un regulador LDO de baja caída de la batería al pin 3V3 (≈ 3,3 / 3,7 ≈ 89 %) |
| ⚠️ 3 | R1 = 150 Ω en el esquemático y 220 en la serigrafía | Con 3,3 V las dos sirven (≈ 9 mA o ≈ 6 mA) | Dejar el mismo valor en los dos |
| ⚠️ 4 | Antena del ESP32 | Cobre o pistas debajo de la antena reducen el alcance | No poner plano de tierra ni pistas bajo la antena, o dejar que sobresalga del borde |
| ⚠️ 5 | USB y batería a la vez | Al programar por USB, la salida del XL6009 y el USB llegan al mismo riel de 5 V (depende de si el DevKit tiene diodo; estimado) | Apagar el interruptor de la batería mientras se programa |
| ℹ️ 6 | GPIO2 y GPIO5 son pines de arranque del ESP32 | El LED a GND mantiene GPIO2 en bajo, que es lo correcto para poder programarlo | Ninguno; no cambiar ese LED a una resistencia hacia 3,3 V |

---

## 8.3 Pendientes comunes

- Correr **Design → Check DRC** en EasyEDA antes de fabricar.
- Revisar que todos los símbolos de tierra (hay dos estilos en los esquemáticos) estén en la misma red
  `GND`.
- **Hora de los datos:** ni la Pi Zero 2 W ni el ESP32 tienen reloj con batería, y sin internet la
  hora se pierde al apagarse. Si las marcas de tiempo importan, agregar un módulo RTC (por ejemplo,
  DS3231). En el gateway iría en el I2C libre (GPIO21/22). En la Pi, el DS3231 usa la misma dirección
  que la MPU6050 (0x68), así que habría que pasar la IMU a 0x69 (AD0 a 3,3 V).
