# 7. Módulo de audio (PAM8403)

Guía paso a paso para añadir voz de alerta al nodo sniffer (Raspberry Pi Zero 2 W).
Trabajo del equipo (subido el 1/12; ordenado en esta carpeta el 4/12).

**Estado (5/12):**

| Parte | Estado |
|---|---|
| Circuito (GPIO13 → filtro RC → PAM8403 → parlante) | Armado |
| Prueba sola: [`raspberry/pruebas/prueba_audio.py`](../raspberry/pruebas/prueba_audio.py) | En la Pi quedó configurada con `AUDIO_DEV = "plughw:1,0"` y amplitud 180 |
| Módulo [`raspberry/crowdia/crowdia_voz.py`](../raspberry/crowdia/crowdia_voz.py) | ✅ Integrado en [`crowdia_integrado_v2.py`](../raspberry/crowdia/crowdia_integrado_v2.py); probado en la Pi el 5/12 |
| Registro de pruebas (sección 6) | Sin llenar |

## 1. Qué hace y cómo funciona

```
espeak-ng / aplay  →  ALSA  →  driver PWM de la Pi  →  GPIO13 (pin 33)
   →  divisor 1 kΩ/100 Ω + filtro 330 nF  →  1 µF  →  PAM8403 (INL)  →  parlante
```

- **espeak-ng** convierte texto en un archivo `.wav` (voz sintética en español).
- **ALSA** es el sistema de sonido de Linux: recibe el `.wav` y lo entrega al driver del PWM de la Pi.
- **PWM + filtro RC:** la Pi no tiene DAC. Emite pulsos cuyo ancho representa cada muestra de audio; el filtro RC promedia los pulsos y recupera la forma de onda analógica.
- **PAM8403:** amplificador clase D (ganancia fija ≈ 24 dB, ×16) con salida en puente (BTL). El parlante va entre `L+` y `L−`, nunca a GND.

## 2. Materiales

| Cantidad | Componente | Nota |
|---|---|---|
| 1 | Módulo PAM8403 | Alimentado a 5 V |
| 1 | Parlante 8 Ω · 3 W | |
| 1 | Resistencia 1 kΩ | R1 |
| 1 | Resistencia 100 Ω | R2 |
| 1 | Condensador 330 nF | C1 (filtro) |
| 1 | Condensador 1 µF **sin polaridad** | C2 (acople) |
| 1 | Condensador 100 µF + 1 de 100 nF | Desacople de VCC, junto al PAM8403 |
| — | Cables, protoboard | |

## 3. Conexiones

| Desde | Hasta |
|---|---|
| GPIO13 (pin 33) | R1 (1 kΩ), extremo A |
| R1, extremo B (**nodo N**) | R2 (100 Ω) → GND |
| Nodo N | C1 (330 nF) → GND |
| Nodo N | C2 (1 µF) → entrada **INL** del PAM8403 |
| GND de la Pi (pin 20 o riel de GND) | GND del PAM8403 y GND de la fuente de 5 V |
| Riel de 5 V (pin 4) | VCC del PAM8403 |
| VCC y GND del PAM8403 | 100 µF + 100 nF en paralelo, lo más cerca posible |
| Parlante | `L+` y `L−` |

Notas:
- **GPIO12 (pin 32)** queda sin conectar (dañado). No se usa el canal derecho (INR sin conectar).
- GPIO13 es el canal derecho de ALSA, pero llega a la entrada INL del PAM8403. Eléctricamente da igual, y con audio mono ALSA duplica la señal.
- El pin 34 (GND) está dañado: usar el pin 20, el pin 25 o el riel de GND (pin 39).

![Montaje del módulo PAM8403](img/audio_conexiones.png)

## 4. Cálculos de diseño

