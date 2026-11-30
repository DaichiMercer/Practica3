from array import array
import hashlib
import sys
from time import perf_counter_ns


def quickselect(a, k):
    if not 1 <= k <= len(a):
        raise ValueError("Posicion fuera del arreglo")
    objetivo = k - 1
    izq, der = 0, len(a) - 1
    while izq < der:
        pivote = a[(izq + der) // 2]
        i, j = izq - 1, der + 1
        while True:
            i += 1
            while a[i] < pivote:
                i += 1
            j -= 1
            while a[j] > pivote:
                j -= 1
            if i >= j:
                break
            a[i], a[j] = a[j], a[i]
        if objetivo <= j:
            der = j
        else:
            izq = j + 1
    return a[izq]


def leer(f, tipo, cantidad):
    a = array(tipo)
    a.fromfile(f, cantidad)
    if sys.byteorder != "little":
        a.byteswap()
    return a


class Matriz:
    def __init__(self, n, plana, archivo=None):
        self.n = n
        self.plana = plana
        def bloque(cantidad):
            if archivo is None:
                return array("i", [0]) * cantidad
            return leer(archivo, "i", cantidad)
        if plana:
            self.datos = bloque(n * n)
        else:
            self.datos = [bloque(n) for _ in range(n)]

    def fila(self, i):
        if self.plana:
            return self.datos, i * self.n
        return self.datos[i], 0

    def copiar(self, origen, i, j, p, q, lado):
        for r in range(lado):
            a, x = origen.fila(i + r)
            b, y = self.fila(p + r)
            b[y + q:y + q + lado] = a[x + j:x + j + lado]

    def cuadrantes(self):
        h = self.n // 2
        partes = []
        for i, j in ((0, 0), (0, h), (h, 0), (h, h)):
            m = Matriz(h, self.plana)
            m.copiar(self, i, j, 0, 0, h)
            partes.append(m)
        return partes


def combinar(a, b, signo):
    c = Matriz(a.n, a.plana)
    for i in range(a.n):
        u, x = a.fila(i)
        v, y = b.fila(i)
        w, z = c.fila(i)
        for j in range(a.n):
            w[z + j] = u[x + j] + signo * v[y + j]
    return c


def tradicional(a, b):
    n = a.n
    c = Matriz(n, a.plana)
    if a.plana:
        u, v, w = a.datos, b.datos, c.datos
        for i in range(n):
            inicio = i * n
            for k in range(n):
                valor = u[inicio + k]
                base = k * n
                for j in range(n):
                    w[inicio + j] += valor * v[base + j]
    else:
        for i in range(n):
            u, w = a.datos[i], c.datos[i]
            for k in range(n):
                valor, v = u[k], b.datos[k]
                for j in range(n):
                    w[j] += valor * v[j]
    return c


def strassen(a, b):
    if a.n <= 32:
        return tradicional(a, b)
    a11, a12, a21, a22 = a.cuadrantes()
    b11, b12, b21, b22 = b.cuadrantes()
    p1 = strassen(combinar(a11, a22, 1), combinar(b11, b22, 1))
    p2 = strassen(combinar(a21, a22, 1), b11)
    p3 = strassen(a11, combinar(b12, b22, -1))
    p4 = strassen(a22, combinar(b21, b11, -1))
    p5 = strassen(combinar(a11, a12, 1), b22)
    p6 = strassen(combinar(a21, a11, -1), combinar(b11, b12, 1))
    p7 = strassen(combinar(a12, a22, -1), combinar(b21, b22, 1))
    c11 = combinar(combinar(combinar(p1, p4, 1), p5, -1), p7, 1)
    c12 = combinar(p3, p5, 1)
    c21 = combinar(p2, p4, 1)
    c22 = combinar(combinar(combinar(p1, p2, -1), p3, 1), p6, 1)
    c = Matriz(a.n, a.plana)
    h = a.n // 2
    for m, i, j in ((c11, 0, 0), (c12, 0, h), (c21, h, 0), (c22, h, h)):
        c.copiar(m, 0, 0, i, j, h)
    return c


def resumen(c):
    sha = hashlib.sha256()
    for i in range(c.n):
        fila, inicio = c.fila(i)
        valores = fila[inicio:inicio + c.n]
        if sys.byteorder != "little":
            valores.byteswap()
        sha.update(valores)
    return sha.hexdigest()


def ejecutar(modo, n, formato):
    if array("i").itemsize != 4 or array("q").itemsize != 8:
        raise RuntimeError("Se necesitan enteros de 4 y 8 bytes")
    if modo == "quickselect":
        with open(f"datos/q{formato}.bin", "rb") as f:
            a = leer(f, "i" if formato == "32" else "q", n)
        inicio = perf_counter_ns()
        resultado = quickselect(a, (n + 1) // 2)
    else:
        with open(f"datos/a{n}.bin", "rb") as f:
            a = Matriz(n, formato == "1D", f)
        with open(f"datos/b{n}.bin", "rb") as f:
            b = Matriz(n, formato == "1D", f)
        producto = tradicional if modo == "tradicional" else strassen
        inicio = perf_counter_ns()
        resultado = producto(a, b)
    print(perf_counter_ns() - inicio, flush=True)
    sys.stdin.readline()
    print(resultado if modo == "quickselect" else resumen(resultado), flush=True)


if __name__ == "__main__":
    ejecutar(sys.argv[1], int(sys.argv[2]), sys.argv[3])
