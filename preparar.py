from pathlib import Path
import hashlib
import json
import numpy as np

BASE = Path(__file__).resolve().parent
TAMANOS = (1000, 5000, 10000, 50000, 100000, 500000, 1000000, 5000000, 10000000)
MATRICES = (16, 32, 64, 128, 256, 512)


def ampliar_si_falta():
    ruta = BASE / "datos"
    if not (ruta / "q64.bin").exists():
        temporal = ruta / "q64.tmp"
        with (ruta / "q32.bin").open("rb") as entrada, temporal.open("wb") as salida:
            while bloque := entrada.read(4 * 262144):
                np.frombuffer(bloque, dtype="<i4").astype("<i8").tofile(salida)
        temporal.replace(ruta / "q64.bin")


def preparar():
    ruta = BASE / "datos"
    ruta.mkdir(exist_ok=True)
    rng = np.random.Generator(np.random.PCG64(20261126))
    valores = np.arange(1, 10000001, dtype="<i4")
    rng.shuffle(valores)
    valores.tofile(ruta / "q32.bin")
    valores.astype("<i8").tofile(ruta / "q64.bin")
    ref = {}
    for n in TAMANOS:
        k = (n + 1) // 2
        ref[f"q{n}"] = int(np.sort(valores[:n])[k - 1])
    for n in MATRICES:
        a, b = rng.integers(-4, 5, size=(2, n, n), dtype=np.int32)
        a.astype("<i4").tofile(ruta / f"a{n}.bin")
        b.astype("<i4").tofile(ruta / f"b{n}.bin")
        esperado = (a.astype(np.int64) @ b.astype(np.int64)).astype("<i4")
        ref[f"m{n}"] = hashlib.sha256(esperado.tobytes()).hexdigest()
    (ruta / "referencias.json").write_text(json.dumps(ref, indent=2))


if __name__ == "__main__":
    preparar()