| Parámetro | Fórmula | Resultado |
|---|---|---|
| Atenuación del divisor | 100 / (1000 + 100) | 0,091 (−20,8 dB) |
| Amplitud PWM (pico) | 3,3 V / 2 | 1,65 V |
| Entrada al PAM8403 (pico) | 1,65 V × 0,091 | ≈ 0,15 V (límite ≈ 0,3 V) |
| Frecuencia de corte del filtro | 1 / (2π · (1 kΩ ∥ 100 Ω) · 330 nF) | ≈ 5,3 kHz |
| Atenuación de la portadora (~100 kHz) | filtro + divisor | ≈ −46 dB |
| Corte pasa-altos del acople | 1 / (2π · 20 kΩ · 1 µF) | ≈ 8 Hz |
| Potencia con escala completa, 8 Ω | (16 · 0,15 V)² / (2 · 8 Ω) | ≈ 0,36 W |
| Corriente del GPIO | 3,3 V / 1,1 kΩ | ≈ 3 mA |

La voz ocupa hasta ~3,4 kHz, por debajo de la frecuencia de corte, y la portadora del PWM queda muy atenuada. El límite de ~0,3 V en la entrada sale de 5 V de alimentación ÷ ganancia ×16: por encima de ese nivel la salida recorta.

## 5. Configuración de la Raspberry Pi

1. Instalar paquetes:
   ```bash
   sudo apt update
   sudo apt install espeak-ng alsa-utils
   ```
2. Editar la configuración (es un archivo que **ya existe**; solo se añaden líneas):
   ```bash
   sudo nano /boot/firmware/config.txt
   ```
   Agregar al final:
   ```
   dtparam=audio=on
   dtoverlay=audremap,pins_12_13
   ```
   Estas líneas (junto a las de I2C del MPU6050) quedan así:
   ```
   dtoverlay=i2c-gpio,bus=3,i2c_gpio_sda=5,i2c_gpio_scl=6
   dtparam=audio=on
   dtoverlay=audremap,pins_12_13
   ```
3. Reiniciar: `sudo reboot`
4. Comprobar que existe la salida PWM:
   ```bash
   aplay -l
   ```
   Debe aparecer una tarjeta **"bcm2835 Headphones"**. Si el nombre es distinto, ajustar `AUDIO_DEV` en `raspberry/crowdia/crowdia_voz.py` y en `raspberry/pruebas/prueba_audio.py`. En la Pi del grupo quedó como `plughw:1,0` (tarjeta 1, dispositivo 0).

> Los pares de pines válidos para el audio PWM son GPIO12+13 o GPIO18+19. GPIO18 ya lo usa la LCD (E), por eso se usa el par 12+13.

## 6. Pruebas de hardware (en este orden)

1. **Sin señal:** con el PAM8403 alimentado y sin reproducir nada, no debe haber zumbido fuerte ni calentamiento.
2. **Tono:** `python3 ~/crowdia/pruebas/prueba_audio.py tono` → seno de 440 Hz limpio.
3. **Barrido:** `python3 ~/crowdia/pruebas/prueba_audio.py barrido` → 300 Hz a 3 kHz suenan con volumen parecido; 6 kHz y 10 kHz suenan más bajos (el filtro corta en ≈ 5,3 kHz).
4. **Voz:** `python3 ~/crowdia/pruebas/prueba_audio.py voz "Alerta de sismo"` → voz inteligible.
5. **Volumen:** ajustar con `alsamixer` o `amixer set Headphones 80%` si es necesario.

### Registro de pruebas

| Fecha | Prueba | Resultado esperado | Resultado obtenido | Observaciones |
|---|---|---|---|---|
| | Sin señal | Sin zumbido | | |
| | Tono 440 Hz | Tono limpio | | |
| | Barrido | Caída por encima de ~5 kHz | | |
| | Voz | Inteligible | | |

## 7. Integración con el programa principal

> **Ya está hecho (5/12):** la voz quedó integrada en
> [`raspberry/crowdia/crowdia_integrado_v2.py`](../raspberry/crowdia/crowdia_integrado_v2.py), que se
> ejecuta con `python3 crowdia_integrado_v2.py` en la carpeta de los módulos. Ver la sección 3.2.7 de
> [3. Los códigos](03_codigos.md). Los pasos de abajo son la guía original, escrita para la **v5** de un
> solo archivo (`raspberry/historial/crowdia_integrado_v5.py`); se dejan como referencia.

