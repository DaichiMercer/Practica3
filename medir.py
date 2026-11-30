import csv
import ctypes
from ctypes import wintypes
import json
import os
from pathlib import Path
import subprocess
import sys
from preparar import BASE, MATRICES, TAMANOS, ampliar_si_falta


class Memoria(ctypes.Structure):
    _fields_ = [("cb", wintypes.DWORD), ("fallos", wintypes.DWORD)] + [
        (nombre, ctypes.c_size_t) for nombre in (
            "pico_residente", "residente", "pico_paginado", "paginado",
            "pico_no_paginado", "no_paginado", "paginacion", "pico_paginacion")]


def pico(proceso):
    info = Memoria()
    info.cb = ctypes.sizeof(info)
    consultar = ctypes.WinDLL("psapi", use_last_error=True).GetProcessMemoryInfo
    consultar.argtypes = [wintypes.HANDLE, ctypes.POINTER(Memoria), wintypes.DWORD]
    consultar.restype = wintypes.BOOL
    if not consultar(int(proceso._handle), ctypes.byref(info), info.cb):
        raise ctypes.WinError(ctypes.get_last_error())
    return info.pico_residente


def medir(lenguaje, repeticion):
    ref = json.loads((BASE / "datos" / "referencias.json").read_text())
    programa = ([sys.executable, "algoritmos.py"] if lenguaje == "Python"
                else [os.getenv("JAVA_EXE", "java"), "-Xmx1g", "Algoritmos"])
    casos = [("quickselect", n, bits) for n in TAMANOS for bits in ("32", "64")]
    casos += [(op, n, forma) for n in MATRICES for op in ("tradicional", "strassen")
              for forma in ("2D", "1D")]
    with (BASE / f"{lenguaje}_{repeticion}.csv").open("w", newline="") as archivo:
        tabla = csv.writer(archivo)
        tabla.writerow(["lenguaje", "algoritmo", "n", "formato", "ns", "pico_bytes", "resultado"])
        for op, n, forma in casos:
            with subprocess.Popen(programa + [op, str(n), forma], cwd=BASE,
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as proceso:
                try:
                    ns = int(proceso.stdout.readline())
                    memoria = pico(proceso)
                    resultado, _ = proceso.communicate("\n")
                except BaseException:
                    proceso.kill()
                    raise
            clave = ("q" if op == "quickselect" else "m") + str(n)
            if proceso.returncode or resultado.strip() != str(ref[clave]):
                raise RuntimeError(f"Resultado incorrecto en {lenguaje} {op} {n} {forma}")
            tabla.writerow([lenguaje, op, n, forma, ns, memoria, resultado.strip()])
            archivo.flush()
            print(lenguaje, op, n, forma, flush=True)


if __name__ == "__main__":
    ampliar_si_falta()
    for repeticion in range(1, 4):
        for lenguaje in sys.argv[1:] or ["Python", "Java"]:
            medir(lenguaje, repeticion)
