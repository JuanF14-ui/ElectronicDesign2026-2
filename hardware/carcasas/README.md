# Carcasas (CAD)

Modelos 3D para imprimir de las carcasas del **nodo sniffer** y del **gateway**. La explicación del
diseño (qué va dónde y por qué) está en [`docs/09_carcasas.md`](../../docs/09_carcasas.md).

| Carpeta | Qué tiene |
|---|---|
| `sniffer/stl/` | `sniffer_cuerpo.stl`, `sniffer_frente.stl` (v2, con el encaje de la LCD), `sniffer_tapa_baterias.stl` |
| `sniffer/step/` | Las mismas piezas en STEP, para abrirlas en otro programa de CAD |
| `sniffer/vistas/` | Vistas previas |
| `gateway/stl/` | `gateway_cuerpo.stl`, `gateway_frente.stl`, `gateway_tapa_baterias.stl` (igual a la del sniffer) |
| `gateway/step/` | Las mismas piezas en STEP |
| `gateway/vistas/` | Vistas previas |
| `scripts/` | Modelos paramétricos en CadQuery, verificación de choques y vistas previas |

Unidades: milímetros. Versiones: sniffer **v2** (11/12/2026), gateway **v1** (11/12/2026).

## Cómo regenerar o modificar

Todas las medidas están como parámetros al inicio de `carcasa_sniffer.py` y `carcasa_gateway.py`
(espesores, holguras, posición de la PCB, medidas de la LCD, del portapilas, etc.).

```bash
pip install cadquery            # una sola vez
cd hardware/carcasas/scripts
python3 carcasa_sniffer.py salida      # genera los STL y STEP del sniffer en salida/
python3 carcasa_gateway.py salida      # lo mismo para el gateway
python3 verificar_sniffer.py           # choques entre piezas y con los componentes
python3 verificar_gateway.py
python3 render_vistas.py vistas        # vistas previas del sniffer (render_gateway.py y render_lcd.py para el resto)
```

`verificar_sniffer.py` lee el taladrado de la PCB directamente del Gerber que está en
`hardware/pcb_sniffer/`, para revisar que los apoyos de la placa no caigan sobre soldaduras.