El audio está en un módulo aparte, `crowdia_voz.py`, que se guarda **en la misma carpeta** que `crowdia_integrado.py`. Solo hay que hacer 5 cambios pequeños en el programa base:

**(1) Importar** (junto a `import smbus`):
```python
from crowdia_voz import Voz, VOZ_REPETIR_S
```

**(2) Crear el objeto** (justo después de `zumbador = Buzzer()`):
```python
voz = Voz()
```

**(3) Anunciar que el sistema está listo** (en `sismo()`, antes de `listo.set()`):
```python
    voz.decir("listo")
    listo.set()
```

**(4) Voz durante la alarma** (en `sismo()`): declarar la variable junto a `n, t_sig = 0, time.time()`:
```python
    n, t_sig = 0, time.time()
    t_voz = 0.0
```
y reemplazar la línea `zumbador.alarma = alerta and pmax * 1000 >= BUZZER_MG` por:
```python
        alarma = alerta and pmax * 1000 >= BUZZER_MG
        zumbador.alarma = alarma
        if alarma and ahora - t_voz >= VOZ_REPETIR_S:
            voz.decir("alerta_sismo")
            t_voz = ahora
```

**(5) Avisar el fin de la alerta** (dentro de `if evento and r <= OFF:`, después de `zumbador.alarma = False`):
```python
            if alerta:
                voz.decir("fin_alerta")
```

Opcional, en `sniffer()`, junto a `zumbador.pitidos(...)`: `voz.decir("nuevo_dispositivo")`.

**Cómo se comporta:** el buzzer (GPIO26, PWM por software) y la voz (PWM por hardware, GPIO13) usan periféricos distintos y no interfieren. La voz se reproduce en un hilo aparte, así que no afecta el muestreo del MPU6050 a 50 Hz.

## 8. Verificación del sistema completo

1. Ejecutar `python3 crowdia_integrado.py` y esperar el mensaje de calibración: debe oírse "Sistema Crowdia listo".
2. Provocar una vibración fuerte (≥ 92 mg sostenida) y comprobar que suenan el buzzer y la voz de alerta, repetida cada 8 s.
3. Al terminar el evento, debe oírse "Fin de la alerta".
4. Con el sensor en reposo, reproducir una frase y revisar en la consola que **la vibración (mg) no sube** por el parlante.

## 9. Solución de problemas

| Síntoma | Causa probable | Qué hacer |
|---|---|---|
| `aplay -l` no muestra "Headphones" | Líneas mal escritas o archivo equivocado | Revisar `config.txt` (`/boot/firmware/` vs `/boot/`) y reiniciar |
| `aplay` da error de dispositivo | Nombre de tarjeta distinto | Usar el nombre mostrado por `aplay -l` en `AUDIO_DEV` |
| Sin sonido | Pin o conexión | Verificar GPIO13 (pin 33), el nodo N, C2 hacia INL y GND común |
| Volumen muy bajo | Divisor de 20,8 dB | Subir `VOZ_AMPLITUD` (hasta ~150) o el volumen con `alsamixer` |
| Distorsión o recorte | Nivel de entrada > 0,3 V | Bajar `VOZ_AMPLITUD`, revisar que R2 sea de 100 Ω |
| Siseo agudo | Portadora del PWM no filtrada | Revisar C1 (330 nF) y R1/R2 |
| Voz apagada | Filtro muy lento | Verificar que C1 sea de 330 nF y no mayor |
| Zumbido de fondo | Ruido de la fuente conmutada | Añadir 100 µF + 100 nF en VCC, GND en estrella |
| El sensor detecta eventos al sonar la voz | Vibración del parlante transmitida al MPU6050 | Separar mecánicamente el parlante del sensor, bajar el volumen, usar espuma o cinta doble contacto blanda |

