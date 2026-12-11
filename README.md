# CROWDIA

**Sistema para apoyar la búsqueda de personas atrapadas después de un terremoto.**

Un nodo instalado en una zona de riesgo cuenta los celulares cercanos escuchando sus señales Wi-Fi y,
con un acelerómetro y un agente de IA, detecta si ocurre un sismo. Al confirmarlo, envía lo captado a
un nodo en un lugar seguro, para que los rescatistas sepan cuántas personas podría haber y dónde
buscar. Todo funciona **sin internet** y **con baterías**.

Proyecto del curso *Diseño de Sistemas Electrónicos* · Universidad Nacional de Colombia, sede Bogotá · 2026-II.

![Diagrama de bloques](docs/img/CROWDIA_diagrama_de_bloques.png)

## Estado actual (11 de diciembre de 2026)

| Parte | Estado |
|---|---|
| Sniffer Wi-Fi en ESP32 → Raspberry Pi por UDP | ✅ Funcionando |
| Sismómetro con MPU6050 (detección por reglas, sin falsas alarmas con golpes aislados) | ✅ Funcionando |
| Conteo de dispositivos con agrupación de MAC aleatorias | ✅ Funcionando (error de +0 a +2 equipos) |
| Buzzer (alarma de sismo y aviso de celular nuevo) | ✅ Funcionando |
| Pantalla LCD 16×2 (estado del sismo y conteo de celulares) | ✅ Funcionando |
| Programa dividido en módulos, con `config.py` y reporte automático | ✅ Funcionando (regla de alerta corregida el 4/12; falta volver a probarla) |
| Voz de alerta (PAM8403 + parlante) | ✅ Funcionando con `crowdia_integrado_v2.py` |
| PCB del sniffer y del gateway (EasyEDA) | 🔨 Gerber del 5/12; faltan correcciones antes de fabricar |
| Carcasas del sniffer y del gateway (CAD) | 🔨 Sniffer v2 y gateway v1 listos para imprimir y probar; faltan medidas de la LCD y del parlante |
| Registro de datos en CSV (MAC hasheadas) | ✅ Funcionando |
| Agente IA 1 (modelo sismo / no sismo) | 🔨 Recolectando datos (fase A2, 6/12): 30 golpes repetidos y 31 sacudidas grabados |
| Agente IA 2 (huella de Information Elements) | ⏳ Pendiente |
| Enlace ESP-NOW y nodo gateway | ⏳ Pendiente |
| Baterías y etapa de potencia | ⏳ Pendiente |

## Documentación

Para entender el proyecto, leer en este orden:

| Documento | Contenido |
|---|---|
| [1. Visión general](docs/01_vision_general.md) | Qué es, requisitos del curso, arquitectura actual y planeada, historia de las decisiones |
| [2. Hardware y conexiones](docs/02_hardware_y_conexiones.md) | **Diagrama de pines**, cómo probar cada periférico, red y lecciones aprendidas |
| [3. Los códigos](docs/03_codigos.md) | **Qué hace cada programa y cómo funciona por dentro**, con su historial de versiones |
| [4. Pruebas y resultados](docs/04_pruebas_y_resultados.md) | **Todas las pruebas**, con datos, conclusiones y lo que se cambió después de cada una |
| [5. Guía de uso](docs/05_guia_de_uso.md) | Paso a paso para montar, correr y sacar los datos; problemas frecuentes |
| [6. Agentes de IA y próximos pasos](docs/06_proximos_pasos.md) | Plan del Agente IA 1, papel de PicoClaw y pendientes |
| [7. Audio (PAM8403)](docs/07_audio_pam8403.md) | Voz de alerta: circuito, cálculos, configuración y pruebas |
| [8. PCB](docs/08_pcb.md) | PCB del sniffer y del gateway: **cómo se diseñaron y por qué**, jumpers a la Pi, puentes y revisión antes de fabricar |
| [9. Carcasas](docs/09_carcasas.md) | Carcasas para imprimir en 3D: qué pidió el equipo, distribución, **por qué quedaron así**, compartimiento de la batería, verificación y pendientes |
| [Bitácora](docs/bitacora/) | Registro por fecha |

## Estructura del repositorio

```
esp32/
  snifferNodo/        Sniffer que usa el sistema: envía NODO,MAC,TIPO,RSSI por UDP  ← en uso
  sniffer/            Versión anterior (3 campos)
  snifferCable/       Alternativa: salta de canal y envía por USB
raspberry/
  crowdia/               Programa principal (v6, en módulos): se ejecuta crowdia_integrado.py  ← en uso
  ver_macs.py            Diagnóstico de las MAC que llegan del ESP32
  etiquetar.py           Poner o corregir la etiqueta de los eventos grabados
  pruebas/               Pruebas de la IMU, la LCD, el buzzer y el audio, una por periférico
  historial/             Versiones anteriores, para ver cómo evolucionó el código
datos/
  2026-11-22/            Datos de las pruebas del 22/11
  recoleccion_faseA_2026-11-22/  Primera recolección del Agente IA 1 (reemplazada por la del 6/12)
  recoleccion_faseA2_2026-12-06/ Recolección del Agente IA 1 desde cero: golpes_repetidos y sacudida
  2026-11-29_pruebas_modulares/  Pruebas rápidas del programa en módulos
  ejemplos/              Ejemplo de salida de un sniffer
docs/                    Documentación (ver tabla de arriba) e imágenes
  img/pcb/               Vistas y planos de cotas de las PCB, generados de los Gerber
  img/carcasas/          Bocetos de las carcasas (a mano y con IA)
hardware/
  pcb_sniffer/           Gerber del nodo sniffer (5/12) y esquemático y PCB en PDF (4/12)
  pcb_gateway/           Gerber del gateway (5/12) y esquemático y PCB en PDF (4/12)
  carcasas/              STL, STEP, vistas y scripts (CadQuery) de las carcasas del sniffer y del gateway
simulaciones/            Simulaciones LTspice
```

## Inicio rápido

1. **ESP32:** abrir `esp32/snifferNodo/snifferNodo.ino`, copiar `secretos_ejemplo.h` como
   `secretos.h` con la red, la clave y la IP de la Pi, y subirlo como **ESP32 Dev Module**.
2. **Raspberry Pi:** conectar la MPU6050, la LCD y el buzzer según el
   [diagrama de conexiones](docs/img/conexiones_raspberry.png), probar cada uno con la
   [tabla de pruebas](docs/02_hardware_y_conexiones.md#23-cómo-probar-cada-periférico), copiar los
   archivos de `raspberry/crowdia/` a `~/.picoclaw/workspace/crowdia/` y ejecutar ahí
   `python3 crowdia_integrado_v2.py` (con voz) o `python3 crowdia_integrado.py` (sin voz).

Detalles en la [guía de uso](docs/05_guia_de_uso.md).

> **Credenciales:** las claves Wi-Fi van en `secretos.h`, que no se sube al repositorio
> (está en `.gitignore`). Nunca escribir claves directamente en el código.
