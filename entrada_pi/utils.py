import os
import csv
import threading

candado = threading.Lock()
listo = threading.Event()


def decir(texto, fin="\n"):
    with candado:
        print(texto, end=fin, flush=True)


def guardar(archivo, encabezado, fila):
    es_nuevo = not os.path.exists(archivo)
    with open(archivo, "a", newline="") as f:
        escritor = csv.writer(f)
        if es_nuevo:
            escritor.writerow(encabezado)
        escritor.writerow(fila)
